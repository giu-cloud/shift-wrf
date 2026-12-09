"""Archivio di ECMWF 0,1° ritagliato sul Tirreno, per le prove di Phoenician.

Due comandi:

    python archivio_ecmwf.py pianifica
        Decide quali corse archiviare. Se la variabile CORSE è piena
        (es. "20261121_00 20261121_12") usa quelle; altrimenti prende le corse
        00 e 12 complete sul portale ECMWF e non ancora nelle release.
        Scrive l'elenco in GITHUB_OUTPUT (chiave "corse").

    python archivio_ecmwf.py corsa AAAAMMGG_HH CARTELLA [--fonte auto|portale|google|aws]
                                 [--risoluzione 0p1|0p25] [--passi 0,9,12,15,18]
        Scarica i campi di una corsa (passi PASSI o quelli chiesti), li ritaglia sul
        RIQUADRO e scrive CARTELLA/ecmwf_<ris>_AAAAMMGG_HHz.grib2 più un riassunto
        .json e .md. Si ferma con errore se manca qualcosa che serve a WRF.
        Lo 0,25° (per le giornate prima del 21/10/2026) ha un solo file per passo,
        con superficie, suolo e livelli insieme; i livelli di pressione sono 13 o più.

Fonti: il portale data.ecmwf.int tiene circa 4 giorni; le copie su Google e AWS
tengono lo 0,1° dal 21/10/2026. Dal runner AWS risponde 503, quindi per le corse
vecchie si usa Google.
Dati: © ECMWF, licenza CC BY 4.0.
"""

import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

PORTALE = "https://data.ecmwf.int/forecasts"
AWS = "https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com"
GOOGLE = "https://storage.googleapis.com/ecmwf-open-data"  # dal runner AWS risponde 503, Google no (prova di Lens)
UA = {"User-Agent": "giu-cloud-shift-wrf-archivio"}

RIQUADRO = (35.0, 45.0, 7.0, 19.5)  # sud, nord, ovest, est: tutto il Tirreno
if os.environ.get("RIQUADRO_ECMWF"):  # un'area più grande (l'Italia intera, F91) lo chiede: "sud nord ovest est"
    RIQUADRO = tuple(float(x) for x in os.environ["RIQUADRO_ECMWF"].split())
PASSI = list(range(0, 85, 3))       # 0-84 ore ogni 3 ore (72 h di previsione più avvio)
PARAMETRI_PL = {"gh", "t", "u", "v", "r", "q"}
LIVELLI_PL = 14
# campi di superficie senza i quali WRF non parte
NECESSARI_SFC = {"sp", "msl", "2t", "2d", "10u", "10v", "lsm", "skt"}
NEVE = ("sd", "sde")   # almeno una: equivalente in acqua (sd) o spessore (sde); lo 0,25° del 2025 non ha sd
NECESSARI_SOL = {"sot", "vsw"}
PARALLELI = 8


# ---------------------------------------------------------------- rete

def prendi(url, inizio=None, fine=None, tentativi=7, timeout=120):
    """GET con ripetizioni per gli errori temporanei (5xx, 429, rete)."""
    attesa = 2.0
    for n in range(tentativi):
        req = urllib.request.Request(url, headers=UA)
        if inizio is not None:
            req.add_header("Range", f"bytes={inizio}-{fine}")
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                dati = r.read()
            if inizio is not None and len(dati) != fine - inizio + 1:
                raise IOError(f"letti {len(dati)} byte invece di {fine - inizio + 1}")
            return dati
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or n == tentativi - 1:
                raise
        except (urllib.error.URLError, TimeoutError, IOError, ConnectionError):
            if n == tentativi - 1:
                raise
        time.sleep(attesa)
        attesa = min(attesa * 2, 60)


def esiste(url):
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status == 200
    except urllib.error.HTTPError:
        return False
    except Exception:
        return False


def cartella(fonte, data, ora, ris="0p1"):
    base = {"portale": PORTALE, "aws": AWS, "google": GOOGLE}[fonte]
    return f"{base}/{data}/{ora}z/ifs/{ris}/oper"


