"""Il caso di un giorno: che cosa dicono i modelli sul mare delle Eolie, ora per ora (F53.1, 7/12/2026).

Uso:  python strumenti/caso_modelli.py GIORNO ORE CARTELLA_GRIB_PHOENICIAN USCITA
      GIORNO = 2026-12-08; ORE = "2,3,4,5,6,15,16,17,18" (UTC)

Legge:
- dalla API di Open-Meteo (gratis, senza chiave) le previsioni correnti di ECMWF IFS 0,25, ECMWF IFS (HRES, se c'è),
  GFS, ICON-EU (il padre di youmeteo), ICON globale, ICON-2I, alla cella più vicina (cell_selection=nearest);
- i GRIB a 3 km di Phoenician nella cartella data (i pezzi della previsione quotidiana).

Punti: griglia di 0,1° da 37,9 a 39,7 N e da 13,5 a 16,3 E, solo mare (più di 3 km da terra, con global-land-mask).
Due zone:
- "largo": più di 30 km da qualunque terra (dove la regola del caso dà il verdetto con ASCAT);
- "Eolie": entro 40 km dal centro di un'isola, più di 3 km da terra.

Per ogni modello, ora e zona: direzione del vento medio (vettoriale, da dove viene), forza media (nodi, media delle
forze), quota dei punti con vento da nord-est (0-90°) e da nord-ovest (270-360°), quota sotto 5 nodi.
Attenzione: Open-Meteo dà l'ultima corsa disponibile di ogni modello e la porta all'ora (ECMWF è ogni 3 ore: le ore di
mezzo sono interpolate). L'ora della corsa usata si scrive accanto, quando la API la dà.
"""
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

ISOLE = {"Stromboli": (38.79, 15.21), "Panarea": (38.64, 15.07), "Lipari": (38.48, 14.95), "Vulcano": (38.40, 14.97),
         "Salina": (38.56, 14.85), "Filicudi": (38.57, 14.56), "Alicudi": (38.54, 14.35)}
MODELLI = ["ecmwf_ifs025", "ecmwf_ifs", "gfs_global", "icon_eu", "icon_global", "italia_meteo_arpae_icon_2i"]
NOMI = {"ecmwf_ifs025": "ECMWF 0,25", "ecmwf_ifs": "ECMWF HRES", "gfs_global": "GFS", "icon_eu": "ICON-EU",
        "icon_global": "ICON globale", "italia_meteo_arpae_icon_2i": "ICON-2I", "phoenician": "Phoenician 3 km"}


def km(lat1, lon1, lat2, lon2):
    x = (lon2 - lon1) * 111.32 * math.cos(math.radians(38.5))
    y = (lat2 - lat1) * 110.57
    return math.hypot(x, y)


def punti():
    from global_land_mask import globe
    la = np.arange(36.8, 40.81, 0.01)
    lo = np.arange(12.3, 17.51, 0.01)
    LO, LA = np.meshgrid(lo, la)
    terra = globe.is_land(LA, LO)
    c = math.cos(math.radians(38.5))
    albero = cKDTree(np.c_[LA[terra] * 110.57, LO[terra] * 111.32 * c])
    out = []
    for lat in np.round(np.arange(37.9, 39.701, 0.1), 2):
        for lon in np.round(np.arange(13.5, 16.301, 0.1), 2):
            d, _ = albero.query([lat * 110.57, lon * 111.32 * c])
            if d <= 3:
                continue
            eolie = min(km(lat, lon, a, b) for a, b in ISOLE.values()) <= 40
            out.append({"lat": float(lat), "lon": float(lon), "terra_km": float(d), "largo": bool(d > 30),
                        "eolie": bool(eolie)})
    return out


