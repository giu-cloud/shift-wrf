"""Errore al largo per età del pezzo (F38 punto 3, `modello_meteo/cuciture_lettura_fable_07_12.md` sezione 3; 7/12/2026).

All'ora T = corsa + 12, sulle 6 scene delle cuciture, oltre 30 km da ogni terra: errore vettoriale medio del vento a
10 m contro l'analisi di ECMWF di quell'ora (la corsa delle T, passo 0), per i pezzi vivi a T
    B6 (partito da corsa + 9: 3 ore di modello), A (+6: 6 ore), C (+3: 9 ore)
e per la previsione di ECMWF da cui partono (corsa, passo +12).

    python deriva_pezzi.py CARTELLA_GRIB USCITA

CARTELLA_GRIB contiene phoenician_cuciture_<scena>_<pezzo>_1km.grb2 (release "cuciture"). ECMWF 0,25° dalla copia
Google dei dati aperti (solo 10u e 10v, letti a pezzi con l'indice), interpolato in modo bilineare sui punti della
griglia a 0,01° di Phoenician. La terra viene da global_land_mask (1 km); la distanza dalla terra si calcola su una
griglia a 0,01° allargata di 0,6° per lato, così conta anche la Calabria fuori dal dominio.
Dati ECMWF: © ECMWF, licenza CC BY 4.0.
"""
import datetime as dt
import json
import os
import sys
import urllib.request

import numpy as np
import eccodes as ec
from scipy import ndimage

GOOGLE = "https://storage.googleapis.com/ecmwf-open-data"
SCENE = ["20250112_00", "20250301_12", "20250313_00", "20250524_00", "20251226_00", "20260508_00"]
PEZZI = {"B6": 9, "A": 6, "C": 3}  # ore dalla corsa alla partenza di WRF
DISTANZA_KM = 30.0
UA = {"User-Agent": "phoenician-shift-wrf-deriva"}


def prendi(url, inizio=None, lunghezza=None):
    h = dict(UA)
    if inizio is not None:
        h["Range"] = f"bytes={inizio}-{inizio + lunghezza - 1}"
    for k in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120) as r:
                return r.read()
        except Exception as e:
            if k == 4:
                raise
            print(f"riprovo {url}: {e}", flush=True)


def vento_ecmwf(corsa, passo):
    """10u e 10v di ECMWF 0,25° (corsa datetime, passo in ore): lat (decrescenti), lon, u, v."""
    d, hh = corsa.strftime("%Y%m%d"), corsa.strftime("%H")
    base = f"{GOOGLE}/{d}/{hh}z/ifs/0p25/oper/{d}{hh}0000-{passo}h-oper-fc"
    voci = [json.loads(x) for x in prendi(base + ".index").decode().splitlines() if x.strip()]
    campi = {}
    for v in voci:
        if v.get("param") in ("10u", "10v") and v.get("levtype") == "sfc":
            buf = prendi(base + ".grib2", int(v["_offset"]), int(v["_length"]))
            h = ec.codes_new_from_message(buf)
            ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj")
            lat = ec.codes_get_array(h, "distinctLatitudes")
            lon = ec.codes_get_array(h, "distinctLongitudes")
            campi[v["param"]] = ec.codes_get_values(h).reshape(nj, ni)
            ec.codes_release(h)
    if set(campi) != {"10u", "10v"}:
        raise RuntimeError(f"{corsa} +{passo}: manca 10u o 10v")
    lon = np.where(lon > 180, lon - 360, lon)
    return lat, lon, campi["10u"], campi["10v"]


def interpola(lat, lon, campo, plat, plon):
    """Bilineare su griglia regolare; lat può essere decrescente; lon in -180..180 ordinata."""
    o = np.argsort(lon)
    lon, campo = lon[o], campo[:, o]
    if lat[0] > lat[-1]:
        lat, campo = lat[::-1], campo[::-1]
    fi = np.interp(plon, lon, np.arange(len(lon)))
    fj = np.interp(plat, lat, np.arange(len(lat)))
    i0, j0 = np.floor(fi).astype(int), np.floor(fj).astype(int)
    i1, j1 = np.minimum(i0 + 1, len(lon) - 1), np.minimum(j0 + 1, len(lat) - 1)
    a, b = fi - i0, fj - j0
    return ((1 - a) * (1 - b) * campo[j0, i0] + a * (1 - b) * campo[j0, i1]
            + (1 - a) * b * campo[j1, i0] + a * b * campo[j1, i1])


def leggi_pezzo(percorso, quando):
    """u, v a 10 m del GRIB di Phoenician all'istante 'quando' (datetime UTC), con lat e lon dei punti."""
    u = v = lat = lon = None
    with open(percorso, "rb") as f:
        while True:
            h = ec.codes_grib_new_from_file(f)
            if h is None:
                break
            rif = dt.datetime.strptime(f"{ec.codes_get(h, 'dataDate')}{ec.codes_get(h, 'dataTime'):04d}", "%Y%m%d%H%M")
            t = rif + dt.timedelta(minutes=ec.codes_get(h, "forecastTime"))
            nome = (ec.codes_get(h, "parameterCategory"), ec.codes_get(h, "parameterNumber"))
            if t == quando and nome in ((2, 2), (2, 3)):
                ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj")
                val = ec.codes_get_values(h).reshape(nj, ni)
                if lat is None:
                    lat = ec.codes_get_array(h, "latitudes").reshape(nj, ni)
                    lon = ec.codes_get_array(h, "longitudes").reshape(nj, ni)
                if nome == (2, 2):
                    u = val
                else:
                    v = val
            ec.codes_release(h)
    if u is None or v is None:
        raise RuntimeError(f"{percorso}: niente vento a {quando}")
    return lat, lon, u, v


