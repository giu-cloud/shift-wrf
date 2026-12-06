"""Inventario per Phoenician Plus (richiesta F5 di Fable, 6/12/2026).

Niente corse di WRF: solo dati già esistenti e conti.

    python inventario_plus.py clima    USCITA   # classi di L = U/N alle Eolie
    python inventario_plus.py scene    USCITA   # passaggi Sentinel-1 della cassaforte
    python inventario_plus.py stazioni USCITA   # stazioni vicine alle Eolie (ISD, GHCNh)
    python inventario_plus.py rilievo  USCITA   # pendenze delle isole (Copernicus DEM 30 m)

Ognuno scrive USCITA/<nome>.md e USCITA/<nome>.json.
"""

import csv
import datetime as dt
import io
import json
import math
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import numpy as np

UA = {"User-Agent": "giu-cloud-shift-wrf-inventario"}
PUNTO = (38.75, 14.75)          # mare aperto a nord di Salina (punto di griglia ERA5)
BOX_EOLIE = (37.9, 38.95, 14.0, 15.5)
LIVELLI = [1000, 975, 950, 925, 900, 850]
G = 9.81
SETTIMANA = 7 * 86400
# classi provvisorie: centri di Fable 300, 600, 1200 m e neutra; confini a metà sul logaritmo
CONFINI_FINI = [0, 200, 300, 424, 600, 849, 1200, 1700, 2400, math.inf]
GOOGLE = "https://storage.googleapis.com/ecmwf-open-data"


def prendi(url, tentativi=5, timeout=180, intestazioni=None):
    attesa = 3
    for n in range(tentativi):
        try:
            req = urllib.request.Request(url, headers={**UA, **(intestazioni or {})})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403, 404) or n == tentativi - 1:
                raise
        except Exception:
            if n == tentativi - 1:
                raise
        time.sleep(attesa)
        attesa *= 2


def esiste(url):
    try:
        req = urllib.request.Request(url, headers=UA, method="HEAD")
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status == 200
    except Exception:
        return False


def scrivi(uscita, nome, righe, dati):
    os.makedirs(uscita, exist_ok=True)
    with open(os.path.join(uscita, nome + ".md"), "w") as f:
        f.write("\n".join(righe) + "\n")
    with open(os.path.join(uscita, nome + ".json"), "w") as f:
        json.dump(dati, f, indent=1, default=str)
    print("\n".join(righe))


# ------------------------------------------------------------------ clima

def serie_open_meteo(inizio, fine):
    """Serie oraria nel punto, provando prima ERA5 poi le previsioni storiche di IFS."""
    var = ["temperature_2m", "surface_pressure", "wind_speed_100m", "wind_direction_100m"]
    for p in LIVELLI:
        var += [f"temperature_{p}hPa", f"geopotential_height_{p}hPa",
                f"wind_speed_{p}hPa", f"wind_direction_{p}hPa"]
    fonti = [
        ("ERA5 (Open-Meteo, archivio)", "https://archive-api.open-meteo.com/v1/archive", {"models": "era5"}),
        ("GFS (Open-Meteo, previsioni storiche)", "https://historical-forecast-api.open-meteo.com/v1/forecast",
         {"models": "gfs_seamless"}),
        ("modello migliore (Open-Meteo, previsioni storiche)", "https://historical-forecast-api.open-meteo.com/v1/forecast",
         {"models": "best_match"}),
        ("ECMWF IFS 0,25 (Open-Meteo, previsioni storiche)", "https://historical-forecast-api.open-meteo.com/v1/forecast",
         {"models": "ecmwf_ifs025"}),
    ]
    for nome, base, extra in fonti:
        blocchi = []
        anni = []
        for anno in range(inizio.year, fine.year + 1):
            a = max(inizio, dt.date(anno, 1, 1))
            b = min(fine, dt.date(anno, 12, 31))
            q = {"latitude": PUNTO[0], "longitude": PUNTO[1], "start_date": a.isoformat(),
                 "end_date": b.isoformat(), "hourly": ",".join(var), "wind_speed_unit": "ms",
                 "timezone": "UTC", **extra}
            try:
                d = json.loads(prendi(base + "?" + urllib.parse.urlencode(q)))
            except Exception as e:
                print(f"{nome} {anno}: errore {e}", flush=True)
                continue
            h = d.get("hourly", {})
            # servono almeno 925 hPa con quota e temperatura
            t925 = h.get("temperature_925hPa")
            if not t925 or sum(x is not None for x in t925) < 0.5 * len(t925):
                print(f"{nome} {anno}: livelli di pressione assenti", flush=True)
                continue
            blocchi.append(h)
            anni.append(anno)
            time.sleep(1)
        if len(blocchi) >= 2:
            unita = {}
            for k in blocchi[0]:
                unita[k] = sum((b.get(k) or [None] * len(b["time"]) for b in blocchi), [])
            return f"{nome}, anni {anni[0]}-{anni[-1]} ({len(anni)})", unita
    return None, None


