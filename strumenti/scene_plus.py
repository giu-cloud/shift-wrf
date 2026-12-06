"""Liste delle scene per Phoenician Plus (richiesta F10 di Fable, 6/12/2026).

    python scene_plus.py serie_L.npz USCITA

Regole (da modello_meteo/plus_soglie_scene_fable_06_12.md):
- passaggi di Sentinel-1 sulle Eolie dai file del radar (release costa-sar di shift-grib);
- scena "piena" se il radar copre almeno 1.000 celle dell'area (solo copertura, non vento);
- ora vera del passaggio dal catalogo del Copernicus Data Space;
- ventosa se ECMWF (corsa delle 00 o 12 circa 17 ore prima, 0,25°) dà vento medio a 10 m sopra 4 m/s
  sui punti di mare dell'area all'ora del passaggio; quadrante dalla direzione media di ECMWF;
- classe di L = U / N dalla serie GFS dell'inventario (soglie 424, 849, 2.400 m);
- sorteggi con random.Random(20261206), in quest'ordine:
  1. cassaforte: tutte le ventose piene + 12 deboli piene;
  2. fuori dalla cassaforte: fino a 5 piene ventose per ciascuno dei quadranti N, E, S;
  3. passo A: 2 piene ventose per ciascuna delle classi 1, 2, 3, fuori dalla cassaforte e fuori dalla lista 2.
"""

import datetime as dt
import io
import json
import math
import os
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import numpy as np

UA = {"User-Agent": "giu-cloud-shift-wrf-scene"}
GOOGLE = "https://storage.googleapis.com/ecmwf-open-data"
CDSE = "https://catalogue.dataspace.copernicus.eu/odata/v1/Products"
AREA = (38.00, 38.86, 14.25, 15.30)   # riquadro "eolie" del radar di Lens
CENTRO = (38.55, 14.85)
SETTIMANA = 7 * 86400
SEME = 20261206


def prendi(url, inizio=None, fine=None, tentativi=5, timeout=120):
    attesa = 2
    for n in range(tentativi):
        try:
            req = urllib.request.Request(url, headers=UA)
            if inizio is not None:
                req.add_header("Range", f"bytes={inizio}-{fine}")
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code in (400, 403, 404) or n == tentativi - 1:
                raise
        except Exception:
            if n == tentativi - 1:
                raise
        time.sleep(attesa)
        attesa *= 2


# ------------------------------------------------------------------ radar