def open_meteo(modello, pts, giorno):
    righe = []
    for i in range(0, len(pts), 100):
        b = pts[i:i + 100]
        url = ("https://api.open-meteo.com/v1/forecast?latitude=" + ",".join(f"{p['lat']:.2f}" for p in b)
               + "&longitude=" + ",".join(f"{p['lon']:.2f}" for p in b)
               + f"&hourly=wind_speed_10m,wind_direction_10m&models={modello}&start_date={giorno}&end_date={giorno}"
               + "&wind_speed_unit=kn&timezone=GMT&cell_selection=nearest")
        # Open-Meteo gratis: 600 richieste al minuto, e ogni punto conta come una. Lotti da 100 ogni 12 secondi;
        # con "troppe richieste" (429) si aspetta il minuto dopo.
        for prova in range(5):
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    dati = json.load(r)
                break
            except Exception as e:  # noqa: BLE001
                err = e
                time.sleep(65 if "429" in str(e) else 5)
        else:
            raise RuntimeError(f"{modello}: {err}")
        if isinstance(dati, dict):
            dati = [dati]
        righe.extend(dati)
        time.sleep(12)
    # campi [ora][punto]
    ore = [int(t[11:13]) for t in righe[0]["hourly"]["time"]]
    ff = np.array([d["hourly"]["wind_speed_10m"] for d in righe], dtype=float).T
    dd = np.array([d["hourly"]["wind_direction_10m"] for d in righe], dtype=float).T
    return dict(zip(ore, zip(ff, dd)))


