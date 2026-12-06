"""Il nord-est al largo il 29/11/2026: Ustica osservata contro il modello (F21, punto 3), e il mareografo di Palermo.

    python sonda_ustica.py CARTELLA_ECMWF GRIB_PHOENICIAN_1KM > ustica.md

1. Ustica (WMO 16400): osservazioni orarie dal NCEI (Global Hourly / ISD, dominio pubblico), 29/11 dalle 03 alle 15 UTC.
2. Il modello al largo:
   - ECMWF 0,1° della corsa delle 00 del 29/11 (quella da cui parte Phoenician) nel punto di Ustica, alle 06, 09, 12 UTC;
   - Phoenician 1 km (GRIB della corsa normale) ogni 30 minuti in due punti di mare aperto al bordo nord del GRIB
     (38,35 N 13,20 E e 38,35 N 13,45 E). Il dominio a 3 km non è stato salvato: Ustica nel 3 km non c'è.
3. Il mareografo di Palermo (rete ISPRA): cerca il dispositivo sul server TAD del JRC e, se c'è, il vento del 29/11.
"""
import csv
import glob
import io
import json
import math
import re
import sys
import urllib.request

UA = {"User-Agent": "phoenician-meteo-sonda"}
KN = 1.94384
USTICA = (38.7075, 13.1906)


def prendi(url, timeout=90):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
        return r.status, r.read()


def direzione(u, v):
    return (math.degrees(math.atan2(-u, -v)) + 360) % 360


def candidati_ncei(out):
    """Codici USAF-WBAN di Ustica dall'elenco delle stazioni del NCEI."""
    ids = []
    try:
        st, b = prendi("https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv", timeout=180)
        for r in csv.DictReader(io.StringIO(b.decode("utf-8-sig", "replace"))):
            if "USTICA" in (r.get("STATION NAME") or "").upper():
                ids.append(r["USAF"] + r["WBAN"])
                out.append(f"- Elenco NCEI: {r['USAF']}-{r['WBAN']} {r.get('STATION NAME')} ({r.get('LAT')}, {r.get('LON')}), "
                           f"dal {r.get('BEGIN')} al {r.get('END')}")
    except Exception as e:
        out.append(f"- Elenco NCEI: errore {e}")
    return ids or ["16400099999"]


def ustica_meteostat(out):
    """Ripiego: archivio orario di Meteostat (stazione 16400), CC BY-NC 4.0."""
    import gzip
    try:
        st, b = prendi("https://bulk.meteostat.net/v2/hourly/16400.csv.gz", timeout=180)
        righe = gzip.decompress(b).decode("utf-8", "replace").splitlines()
        giorno = [r.split(",") for r in righe if r.startswith("2026-11-29,")]
        out.append(f"- Meteostat 16400: {len(righe)} righe; il 29/11: {len(giorno)} ore.")
        if not giorno:
            return False
        # colonne: data, ora, temp, dwpt, rhum, prcp, snow, wdir, wspd (km/h), wpgt, pres, tsun, coco
        out += ["", "| Ora UTC | Da (°) | Nodi | Raffica (nodi) | Temperatura (°C) |", "|---|---|---|---|---|"]
        for c in giorno:
            h = int(c[1])
            if 3 <= h <= 15:
                kmh = lambda x: f"{float(x) / 1.852:.0f}" if x else "–"
                out.append(f"| {h:02d}:00 | {c[7] or '–'} | {kmh(c[8])} | {kmh(c[9])} | {c[2] or '–'} |")
        out.append("")
        out.append("Dati Meteostat (meteostat.net), licenza CC BY-NC 4.0; derivano dai bollettini SYNOP/METAR.")
        return True
    except Exception as e:
        out.append(f"- Meteostat: errore {e}")
        return False