def calcola_L(h):
    tempi = np.array([np.datetime64(t) for t in h["time"]])
    n = len(tempi)

    def arr(k):
        v = h.get(k)
        if v is None:
            return np.full(n, np.nan)
        return np.array([np.nan if x is None else x for x in v], dtype=float)

    t2 = arr("temperature_2m") + 273.15
    ps = arr("surface_pressure")
    th_s = t2 * (1000.0 / ps) ** 0.2857
    zs, ths, us, vs = [], [], [], []
    for p in LIVELLI:
        z = arr(f"geopotential_height_{p}hPa")
        t = arr(f"temperature_{p}hPa") + 273.15
        ws = arr(f"wind_speed_{p}hPa")
        wd = arr(f"wind_direction_{p}hPa")
        zs.append(z)
        ths.append(t * (1000.0 / p) ** 0.2857)
        us.append(-ws * np.sin(np.radians(wd)))
        vs.append(-ws * np.cos(np.radians(wd)))
    zs, ths, us, vs = map(np.array, (zs, ths, us, vs))
    w100 = arr("wind_speed_100m")
    d100 = arr("wind_direction_100m")
    u100 = -w100 * np.sin(np.radians(d100))
    v100 = -w100 * np.cos(np.radians(d100))

    L = np.full(n, np.nan)
    U = np.full(n, np.nan)
    D = np.full(n, np.nan)
    N2 = np.full(n, np.nan)
    for i in range(n):
        z = zs[:, i]
        ok = np.isfinite(z) & np.isfinite(ths[:, i]) & (z > 2)
        if ok.sum() < 2 or not np.isfinite(th_s[i]):
            continue
        zz = np.concatenate([[2.0], z[ok]])
        tt = np.concatenate([[th_s[i]], ths[ok, i]])
        o = np.argsort(zz)
        zz, tt = zz[o], tt[o]
        if zz[-1] < 1000:
            continue
        th1000 = np.interp(1000.0, zz, tt)
        n2 = G / (0.5 * (th1000 + th_s[i])) * (th1000 - th_s[i]) / 998.0
        N2[i] = n2
        # vento medio vettoriale tra 100 e 1000 m
        okw = ok & np.isfinite(us[:, i]) & np.isfinite(vs[:, i])
        if not np.isfinite(u100[i]) or okw.sum() < 1:
            continue
        zw = np.concatenate([[100.0], z[okw]])
        uw = np.concatenate([[u100[i]], us[okw, i]])
        vw = np.concatenate([[v100[i]], vs[okw, i]])
        o = np.argsort(zw)
        zw, uw, vw = zw[o], uw[o], vw[o]
        griglia = np.linspace(100, 1000, 37)
        um = np.interp(griglia, zw, uw).mean()
        vm = np.interp(griglia, zw, vw).mean()
        U[i] = math.hypot(um, vm)
        D[i] = (math.degrees(math.atan2(-um, -vm)) + 360) % 360
        L[i] = U[i] / math.sqrt(n2) if n2 > 0 else math.inf
    return tempi, U, D, N2, L