def largo(lat, lon):
    """Maschera dei punti oltre DISTANZA_KM da ogni terra."""
    from global_land_mask import globe
    m = 0.6
    glat = np.arange(lat.min() - m, lat.max() + m + 1e-9, 0.01)
    glon = np.arange(lon.min() - m, lon.max() + m + 1e-9, 0.01)
    GL, GO = np.meshgrid(glat, glon, indexing="ij")
    terra = globe.is_land(GL, GO)
    dy = 1.112
    dx = 1.112 * np.cos(np.radians(lat.mean()))
    dist = ndimage.distance_transform_edt(~terra, sampling=(dy, dx))
    jj = np.clip(np.round((lat - glat[0]) / 0.01).astype(int), 0, len(glat) - 1)
    ii = np.clip(np.round((lon - glon[0]) / 0.01).astype(int), 0, len(glon) - 1)
    return dist[jj, ii] > DISTANZA_KM


def main():
    cartella, uscita = sys.argv[1], sys.argv[2]
    os.makedirs(uscita, exist_ok=True)
    righe, dati = [], []
    maschera = None
    for scena in SCENE:
        corsa = dt.datetime.strptime(scena, "%Y%m%d_%H")
        T = corsa + dt.timedelta(hours=12)
        r = {"scena": scena, "ora": T.strftime("%Y-%m-%d %H UTC")}
        campi = {}
        for pezzo in PEZZI:
            campi[pezzo] = leggi_pezzo(os.path.join(cartella, f"phoenician_cuciture_{scena}_{pezzo}_1km.grb2"), T)
        lat, lon = campi["C"][0], campi["C"][1]
        if maschera is None:
            maschera = largo(lat, lon)
            print(f"punti oltre {DISTANZA_KM:.0f} km da terra: {int(maschera.sum())} su {maschera.size}", flush=True)
        an = vento_ecmwf(T, 0)
        fc = vento_ecmwf(corsa, 12)
        ua = interpola(an[0], an[1], an[2], lat, lon)
        va = interpola(an[0], an[1], an[3], lat, lon)
        uf = interpola(fc[0], fc[1], fc[2], lat, lon)
        vf = interpola(fc[0], fc[1], fc[3], lat, lon)
        m = maschera
        r["ECMWF"] = float(np.hypot(uf - ua, vf - va)[m].mean())
        for pezzo, (_, _, u, v) in campi.items():
            r[pezzo] = float(np.hypot(u - ua, v - va)[m].mean())
        r["vento_analisi"] = float(np.hypot(ua, va)[m].mean())
        r["punti"] = int(m.sum())
        dati.append(r)
        print(json.dumps(r), flush=True)
    with open(os.path.join(uscita, "deriva.json"), "w") as f:
        json.dump(dati, f, indent=1)
    # la regola di Fable, scritta prima (cuciture_lettura_fable_07_12.md, sezione 3)
    cb = [r["C"] - r["B6"] for r in dati]
    media = float(np.mean(cb))
    if sum(x > 0.3 for x in cb) >= 4:
        esito = "Deriva"
    elif media < -0.3:
        esito = "Il giovane è peggio"
    elif abs(media) <= 0.3:
        esito = "Nessuna deriva"
    else:
        esito = "Nessuna delle tre righe (da scrivere in per_fable.md)"
    migliore = float(np.mean([min(r["B6"], r["A"], r["C"]) - r["ECMWF"] for r in dati]))
    righe = [f"# Errore al largo per età del pezzo (F38 punto 3)", "",
             f"Oltre {DISTANZA_KM:.0f} km da terra, {dati[0]['punti']} punti a 1 km. Errore vettoriale medio (m/s) contro "
             "l'analisi di ECMWF 0,25° all'ora corsa + 12.", "",
             "| Scena | Ora | Vento (analisi) | ECMWF +12 | B6 (3 h) | A (6 h) | C (9 h) | C − B6 |", "|---|---|---|---|---|---|---|---|"]
    for r, x in zip(dati, cb):
        righe.append(f"| {r['scena']} | {r['ora']} | {r['vento_analisi']:.2f} | {r['ECMWF']:.2f} | {r['B6']:.2f} | "
                     f"{r['A']:.2f} | {r['C']:.2f} | {x:+.2f} |")
    mm = {k: float(np.mean([r[k] for r in dati])) for k in ("vento_analisi", "ECMWF", "B6", "A", "C")}
    righe.append(f"| **media** | | {mm['vento_analisi']:.2f} | {mm['ECMWF']:.2f} | {mm['B6']:.2f} | {mm['A']:.2f} | "
                 f"{mm['C']:.2f} | {media:+.2f} |")
    righe += ["", f"- C − B6 oltre +0,3 in {sum(x > 0.3 for x in cb)} scene su 6; media {media:+.2f} m/s.",
              f"- **Esito secondo la regola: {esito}.**",
              f"- Il pezzo migliore di ogni scena contro la previsione di ECMWF: {migliore:+.2f} m/s in media "
              f"({'oltre +0,5: fermi prima di B1' if migliore > 0.5 else 'entro +0,5'})."]
    testo = "\n".join(righe)
    print(testo)
    with open(os.path.join(uscita, "deriva.md"), "w") as f:
        f.write(testo + "\n")


if __name__ == "__main__":
    main()