def ustica_ncei(out):
    out += ["## 1. Ustica osservata", ""]
    for sid in candidati_ncei(out):
        url = (f"https://www.ncei.noaa.gov/access/services/data/v1?dataset=global-hourly&stations={sid}"
               f"&startDate=2026-11-29T00:00:00&endDate=2026-11-29T23:59:59&format=csv")
        try:
            st, b = prendi(url, timeout=180)
        except Exception as e:
            out.append(f"- {url}: errore {e}")
            continue
        testo = b.decode("utf-8-sig", "replace")
        lettore = csv.DictReader(io.StringIO(testo))
        campi = [c.strip().strip('"').upper() for c in (lettore.fieldnames or [])]
        lettore.fieldnames = campi
        righe = list(lettore)
        if not righe or "DATE" not in campi:
            out.append(f"- {url}: {len(righe)} righe, intestazione inattesa; prime righe:")
            out += ["```", *testo.splitlines()[:4], "```"]
            continue
        r0 = righe[0]
        out.append(f"- Stazione {sid}: {r0.get('NAME')} ({r0.get('LATITUDE')} N, {r0.get('LONGITUDE')} E, {r0.get('ELEVATION')} m); "
                   f"{len(righe)} righe nel 2026, ultima {righe[-1].get('DATE')}.")
        giorno = [r for r in righe if r["DATE"].startswith("2026-11-29T") and 3 <= int(r["DATE"][11:13]) <= 15]
        if not giorno:
            out.append(f"- {sid}: il 29/11 non c'è (dalle 03 alle 15 UTC).")
            continue
        out += ["", "| Ora UTC | Tipo | Da (°) | Nodi | Raffica (nodi) | Temperatura (°C) |", "|---|---|---|---|---|---|"]
        for r in giorno:
            w = r.get("WND", "").split(",")
            d = w[0] if w and w[0] != "999" else "–"
            v = f"{int(w[3]) / 10 * KN:.0f}" if len(w) > 3 and w[3] != "9999" else "–"
            raff = "–"
            for k in ("OC1",):
                if r.get(k):
                    g = r[k].split(",")[0]
                    if g != "9999":
                        raff = f"{int(g) / 10 * KN:.0f}"
            t = r.get("TMP", "").split(",")[0]
            t = f"{int(t) / 10:.1f}" if t and t not in ("+9999", "9999") else "–"
            out.append(f"| {r['DATE'][11:16]} | {r.get('REPORT_TYPE', '').strip()} | {d} | {v} | {raff} | {t} |")
        out += ["", "Dati NCEI Global Hourly (ISD), dominio pubblico."]
        return
    out.append("- NCEI: Ustica non trovata il 29/11; provo Meteostat.")
    if not ustica_meteostat(out):
        out.append("- **Ustica non trovata.**")


def campi_grib(percorso, punti, nomi=("10u", "10v")):
    import eccodes as ec
    import numpy as np
    risultati = {}
    with open(percorso, "rb") as f:
        while True:
            h = ec.codes_grib_new_from_file(f)
            if h is None:
                break
            nome = ec.codes_get(h, "shortName")
            if nome in nomi:
                ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj")
                la1, la2 = ec.codes_get(h, "latitudeOfFirstGridPointInDegrees"), ec.codes_get(h, "latitudeOfLastGridPointInDegrees")
                lo1, lo2 = ec.codes_get(h, "longitudeOfFirstGridPointInDegrees"), ec.codes_get(h, "longitudeOfLastGridPointInDegrees")
                if lo1 > 180:
                    lo1 -= 360
                if lo2 > 180:
                    lo2 -= 360
                lats = np.linspace(la1, la2, nj); lons = np.linspace(lo1, lo2, ni)
                val = ec.codes_get_values(h).reshape(nj, ni)
                t = ec.codes_get(h, "forecastTime")
                unita = ec.codes_get(h, "stepUnits") if ec.codes_is_defined(h, "stepUnits") else 1
                for nomep, (la, lo) in punti.items():
                    i = int(np.abs(lats - la).argmin()); j = int(np.abs(lons - lo).argmin())
                    risultati.setdefault((nomep, t, unita), {})[nome] = float(val[i, j])
            ec.codes_release(h)
    return risultati