def passaggi_radar(token):
    req = urllib.request.Request("https://api.github.com/repos/giu-cloud/shift-grib/releases/tags/costa-sar",
                                 headers={**UA, "Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        rel = json.load(r)
    lista = []
    for a in rel["assets"]:
        n = a["name"]
        if "eolie" not in n or not n.endswith(".npz"):
            continue
        z = np.load(io.BytesIO(prendi(a["browser_download_url"])))
        t = z["time"].astype(float)
        sec = t * 3600 if np.nanmax(t) < 1e8 else t
        ws = z["wind_speed"]
        piattaforma = "S1A" if "s1a" in n else "S1C"
        verso = "ASCENDING" if "-asc" in n else "DESCENDING"
        for i, s in enumerate(sec):
            if not np.isfinite(s):
                continue
            giorno = dt.datetime.fromtimestamp(math.floor(s / 86400) * 86400, dt.timezone.utc).replace(tzinfo=None)
            celle = int(np.isfinite(ws[i]).sum())
            lista.append({"giorno": giorno, "piattaforma": piattaforma, "verso": verso, "celle": celle})
    # un passaggio per giorno e verso: tengo quello con più celle
    unici = {}
    for p in lista:
        k = (p["giorno"], p["verso"])
        if k not in unici or p["celle"] > unici[k]["celle"]:
            unici[k] = p
    return sorted(unici.values(), key=lambda p: (p["giorno"], p["verso"] != "DESCENDING"))


def ora_vera(p):
    """Ora del passaggio dal catalogo del Copernicus Data Space (prodotti IW sopra le Eolie)."""
    ora = 5 if p["verso"] == "DESCENDING" else 17
    a = p["giorno"] + dt.timedelta(hours=ora - 2)
    b = p["giorno"] + dt.timedelta(hours=ora + 2)
    filtro = (f"Collection/Name eq 'SENTINEL-1' and "
              f"OData.CSC.Intersects(area=geography'SRID=4326;POLYGON(({AREA[2]} {AREA[0]},{AREA[3]} {AREA[0]},"
              f"{AREA[3]} {AREA[1]},{AREA[2]} {AREA[1]},{AREA[2]} {AREA[0]}))') and "
              f"ContentDate/Start gt {a:%Y-%m-%dT%H:%M:%S}.000Z and ContentDate/Start lt {b:%Y-%m-%dT%H:%M:%S}.000Z")
    url = CDSE + "?" + urllib.parse.urlencode({"$filter": filtro, "$orderby": "ContentDate/Start", "$top": "50"})
    try:
        d = json.loads(prendi(url, tentativi=3))
    except Exception as e:
        return None, f"catalogo: {e}"
    # le fette IW (circa 25 s l'una) dello stesso tipo che toccano l'area: ora media del tratto
    fette = {}
    for v in d.get("value", []):
        nome = v.get("Name", "")
        if not nome.startswith(p["piattaforma"]) or "_IW_" not in nome:
            continue
        tipo = nome.split("_")[2]          # GRDH, SLC_, OCN_, RAW_
        s = dt.datetime.fromisoformat(v["ContentDate"]["Start"].replace("Z", "+00:00")).replace(tzinfo=None)
        e = dt.datetime.fromisoformat(v["ContentDate"]["End"].replace("Z", "+00:00")).replace(tzinfo=None)
        fette.setdefault(tipo, []).append((s, e, nome))
    if not fette:
        return None, "nessun prodotto IW nel catalogo"
    tipo = next((t for t in ("GRDH", "OCN", "SLC") if t in fette), next(iter(fette)))
    inizio = min(x[0] for x in fette[tipo])
    fine = max(x[1] for x in fette[tipo])
    return inizio + (fine - inizio) / 2, f"{tipo} {len(fette[tipo])} fette, {inizio:%H:%M:%S}-{fine:%H:%M:%S}"


# ------------------------------------------------------------------ ECMWF

_indici = {}
_maschera = None


def campo(data, ora, passo, param, decodifica):
    chiave = (data, ora, passo)
    base = f"{GOOGLE}/{data}/{ora}z/ifs/0p25/oper/{data}{ora}0000-{passo}h-oper-fc"
    if chiave not in _indici:
        testo = prendi(base + ".index").decode()
        _indici[chiave] = [json.loads(x) for x in testo.splitlines() if x.strip()]
    v = next(x for x in _indici[chiave] if x.get("param") == param and x.get("levtype") == "sfc")
    buf = prendi(base + ".grib2", int(v["_offset"]), int(v["_offset"]) + int(v["_length"]) - 1)
    return decodifica(buf)


def decodifica_area(buf):
    import eccodes as ec
    g = ec.codes_new_from_message(buf)
    ni, nj = ec.codes_get(g, "Ni"), ec.codes_get(g, "Nj")
    la1, lo1 = ec.codes_get(g, "latitudeOfFirstGridPointInDegrees"), ec.codes_get(g, "longitudeOfFirstGridPointInDegrees")
    d = ec.codes_get(g, "iDirectionIncrementInDegrees")
    v = ec.codes_get_values(g).reshape(nj, ni)
    ec.codes_release(g)
    lats = la1 - d * np.arange(nj)
    lons = ((lo1 + d * np.arange(ni) + 180) % 360) - 180
    r = (lats >= AREA[0]) & (lats <= AREA[1])
    c = (lons >= AREA[2]) & (lons <= AREA[3])
    return v[np.ix_(r, c)]


def vento_ecmwf(t):
    """Vento medio a 10 m sul mare dell'area all'ora t, dalla corsa delle 00/12 circa 17 ore prima."""
    global _maschera
    r = t - dt.timedelta(hours=15)
    r = r.replace(minute=0, second=0, microsecond=0, hour=0 if r.hour < 12 else 12)
    anticipo = (t - r).total_seconds() / 3600
    p1 = int(anticipo // 3) * 3
    w = (anticipo - p1) / 3
    data, ora = r.strftime("%Y%m%d"), r.strftime("%H")
    if _maschera is None:
        _maschera = campo(data, ora, 0, "lsm", decodifica_area) < 0.5
    u = (1 - w) * campo(data, ora, p1, "10u", decodifica_area) + w * campo(data, ora, p1 + 3, "10u", decodifica_area)
    v = (1 - w) * campo(data, ora, p1, "10v", decodifica_area) + w * campo(data, ora, p1 + 3, "10v", decodifica_area)
    m = _maschera
    forza = float(np.hypot(u, v)[m].mean())
    um, vm = float(u[m].mean()), float(v[m].mean())
    direzione = (math.degrees(math.atan2(-um, -vm)) + 360) % 360
    return forza, direzione, f"{r:%Y-%m-%d %H}z +{anticipo:.1f} h"


def quadrante(d):
    return ["N", "E", "S", "O"][int(((d + 45) % 360) // 90)]


def classe(L):
    if not np.isfinite(L):
        return "?"
    if L >= 2400:
        return "4"
    return "1" if L < 424 else ("2" if L < 849 else "3")


# ------------------------------------------------------------------ principale

def main():
    serie_file, uscita = sys.argv[1], sys.argv[2]
    os.makedirs(uscita, exist_ok=True)
    serie = np.load(serie_file)
    token = os.environ.get("GH_TOKEN", "")
    passaggi = passaggi_radar(token)
    print(f"passaggi: {len(passaggi)}", flush=True)
    scene = []
    for i, p in enumerate(passaggi):
        if p["celle"] < 1000:
            continue
        t, fonte = ora_vera(p)
        ora_dal_catalogo = t is not None
        if t is None:
            t = p["giorno"] + dt.timedelta(hours=5 if p["verso"] == "DESCENDING" else 17)
        ts = t.replace(tzinfo=dt.timezone.utc).timestamp()
        try:
            forza, direzione, corsa = vento_ecmwf(t)
        except Exception as e:
            print(f"{t}: ECMWF non disponibile ({e})", flush=True)
            continue
        k = int(np.argmin(np.abs(serie["tempo"] - ts)))
        L = float(serie["L"][k]) if abs(serie["tempo"][k] - ts) <= 3600 else float("nan")
        scene.append({
            "ora": t.strftime("%Y-%m-%d %H:%M"), "ora_dal_catalogo": ora_dal_catalogo, "prodotto": fonte,
            "piattaforma": p["piattaforma"], "verso": p["verso"], "celle": p["celle"],
            "cassaforte": int(ts // SETTIMANA) % 5 == 2,
            "ecmwf_vento": round(forza, 2), "ecmwf_dir": round(direzione), "quadrante": quadrante(direzione),
            "corsa": corsa, "L": L, "classe": classe(L), "ventosa": forza > 4.0,
        })
        if i % 25 == 0:
            print(f"{i}/{len(passaggi)} {t} {forza:.1f} m/s {quadrante(direzione)} L={L:.0f}", flush=True)

    rng = random.Random(SEME)
    cass_v = [s for s in scene if s["cassaforte"] and s["ventosa"]]
    cass_d = sorted([s for s in scene if s["cassaforte"] and not s["ventosa"]], key=lambda s: s["ora"])
    deboli = rng.sample(cass_d, min(12, len(cass_d)))
    lista1 = sorted(cass_v + deboli, key=lambda s: s["ora"])
    fuori = [s for s in scene if not s["cassaforte"] and s["ventosa"]]
    lista2 = []
    for q in ("N", "E", "S"):
        pool = sorted([s for s in fuori if s["quadrante"] == q], key=lambda s: s["ora"])
        lista2 += rng.sample(pool, min(5, len(pool)))
    lista2.sort(key=lambda s: s["ora"])
    usate = {s["ora"] for s in lista2}
    listaA = []
    for c in ("1", "2", "3"):
        pool = sorted([s for s in fuori if s["classe"] == c and s["ora"] not in usate], key=lambda s: s["ora"])
        listaA += rng.sample(pool, min(2, len(pool)))
    listaA.sort(key=lambda s: s["ora"])

    with open(os.path.join(uscita, "scene_plus.json"), "w") as f:
        json.dump({"seme": SEME, "tutte_piene": scene, "cassaforte": lista1, "fuori_NES": lista2, "passo_A": listaA},
                  f, indent=1, default=str)

    def tabella(lista):
        r = ["| Ora (UTC) | Ora dal catalogo | ECMWF 10 m (m/s) | da | Quadrante | L (m) | Classe | Celle | Corsa ECMWF |",
             "|---|---|---|---|---|---|---|---|---|"]
        for s in lista:
            Ls = "neutra" if s["L"] >= 1e8 else (f"{s['L']:.0f}" if np.isfinite(s["L"]) else "-")
            r.append(f"| {s['ora']} | {'sì' if s['ora_dal_catalogo'] else 'no (nominale)'} | {s['ecmwf_vento']:.1f} | "
                     f"{s['ecmwf_dir']}° | {s['quadrante']} | {Ls} | {s['classe']} | {s['celle']} | {s['corsa']} |")
        return r

    righe = ["# Scene per Phoenician Plus", "",
             f"- Scene piene con ECMWF disponibile: {len(scene)}; nella cassaforte {sum(s['cassaforte'] for s in scene)}, "
             f"ventose {len(cass_v)}, deboli {len(cass_d)}.",
             f"- Ora vera dal catalogo per {sum(s['ora_dal_catalogo'] for s in scene)} scene su {len(scene)}.",
             f"- Fuori dalla cassaforte, ventose per quadrante: " +
             ", ".join(f"{q} {sum(1 for s in fuori if s['quadrante'] == q)}" for q in "NESO") + ".",
             f"- Fuori dalla cassaforte, ventose per classe: " +
             ", ".join(f"{c} {sum(1 for s in fuori if s['classe'] == c)}" for c in "1234") + ".", "",
             f"## Lista 1: cassaforte ({len(lista1)} scene: {len(cass_v)} ventose + {len(deboli)} deboli sorteggiate)", ""]
    righe += tabella(lista1) + ["", f"## Lista 2: fuori dalla cassaforte, quadranti N, E, S ({len(lista2)} scene)", ""]
    righe += tabella(lista2) + ["", f"## Passo A ({len(listaA)} scene: 2 per classe 1, 2, 3)", ""]
    righe += tabella(listaA)
    with open(os.path.join(uscita, "scene_plus.md"), "w") as f:
        f.write("\n".join(righe) + "\n")
    print("\n".join(righe))


if __name__ == "__main__":
    main()