def nome_file(data, ora, passo, tipo, estensione):
    """tipo None: un solo file per passo (lo 0,25°)."""
    coda = f"-{tipo}" if tipo else ""
    return f"{data}{ora}0000-{passo}h-oper-fc{coda}.{estensione}"


def leggi_indice(url):
    return [json.loads(r) for r in prendi(url).decode().splitlines() if r.strip()]


# ---------------------------------------------------------------- ritaglio

def _ritaglia(buf):
    import eccodes as ec
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ritaglio import ritaglia_messaggio
    gid = ec.codes_new_from_message(buf)
    try:
        nuovo = ritaglia_messaggio(gid, *RIQUADRO)
        uscita = ec.codes_get_message(nuovo)
        ec.codes_release(nuovo)
        return uscita
    finally:
        ec.codes_release(gid)


# ---------------------------------------------------------------- comandi

def scegli_fonte(data, ora, fonte, ris="0p1"):
    if fonte != "auto":
        return fonte
    tipo = "pl" if ris == "0p1" else None
    if esiste(f"{cartella('portale', data, ora, ris)}/{nome_file(data, ora, 0, tipo, 'index')}"):
        return "portale"
    return "google"


def archivia_corsa(corsa, uscita, fonte="auto", ris="0p1", passi=None):
    passi = passi or PASSI
    data, ora = corsa.split("_")
    fonte = scegli_fonte(data, ora, fonte, ris)
    base = cartella(fonte, data, ora, ris)
    tipi = ("sfc", "pl") if ris == "0p1" else (None,)
    os.makedirs(uscita, exist_ok=True)
    nome = f"ecmwf_{ris}_{data}_{ora}z"
    percorso = os.path.join(uscita, nome + ".grib2")
    t0 = time.time()
    scaricati = 0
    campi_per_passo = {}
    with open(percorso + ".parziale", "wb") as fo, \
            cf.ThreadPoolExecutor(PARALLELI) as rete, \
            cf.ProcessPoolExecutor(os.cpu_count() or 2) as calcolo:
        for passo in passi:
            voci = []
            for tipo in tipi:
                indice = leggi_indice(f"{base}/{nome_file(data, ora, passo, tipo, 'index')}")
                grib = f"{base}/{nome_file(data, ora, passo, tipo, 'grib2')}"
                for v in indice:
                    if v.get("levtype") == "pl" and v.get("param") not in PARAMETRI_PL:
                        continue
                    voci.append((grib, v))
            # controlli prima di scaricare
            pl = [v for _, v in voci if v.get("levtype") == "pl"]
            sfc = {v.get("param") for _, v in voci if v.get("levtype") == "sfc"}
            sol = [v for _, v in voci if v.get("levtype") == "sol"]
            # prima del 13/11/2024 il suolo stava tra i campi di superficie con i nomi vecchi (stl1-4, swvl1-4)
            suolo_vecchio = not sol and bool({"st", "stl1", "stl2"} & sfc) and bool({"swvl1", "swvl2"} & sfc)
            mancano = (NECESSARI_SFC - sfc) | (set() if suolo_vecchio else NECESSARI_SOL - {v.get("param") for v in sol})
            if not sfc & set(NEVE) and passo == passi[0]:
                print(f"{corsa}: niente neve (sd o sde) in questa corsa: WRF partirà senza neve", flush=True)
            if passo == passi[0]:
                print(f"{corsa}: superficie {sorted(sfc)}; suolo {len(sol)} campi", flush=True)
            if passo == 0 and "z" not in sfc:
                mancano.add("z")
            livelli = {}
            for v in pl:
                livelli.setdefault(v.get("param"), set()).add(v.get("levelist"))
            n_liv = {len(x) for x in livelli.values()}
            minimo = LIVELLI_PL if ris == "0p1" else 13
            if set(livelli) != PARAMETRI_PL or len(n_liv) != 1 or min(n_liv) < minimo:
                mancano.add(f"livelli di pressione ({ {k: len(x) for k, x in livelli.items()} })")
            if len(sol) != 8 and not suolo_vecchio:
                mancano.add(f"suolo ({len(sol)} campi invece di 8)")
            if mancano:
                raise RuntimeError(f"passo {passo}: mancano {sorted(mancano)}")

            pezzi = list(rete.map(
                lambda gv: prendi(gv[0], int(gv[1]["_offset"]), int(gv[1]["_offset"]) + int(gv[1]["_length"]) - 1),
                voci))
            scaricati += sum(len(p) for p in pezzi)
            for r in calcolo.map(_ritaglia, pezzi, chunksize=4):
                fo.write(r)
            campi_per_passo[passo] = len(pezzi)
            print(f"{corsa} passo {passo:>2}: {len(pezzi)} campi, "
                  f"{scaricati / 1e9:.2f} GB scaricati, {time.time() - t0:.0f} s", flush=True)
    os.replace(percorso + ".parziale", percorso)
    secondi = time.time() - t0
    riassunto = {
        "corsa": corsa,
        "fonte": fonte,
        "risoluzione": ris.replace("0p", "0."),
        "riquadro_sud_nord_ovest_est": RIQUADRO,
        "passi": passi,
        "parametri_pl": sorted(PARAMETRI_PL),
        "campi_per_passo": campi_per_passo,
        "campi_totali": sum(campi_per_passo.values()),
        "scaricati_GB": round(scaricati / 1e9, 2),
        "file_MB": round(os.path.getsize(percorso) / 1e6, 2),
        "secondi": round(secondi),
        "creato_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M"),
    }
    with open(os.path.join(uscita, nome + ".json"), "w") as f:
        json.dump(riassunto, f, indent=1)
    with open(os.path.join(uscita, nome + ".md"), "w") as f:
        f.write(f"- **{corsa}** ({ris}) da {fonte}: {riassunto['campi_totali']} campi in {len(passi)} passi, "
                f"{riassunto['scaricati_GB']} GB scaricati, file {riassunto['file_MB']} MB, "
                f"{secondi / 60:.1f} minuti\n")
    print(json.dumps(riassunto), flush=True)
    return riassunto