def stagione(m):
    return {12: "inverno", 1: "inverno", 2: "inverno", 3: "primavera", 4: "primavera", 5: "primavera",
            6: "estate", 7: "estate", 8: "estate"}.get(m, "autunno")


def quadrante(d):
    if not np.isfinite(d):
        return "?"
    return ["N", "E", "S", "O"][int(((d + 45) % 360) // 90)]


def etichetta(lo, hi):
    return f"≥ {lo:.0f}" if hi == math.inf else f"{lo:.0f}-{hi:.0f}"


def clima(uscita):
    inizio, fine = dt.date(2021, 12, 1), dt.date(2026, 11, 30)
    nome, h = serie_open_meteo(inizio, fine)
    righe = ["# Clima delle classi L = U/N alle Eolie", ""]
    if h is None:
        righe.append("Nessuna fonte con i livelli di pressione raggiungibile (ERA5 e IFS di Open-Meteo).")
        scrivi(uscita, "clima", righe, {})
        return
    tempi, U, D, N2, L = calcola_L(h)
    validi = np.isfinite(U) & np.isfinite(N2)
    mesi = tempi.astype("datetime64[M]").astype(int) % 12 + 1
    righe += [f"- Fonte: {nome}, punto {PUNTO[0]} N {PUNTO[1]} E (mare aperto a nord di Salina).",
              f"- Periodo: {inizio} - {fine}, ore valide {int(validi.sum())} su {len(tempi)}.",
              "- U: vento medio vettoriale tra 100 e 1.000 m. N: stabilità in blocco tra 2 m e 1.000 m "
              "(temperatura potenziale). L = U / N; neutra o instabile se N² ≤ 0.", ""]
    lento = validi & (U < 3)
    righe.append(f"- Ore con U sotto 3 m/s (Plus non si applica): {100 * lento.sum() / validi.sum():.1f}%.")
    righe.append(f"- Ore con N² ≤ 0 (neutra o instabile): {100 * (validi & (N2 <= 0)).sum() / validi.sum():.1f}%.")
    righe.append("")

    def tabella(maschera_base, titolo):
        nonlocal righe
        righe += [f"## {titolo}", "",
                  "| L (m) | tutte | inverno | primavera | estate | autunno | N | E | S | O |",
                  "|---|---|---|---|---|---|---|---|---|---|"]
        tot = maschera_base.sum()
        st = np.array([stagione(m) for m in mesi])
        qu = np.array([quadrante(d) for d in D])
        colonne = [maschera_base] + [maschera_base & (st == s) for s in ("inverno", "primavera", "estate", "autunno")] \
            + [maschera_base & (qu == q) for q in ("N", "E", "S", "O")]
        risultati = {}
        for lo, hi in zip(CONFINI_FINI[:-1], CONFINI_FINI[1:]):
            classe = (N2 > 0) & (L >= lo) & (L < hi)
            celle = []
            for c in colonne:
                base = c.sum()
                celle.append(f"{100 * (c & classe).sum() / base:.1f}" if base else "-")
            righe.append(f"| {etichetta(lo, hi)} | " + " | ".join(celle) + " |")
            risultati[etichetta(lo, hi)] = int((maschera_base & classe).sum())
        celle = []
        for c in colonne:
            base = c.sum()
            celle.append(f"{100 * (c & (N2 <= 0)).sum() / base:.1f}" if base else "-")
        righe.append("| neutra o instabile | " + " | ".join(celle) + " |")
        risultati["neutra"] = int((maschera_base & (N2 <= 0)).sum())
        righe.append("")
        righe.append(f"Percentuali delle ore di ogni colonna; ore in tutto: {int(tot)}.")
        righe.append("")
        return risultati

    r_tutte = tabella(validi, "Tutte le ore")
    r_ventose = tabella(validi & (U >= 3), "Solo con U ≥ 3 m/s (dove Plus si applica)")
    # classi provvisorie di Fable
    righe += ["## Classi provvisorie (confini a metà sul logaritmo tra 300, 600, 1.200 m; neutra oltre 2.400 o N² ≤ 0)", ""]
    m = validi & (U >= 3)
    cl = {
        "1 (L < 424)": m & (N2 > 0) & (L < 424),
        "2 (424-849)": m & (N2 > 0) & (L >= 424) & (L < 849),
        "3 (849-2.400)": m & (N2 > 0) & (L >= 849) & (L < 2400),
        "4 (≥ 2.400 o N² ≤ 0)": m & ((N2 <= 0) | (L >= 2400)),
    }
    for k, v in cl.items():
        righe.append(f"- classe {k}: {100 * v.sum() / m.sum():.1f}% delle ore ventose")
    righe.append("")
    # serie compatta per le scene
    np.savez_compressed(os.path.join(uscita, "serie_L.npz"), tempo=tempi.astype("datetime64[s]").astype("int64"),
                        U=U, D=D, N2=N2, L=np.where(np.isinf(L), 1e9, L))
    scrivi(uscita, "clima", righe, {"fonte": nome, "punto": PUNTO, "tutte": r_tutte, "ventose": r_ventose,
                                    "classi_provvisorie": {k: int(v.sum()) for k, v in cl.items()}})


# ------------------------------------------------------------------ scene

def file_radar_eolie(token):
    """I file del radar sulle Eolie: release costa-sar di shift-grib (le 10 aree di partenza) o radar di lens."""
    trovati = []
    for repo, tag in (("giu-cloud/shift-grib", "costa-sar"), ("giu-cloud/lens", "radar")):
        req = urllib.request.Request(f"https://api.github.com/repos/{repo}/releases/tags/{tag}",
                                     headers={**UA, "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                rel = json.load(r)
        except Exception as e:
            print(f"{repo} {tag}: {e}", flush=True)
            continue
        nomi = [a["name"] for a in rel.get("assets", [])]
        print(f"{repo} {tag}: {len(nomi)} file; con eolie: {[n for n in nomi if 'eolie' in n.lower()]}", flush=True)
        trovati += [(f"{repo}:{a['name']}", a["browser_download_url"]) for a in rel.get("assets", [])
                    if "eolie" in a["name"].lower() and a["name"].endswith(".npz")]
        if trovati:
            break
    return trovati


def corsa_17h(t):
    """Corsa 00/12 da cui Phoenician partirebbe circa 17 ore prima del passaggio."""
    r = t - dt.timedelta(hours=15)
    r = r.replace(minute=0, second=0, microsecond=0, hour=0 if r.hour < 12 else 12)
    return r


def contenuto_ecmwf(r):
    """Che cosa c'è nella copia Google per la corsa r, al passo 12."""
    d, hh = r.strftime("%Y%m%d"), r.strftime("%H")
    risultati = {}
    for ris, nomi in (("0p1", [f"{d}{hh}0000-12h-oper-fc-pl.index", f"{d}{hh}0000-12h-oper-fc-sfc.index"]),
                      ("0p25", [f"{d}{hh}0000-12h-oper-fc.index"])):
        voci = []
        for n in nomi:
            try:
                testo = prendi(f"{GOOGLE}/{d}/{hh}z/ifs/{ris}/oper/{n}", tentativi=2, timeout=60).decode()
                voci += [json.loads(x) for x in testo.splitlines() if x.strip()]
            except Exception:
                voci = None
                break
        if voci:
            liv = sorted({int(v["levelist"]) for v in voci if v.get("param") == "gh" and "levelist" in v})
            param = sorted({v.get("param") for v in voci if v.get("levtype") != "pl"})
            suolo = [p for p in param if p in ("sot", "vsw", "stl1", "stl2", "swvl1", "swvl2", "st", "sm")]
            risultati[ris] = {"livelli_gh": liv, "suolo": suolo, "superficie": param}
    return risultati


def scene(uscita):
    token = os.environ.get("GH_TOKEN", "")
    righe = ["# Passaggi di Sentinel-1 sulle Eolie nelle settimane della cassaforte", ""]
    try:
        files = file_radar_eolie(token)
    except Exception as e:
        righe.append(f"Release `radar` di `giu-cloud/lens` non leggibile: {e}")
        scrivi(uscita, "scene", righe, {})
        return
    righe.append(f"- File del radar: {', '.join(n for n, _ in files)}")
    tutti = []
    for nome, url in files:
        z = np.load(io.BytesIO(prendi(url)), allow_pickle=False)
        t = z["time"].astype(float)
        # costa.py salva il giorno in ore dal 1970 (prodotto giornaliero): l'ora del passaggio
        # sulle Eolie è circa le 05 UTC in discesa (desc) e le 17 UTC in salita (asc)
        secondi = t * 3600 if np.nanmax(t) < 1e8 else t
        secondi = np.floor(secondi / 86400) * 86400 + (17 if "-asc" in nome else 5) * 3600
        ws = z["wind_speed"] if "wind_speed" in z.files else None
        for i, s in enumerate(secondi):
            if not np.isfinite(s):
                continue
            media = float(np.nanmean(ws[i])) if ws is not None else float("nan")
            celle = int(np.isfinite(ws[i]).sum()) if ws is not None else 0
            tutti.append((int(s), nome, media, celle))
    tutti.sort()
    # un passaggio = tempi entro 30 minuti
    passaggi = []
    for s, nome, media, celle in tutti:
        if passaggi and s - passaggi[-1]["t"] < 1800:
            if celle > passaggi[-1]["celle"]:
                passaggi[-1].update(t=s, fonte=nome, vento_radar=media, celle=celle)
            continue
        passaggi.append({"t": s, "fonte": nome, "vento_radar": media, "celle": celle})
    cass = [p for p in passaggi if (p["t"] // SETTIMANA) % 5 == 2]
    righe.append(f"- Passaggi in tutto: {len(passaggi)}; nelle settimane della cassaforte "
                 f"((t // 7 giorni) % 5 == 2): {len(cass)}.")
    serie = None
    percorso = os.path.join(uscita, "serie_L.npz")
    if os.path.exists(percorso):
        serie = np.load(percorso)
    righe += ["", "| Data e ora (UTC) | Celle radar | Vento radar medio (m/s) | U 100-1000 m (m/s) | da | L (m) | "
              "Corsa ECMWF (−17 h circa) | ECMWF nella copia Google | ICON-2I |",
              "|---|---|---|---|---|---|---|---|---|"]
    dati = []
    for p in cass:
        t = dt.datetime.fromtimestamp(p["t"], dt.timezone.utc).replace(tzinfo=None)
        U = D = L = float("nan")
        if serie is not None:
            k = int(np.argmin(np.abs(serie["tempo"] - p["t"])))
            if abs(int(serie["tempo"][k]) - p["t"]) <= 3600:
                U, D, L = float(serie["U"][k]), float(serie["D"][k]), float(serie["L"][k])
        r = corsa_17h(t)
        cont = contenuto_ecmwf(r)
        ecm = "; ".join(f"{k}: {len(v['livelli_gh'])} livelli, suolo {'/'.join(v['suolo']) if v['suolo'] else 'no'}" for k, v in cont.items()) or "no"
        icon = "sì" if t.date() >= dt.date(2025, 4, 13) else "no"
        Ls = "neutra" if L >= 1e8 else (f"{L:.0f}" if np.isfinite(L) else "-")
        righe.append(f"| {t:%Y-%m-%d %H:%M} | {p['celle']} | {p['vento_radar']:.1f} | {U:.1f} | {quadrante(D)} | {Ls} | "
                     f"{r:%Y-%m-%d %H}z | {ecm} | {icon} |")
        dati.append({"t": t.isoformat(), "celle": p["celle"], "vento_radar": p["vento_radar"], "U": U, "D": D, "L": L,
                     "corsa": r.isoformat(), "ecmwf": cont, "icon2i": icon})
    scrivi(uscita, "scene", righe, {"passaggi": len(passaggi), "cassaforte": dati})


# ------------------------------------------------------------------ stazioni

def stazioni(uscita):
    s, n, o, e = BOX_EOLIE
    righe = ["# Stazioni vicine alle Eolie (ISD e GHCNh di NOAA)", "",
             f"Riquadro {s}-{n} N, {o}-{e} E.", ""]
    dati = {}
    try:
        testo = prendi("https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv").decode("latin-1")
        righe += ["## ISD", "", "| Codice | Nome | Lat | Lon | Quota | Dal | Al |", "|---|---|---|---|---|---|---|"]
        lista = []
        for r in csv.DictReader(io.StringIO(testo)):
            try:
                la, lo = float(r["LAT"]), float(r["LON"])
            except (ValueError, KeyError):
                continue
            if s <= la <= n and o <= lo <= e:
                lista.append(r)
                righe.append(f"| {r['USAF']}-{r['WBAN']} | {r['STATION NAME']} | {la:.3f} | {lo:.3f} | {r['ELEV(M)']} | "
                             f"{r['BEGIN']} | {r['END']} |")
        dati["isd"] = lista
        righe.append("")
        # quante misure di vento negli anni del radar
        righe += ["### Misure di vento per anno (ISD, file global-hourly)", "",
                  "| Stazione | 2024 | 2025 | 2026 | Ore tipiche |", "|---|---|---|---|---|"]
        conteggi = {}
        for r in lista:
            codice = f"{r['USAF']}{r['WBAN']}"
            celle, ore = [], {}
            for anno in (2024, 2025, 2026):
                try:
                    testo2 = prendi(f"https://www.ncei.noaa.gov/data/global-hourly/access/{anno}/{codice}.csv",
                                    tentativi=2).decode("latin-1")
                    if not testo2.startswith('"STATION"'):
                        raise ValueError("non è un file di misure")
                    righe2 = list(csv.DictReader(io.StringIO(testo2)))
                    buone = [x for x in righe2 if x.get("WND", "").split(",")[3:4] != ["9999"]]
                    celle.append(str(len(buone)))
                    for x in buone:
                        h = x["DATE"][11:13]
                        ore[h] = ore.get(h, 0) + 1
                except Exception:
                    celle.append("0")
            tipiche = ", ".join(sorted(ore, key=lambda k: -ore[k])[:8])
            conteggi[codice] = celle
            righe.append(f"| {r['STATION NAME']} | " + " | ".join(celle) + f" | {tipiche} |")
        dati["isd_conteggi"] = conteggi
        righe.append("")
    except Exception as ex:
        righe.append(f"ISD non raggiungibile: {ex}")
    try:
        testo = prendi("https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly/doc/ghcnh-station-list.csv").decode("latin-1")
        righe += ["## GHCNh", "", "| Codice | Nome | Lat | Lon | Quota |", "|---|---|---|---|---|"]
        lista = []
        for r in csv.reader(io.StringIO(testo)):
            if len(r) < 6:
                continue
            try:
                la, lo = float(r[1]), float(r[2])
            except ValueError:
                continue
            if s <= la <= n and o <= lo <= e:
                lista.append(r)
                righe.append(f"| {r[0].strip()} | {r[5].strip()} | {la:.3f} | {lo:.3f} | {r[3].strip()} |")
        dati["ghcnh"] = lista
        righe.append("")
    except Exception as ex:
        righe.append(f"GHCNh non raggiungibile: {ex}")
    scrivi(uscita, "stazioni", righe, dati)


# ------------------------------------------------------------------ rilievo

ISOLE = {
    "Alicudi": (38.52, 38.57, 14.32, 14.38),
    "Filicudi": (38.54, 38.60, 14.52, 14.61),
    "Salina": (38.53, 38.60, 14.79, 14.90),
    "Lipari": (38.42, 38.53, 14.90, 15.00),
    "Vulcano": (38.36, 38.43, 14.93, 15.00),
    "Panarea": (38.62, 38.65, 15.05, 15.09),
    "Stromboli": (38.77, 38.82, 15.18, 15.25),
}


def tessera(lat, lon):
    nome = f"Copernicus_DSM_COG_10_N{lat:02d}_00_E{lon:03d}_00_DEM"
    return f"https://copernicus-dem-30m.s3.amazonaws.com/{nome}/{nome}.tif"


def rilievo(uscita):
    import rasterio
    righe = ["# Pendenze delle Eolie (Copernicus DEM 30 m, media su celle quadrate)", ""]
    tessere = {}
    for lon in (14, 15):
        url = tessera(38, lon)
        try:
            with rasterio.open(url) as src:
                tessere[lon] = (src.read(1).astype(float), src.transform)
        except Exception as ex:
            righe.append(f"- tessera E{lon:03d} non leggibile: {ex}")
    if not tessere:
        scrivi(uscita, "rilievo", righe, {})
        return
    righe += ["Per ogni maglia: quota massima della media di cella, pendenza massima e 95° percentile tra celle "
              "di terra (gradi). A 1 km anche l'inviluppo (massimo dei punti a 30 m nella cella).", "",
              "| Isola | Cima 30 m | 250 m: cima / pend. max / p95 | 333 m: cima / pend. max / p95 | "
              "1 km: cima / pend. max | 1 km inviluppo: cima / pend. max |",
              "|---|---|---|---|---|---|"]
    dati = {}
    for isola, (s, n, o, e) in ISOLE.items():
        lon_t = 14 if o < 15 else 15
        if lon_t not in tessere:
            continue
        z, tr = tessere[lon_t]
        # margine di 2 km intorno all'isola
        s2, n2, o2, e2 = s - 0.02, n + 0.02, o - 0.025, e + 0.025
        c0 = int((o2 - tr.c) / tr.a)
        c1 = int((e2 - tr.c) / tr.a)
        r0 = int((n2 - tr.f) / tr.e)
        r1 = int((s2 - tr.f) / tr.e)
        sub = np.clip(z[r0:r1, c0:c1], 0, None)
        sub = np.nan_to_num(sub, nan=0.0)
        dy = abs(tr.e) * 111320.0
        dx = tr.a * 111320.0 * math.cos(math.radians(0.5 * (s + n)))
        cima = float(sub.max())
        ris = {"cima_30m": cima}
        celle_txt = []
        for maglia in (250, 333, 1000):
            ky = max(1, int(round(maglia / dy)))
            kx = max(1, int(round(maglia / dx)))
            ny, nx = sub.shape[0] // ky, sub.shape[1] // kx
            blocchi = sub[:ny * ky, :nx * kx].reshape(ny, ky, nx, kx)
            media = blocchi.mean(axis=(1, 3))
            gy, gx = np.gradient(media, ky * dy, kx * dx)
            pend = np.degrees(np.arctan(np.hypot(gx, gy)))
            terra = media > 1
            p95 = float(np.percentile(pend[terra], 95)) if terra.any() else 0.0
            ris[f"{maglia}"] = {"cima": float(media.max()), "pend_max": float(pend.max()), "p95": p95}
            if maglia == 1000:
                inv = blocchi.max(axis=(1, 3))
                gy, gx = np.gradient(inv, ky * dy, kx * dx)
                pinv = np.degrees(np.arctan(np.hypot(gx, gy)))
                ris["1000_inviluppo"] = {"cima": float(inv.max()), "pend_max": float(pinv.max())}
        dati[isola] = ris
        righe.append(f"| {isola} | {cima:.0f} | {ris['250']['cima']:.0f} / {ris['250']['pend_max']:.0f}° / {ris['250']['p95']:.0f}° | "
                     f"{ris['333']['cima']:.0f} / {ris['333']['pend_max']:.0f}° / {ris['333']['p95']:.0f}° | "
                     f"{ris['1000']['cima']:.0f} / {ris['1000']['pend_max']:.0f}° | "
                     f"{ris['1000_inviluppo']['cima']:.0f} / {ris['1000_inviluppo']['pend_max']:.0f}° |")
    righe.append("")
    righe.append("Media su celle quadrate: WPS interpola in modo un po' diverso (e liscia), quindi i numeri sono indicativi.")
    scrivi(uscita, "rilievo", righe, dati)


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("clima", "scene", "stazioni", "rilievo"):
        sys.exit(__doc__)
    globals()[sys.argv[1]](sys.argv[2])