def modello(out, cartella_ecmwf, grib_1km):
    out += ["", "## 2. Il modello al largo", ""]
    f = sorted(glob.glob(f"{cartella_ecmwf}/*.grib2"))
    if f:
        res = campi_grib(f[0], {"Ustica": USTICA})
        out += [f"ECMWF 0,1°, corsa del 29/11 00 UTC (`{f[0].split('/')[-1]}`), punto più vicino a Ustica:", "",
                "| Ora UTC | Da (°) | Nodi |", "|---|---|---|"]
        for (nomep, t, unita), c in sorted(res.items(), key=lambda x: x[0][1]):
            if "10u" in c and "10v" in c:
                ore = t if unita in (1, 0) and t < 100 else t // 60
                out.append(f"| {ore:02d}:00 | {direzione(c['10u'], c['10v']):.0f} | {math.hypot(c['10u'], c['10v']) * KN:.1f} |")
    else:
        out.append("- ECMWF: file non trovato.")
    punti = {"38,35 N 13,20 E": (38.35, 13.20), "38,35 N 13,45 E": (38.35, 13.45)}
    res = campi_grib(grib_1km, punti)
    out += ["", f"Phoenician 1 km, corsa normale (`{grib_1km.split('/')[-1]}`; minuti dalle 03 UTC):", "",
            "| Ora UTC | 38,35 N 13,20 E | 38,35 N 13,45 E |", "|---|---|---|"]
    tempi = sorted({t for (_, t, _) in res})
    for t in tempi:
        if t % 30:
            continue
        celle = []
        for nomep in punti:
            c = res.get((nomep, t, 0)) or res.get((nomep, t, 1)) or {}
            celle.append(f"{direzione(c['10u'], c['10v']):.0f}° {math.hypot(c['10u'], c['10v']) * KN:.1f}" if "10u" in c else "–")
        h = 3 + t // 60; m = t % 60
        out.append(f"| {h:02d}:{m:02d} | {celle[0]} | {celle[1]} |")


def mareografo(out):
    out += ["", "## 3. Il mareografo di Palermo (ISPRA) sul server TAD del JRC", ""]
    base = "https://webcritech.jrc.ec.europa.eu/TAD_server"
    trovati = []
    for url in (f"{base}/api/Groups/GetGeoJSON?group=&maxLatency=-1", f"{base}/api/Groups/GetGeoJSON"):
        try:
            st, b = prendi(url)
            t = b.decode("utf-8", "replace")
            out.append(f"- {url}: {st}, {len(b)} byte; 'Palermo' {t.count('Palermo') + t.count('PALERMO')} volte")
            try:
                g = json.loads(t)
                for fe in g.get("features", []):
                    p = fe.get("properties", {})
                    testo = json.dumps(p)
                    if "alermo" in testo or "ALERMO" in testo:
                        trovati.append(p)
            except Exception:
                for m in re.findall(r'.{0,120}[Pp][Aa][Ll][Ee][Rr][Mm][Oo].{0,120}', t)[:5]:
                    out.append(f"  - {m}")
            if trovati:
                break
        except Exception as e:
            out.append(f"- {url}: errore {e}")
    for p in trovati[:5]:
        out.append(f"  - dispositivo: {json.dumps(p)[:300]}")
    for p in trovati[:3]:
        ident = p.get("Id") or p.get("id") or p.get("DeviceId")
        if ident is None:
            continue
        for url in (f"{base}/api/Data/Get/{ident}?tMin=2026-11-29%2005:00:00&tMax=2026-11-29%2013:00:00&nRec=2000&mode=CSV",
                    f"{base}/api/Data/Get/{ident}?tMin=2026-11-29T05:00:00&tMax=2026-11-29T13:00:00&mode=json"):
            try:
                st, b = prendi(url)
                t = b.decode("utf-8", "replace")
                out.append(f"- dati {ident}: {st}, {len(b)} byte; prime righe:")
                out += ["```", *t.splitlines()[:12], "```"]
                break
            except Exception as e:
                out.append(f"- dati {ident}: errore {e}")
    if not trovati:
        out.append("- Nessun dispositivo di Palermo trovato.")


def main():
    out = ["# Il nord-est al largo il 29/11 (Ustica) e il mareografo di Palermo", ""]
    for passo, fn in (("Ustica", lambda: ustica_ncei(out)), ("modello", lambda: modello(out, sys.argv[1], sys.argv[2])),
                      ("mareografo", lambda: mareografo(out))):
        try:
            fn()
        except Exception as e:
            out.append(f"- {passo}: errore {e}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