def gia_archiviata(corsa, repo, token):
    data = corsa.split("_")[0]
    tag = f"ecmwf-{data[:4]}-{data[4:6]}"
    req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}",
                                 headers={"Authorization": f"Bearer {token}",
                                          "Accept": "application/vnd.github+json", **UA})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            nomi = {a["name"] for a in json.load(r).get("assets", [])}
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return False
        raise
    return f"ecmwf_0p1_{corsa}z.grib2" in nomi


def pianifica():
    richieste = os.environ.get("CORSE", "").split()
    if richieste:
        for c in richieste:
            if not re.fullmatch(r"\d{8}_(00|12)", c):
                sys.exit(f"corsa non valida: {c} (serve AAAAMMGG_00 o AAAAMMGG_12)")
        corse = richieste
    else:
        html = prendi(PORTALE + "/").decode("utf-8", "replace")
        nomi = {h.rstrip("/").split("/")[-1] for h in re.findall(r'href="([^"]+)"', html)}
        date = sorted(n for n in nomi if re.fullmatch(r"\d{8}", n))
        repo = os.environ["GITHUB_REPOSITORY"]
        token = os.environ["GH_TOKEN"]
        corse = []
        for d in date:
            for ora in ("00", "12"):
                c = f"{d}_{ora}"
                ultimo = PASSI[-1]
                completa = all(esiste(f"{cartella('portale', d, ora)}/{nome_file(d, ora, ultimo, t, 'index')}")
                               for t in ("pl", "sfc"))
                if completa and not gia_archiviata(c, repo, token):
                    corse.append(c)
    elenco = " ".join(corse)
    print(f"corse da archiviare: {elenco or 'nessuna'}")
    uscita = os.environ.get("GITHUB_OUTPUT")
    if uscita:
        with open(uscita, "a") as f:
            f.write(f"corse={elenco}\n")


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "pianifica":
        pianifica()
    elif len(sys.argv) >= 4 and sys.argv[1] == "corsa":
        def opzione(nome, predefinito):
            return sys.argv[sys.argv.index(nome) + 1] if nome in sys.argv else predefinito
        fonte = opzione("--fonte", "auto")
        ris = opzione("--risoluzione", "0p1")
        passi = opzione("--passi", None)
        passi = [int(x) for x in passi.split(",")] if passi else None
        archivia_corsa(sys.argv[2], sys.argv[3], fonte, ris, passi)
    else:
        sys.exit(__doc__)