def phoenician(cartella, pts, giorno):
    import eccodes
    from datetime import datetime, timezone
    G = datetime.strptime(giorno, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    campi = {}
    fonti = {}
    for f in sorted(Path(cartella).glob("*_3km.grb2")):
        with open(f, "rb") as fh:
            while True:
                h = eccodes.codes_grib_new_from_file(fh)
                if h is None:
                    break
                try:
                    nome = eccodes.codes_get(h, "shortName")
                    if nome not in ("10u", "10v"):
                        continue
                    vd = str(eccodes.codes_get(h, "validityDate"))
                    vt = int(eccodes.codes_get(h, "validityTime"))
                    t = datetime.strptime(vd, "%Y%m%d").replace(tzinfo=timezone.utc)
                    if t.date() != G.date() or vt % 100:
                        continue
                    ora = vt // 100
                    chiave = (ora, nome)
                    if chiave in campi:      # ora di cucitura in due pezzi: tiene il pezzo dopo (più fresco)
                        if f.name < fonti[chiave]:
                            continue
                    lat = eccodes.codes_get_array(h, "latitudes")
                    lon = eccodes.codes_get_array(h, "longitudes")
                    val = eccodes.codes_get_values(h)
                    campi[chiave] = (lat, lon, val)
                    fonti[chiave] = f.name
                finally:
                    eccodes.codes_release(h)
    out = {}
    for (ora, nome) in list(campi):
        if nome != "10u" or (ora, "10v") not in campi:
            continue
        lat, lon, u = campi[(ora, "10u")]
        v = campi[(ora, "10v")][2]
        albero = cKDTree(np.c_[lat, lon])
        _, j = albero.query([[p["lat"], p["lon"]] for p in pts])
        uu, vv = u[j], v[j]
        ff = np.hypot(uu, vv) * 1.94384
        dd = (np.degrees(np.arctan2(-uu, -vv)) + 360) % 360
        out[ora] = (ff, dd)
    return out, sorted(set(fonti.values()))


def riassunto(ff, dd, m):
    ff, dd = ff[m], dd[m]
    ok = np.isfinite(ff) & np.isfinite(dd)
    ff, dd = ff[ok], dd[ok]
    if not len(ff):
        return None
    u = -np.mean(ff * np.sin(np.radians(dd)))
    v = -np.mean(ff * np.cos(np.radians(dd)))
    return {"da_gradi": round(float((math.degrees(math.atan2(-u, -v)) + 360) % 360)),
            "nodi": round(float(np.mean(ff)), 1),
            "nordest_pc": round(float(np.mean((dd >= 0) & (dd <= 90)) * 100)),
            "nordovest_pc": round(float(np.mean(dd >= 270) * 100)),
            "sotto5_pc": round(float(np.mean(ff < 5) * 100)), "punti": int(len(ff))}


def disaccordi(campi, ore, maschera):
    """F53.2: per ogni ora e coppia di modelli, la quota del mare delle Eolie dove la direzione differisce più di 45°
    (solo dove tutti e due hanno almeno 3 nodi: sotto, la direzione non conta) o la forza più di 5 nodi.
    Si segnala la coppia se la quota supera un quarto."""
    out = []
    nomi = list(campi)
    for ora in ore:
        for i, a in enumerate(nomi):
            for b in nomi[i + 1:]:
                if ora not in campi[a] or ora not in campi[b]:
                    continue
                fa, da = campi[a][ora]
                fb, db = campi[b][ora]
                ok = maschera & np.isfinite(fa) & np.isfinite(fb) & np.isfinite(da) & np.isfinite(db)
                if ok.sum() == 0:
                    continue
                ang = np.abs((da - db + 180) % 360 - 180)
                diverso = ((ang > 45) & (fa >= 3) & (fb >= 3)) | (np.abs(fa - fb) > 5)
                q = float(diverso[ok].mean())
                if q > 0.25:
                    out.append({"ora": ora, "a": NOMI[a], "b": NOMI[b], "quota_pc": round(q * 100)})
    return out


def bussola(g):
    return ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSO", "SO", "OSO", "O", "ONO", "NO", "NNO"][
        int((g + 11.25) % 360 // 22.5)]


def main():
    giorno, ore, cartella, uscita = sys.argv[1], [int(x) for x in sys.argv[2].split(",")], sys.argv[3], Path(sys.argv[4])
    uscita.mkdir(parents=True, exist_ok=True)
    pts = punti()
    zone = {"largo (oltre 30 km da terra)": np.array([p["largo"] for p in pts]),
            "Eolie (entro 40 km dalle isole)": np.array([p["eolie"] for p in pts])}
    campi, note = {}, []
    try:
        campi["phoenician"], file_ph = phoenician(cartella, pts, giorno)
        note.append("Phoenician: " + ", ".join(file_ph))
    except Exception as e:  # noqa: BLE001
        note.append(f"Phoenician: non letto ({e})")
    for m in MODELLI:
        try:
            campi[m] = open_meteo(m, pts, giorno)
        except Exception as e:  # noqa: BLE001
            note.append(f"{NOMI[m]}: non disponibile ({e})")
    risultati = {}
    for z, maschera in zone.items():
        for ora in ore:
            for m, c in campi.items():
                if ora in c:
                    r = riassunto(c[ora][0], c[ora][1], maschera)
                    if r:
                        risultati.setdefault(z, {}).setdefault(str(ora), {})[NOMI[m]] = r
    dis = disaccordi(campi, ore, zone["Eolie (entro 40 km dalle isole)"])
    json.dump({"giorno": giorno, "disaccordi_eolie": dis, "letto_alle_utc": time.strftime("%Y-%m-%d %H:%M", time.gmtime()),
               "punti": {z: int(m.sum()) for z, m in zone.items()}, "note": note, "risultati": risultati},
              open(uscita / "caso.json", "w"), indent=1, ensure_ascii=False)
    md = [f"# I modelli sul mare delle Eolie, {giorno} (letto il {time.strftime('%d/%m alle %H:%M UTC', time.gmtime())})",
          "", "Ogni casella: direzione media (da dove viene) · forza media in nodi · punti da NE / da NO / sotto 5 nodi.",
          "Le ore sono UTC. Ora italiana = UTC + 1.", ""]
    for z in zone:
        md += [f"## {z}, {int(zone[z].sum())} punti", ""]
        nomi = [NOMI[m] for m in ["phoenician"] + MODELLI if m in campi]
        md += ["| ora UTC (italiana) | " + " | ".join(nomi) + " |", "|---" * (len(nomi) + 1) + "|"]
        for ora in ore:
            riga = risultati.get(z, {}).get(str(ora), {})
            celle = []
            for n in nomi:
                r = riga.get(n)
                celle.append("—" if not r else f"{bussola(r['da_gradi'])} {r['da_gradi']}° · {r['nodi']} kn · "
                             f"{r['nordest_pc']}/{r['nordovest_pc']}/{r['sotto5_pc']}%")
            md.append(f"| {ora:02d} ({(ora + 1) % 24:02d}) | " + " | ".join(celle) + " |")
        md.append("")
    md += ["## Dove i modelli non sono d'accordo (mare delle Eolie)", "",
           "Coppie con direzione oltre 45° (dove tutti e due hanno almeno 3 nodi) o forza oltre 5 nodi su più di un "
           "quarto del mare delle Eolie.", ""]
    if dis:
        per_ora = {}
        for d in dis:
            per_ora.setdefault(d["ora"], []).append(f"{d['a']} / {d['b']} {d['quota_pc']}%")
        md += [f"- {o:02d} UTC ({(o + 1) % 24:02d} italiane): " + "; ".join(v) for o, v in sorted(per_ora.items())]
    else:
        md.append("- nessuna, alle ore guardate.")
    md += ["", "## Note", ""] + [f"- {n}" for n in note]
    (uscita / "caso.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
