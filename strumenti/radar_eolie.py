"""Copia del vento dal radar dei Sentinel-1 sulle Eolie, per la verifica della previsione quotidiana (F25, 7/12/2026).

Scarica dal Copernicus Marine Service il prodotto WIND_MED_PHY_HR_L3_NRT_012_104 (vento a 10 m su maglia di 0,012°,
con il vento ECMWF del prodotto alla stessa ora) sul riquadro del dominio a 3 km dell'area Eolie, per tutti i dataset
SAR che il catalogo elenca (oggi Sentinel-1A e 1C; 1D se entra), e salva un file per dataset e per mese:

    radar_eolie_<AAAA-MM>_<dataset corto>.npz
        lat, lon                 assi (gradi)
        giorno                   inizio del giorno di ogni passaggio (secondi dal 1970)
        ora                      ora mediana dei pixel del passaggio (secondi dal 1970, al secondo)
        ora_pixel                ora di ogni pixel, in secondi dal 1970 (float64), NaN dove non c'è
        wind_speed, eastward_wind, northward_wind, model_wind_speed, eastward_model_wind, northward_model_wind,
        quality_level, rejection_flag (float32, NaN dove non c'è)
        meta                     json: dataset, riquadro, variabili

più un elenco dei passaggi (passaggi_eolie.json): giorno, dataset, ora, celle valide, vento medio del radar.

    python radar_eolie.py --da AAAA-MM-GG [--a AAAA-MM-GG] --out CARTELLA

Credenziali: CMEMS_USER e CMEMS_PASS (segreti del deposito). Dati: E.U. Copernicus Marine Service Information.
Lo scaricamento viene da tools/costa.py di shift-grib (24/11/2026); qui si tiene l'ora al secondo.
"""
import argparse
import datetime as dt
import json
import os
import sys

import numpy as np

PRODOTTO = "WIND_MED_PHY_HR_L3_NRT_012_104"
NOTI = [f"cmems_obs-wind_med_phy_nrt_l3-{s}-sar-{v}-0.01deg_P1D-i" for s in ("s1a", "s1c") for v in ("asc", "desc")]
# Riquadro del dominio a 3 km di aree/eolie (strumenti/aree_json.py), con un decimo di grado in più per lato.
RIQUADRO = (37.10, 39.98, 12.87, 16.83)  # sud, nord, ovest, est
VARIABILI = ["wind_speed", "eastward_wind", "northward_wind", "model_wind_speed", "eastward_model_wind",
             "northward_model_wind", "quality_level", "rejection_flag"]


def log(*a):
    print(" ".join(str(x) for x in a), flush=True)


def credenziali():
    return dict(username=os.environ.get("CMEMS_USER"), password=os.environ.get("CMEMS_PASS"))


def cerca(obj, chiave, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == chiave and isinstance(v, str):
                out.append(v)
            cerca(v, chiave, out)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            cerca(v, chiave, out)
    return out


def dataset_sar():
    import copernicusmarine as cm
    for kw in (dict(product_id=PRODOTTO, disable_progress_bar=True), dict(product_id=PRODOTTO)):
        try:
            cat = cm.describe(**kw)
            d = cat.model_dump() if hasattr(cat, "model_dump") else cat
            ids = sorted({i for i in cerca(d, "dataset_id", []) if "sar" in i.lower() and "nrt" in i.lower()})
            if ids:
                log("dataset SAR nel catalogo:", ", ".join(ids))
                return ids
        except Exception as e:
            log(f"describe {list(kw)}: {str(e)[:300]}")
    log("catalogo non leggibile: uso i dataset noti")
    return NOTI


def scarica(did, da, a, out):
    import copernicusmarine as cm
    s, n, w, e = RIQUADRO
    fn = f"grezzo_{did}_{da}.nc"
    base = dict(dataset_id=did, minimum_longitude=w, maximum_longitude=e, minimum_latitude=s, maximum_latitude=n,
                start_datetime=f"{da}T00:00:00", end_datetime=f"{a}T23:59:59", output_directory=out,
                output_filename=fn, **credenziali())
    for extra in (dict(disable_progress_bar=True), dict(disable_progress_bar=True, coordinates_selection_method="inside"), {}):
        try:
            cm.subset(**base, **extra)
            p = os.path.join(out, fn)
            if os.path.exists(p):
                return p
        except Exception as ex:
            msg = str(ex)
            log(f"{did}: {msg[:300]}")
            if "no data" in msg.lower() or "out of" in msg.lower() or "exceed" in msg.lower():
                return None
    return None


def secondi(x):
    """datetime64 o float (ore) in secondi dal 1970, float64; NaN dove manca."""
    if np.issubdtype(x.dtype, np.datetime64):
        nat = np.isnat(x)
        y = x.astype("datetime64[ms]").astype("int64").astype("float64") / 1000.0
        y[nat] = np.nan
        return y
    return x.astype("float64")


def compatta(path, did):
    import xarray as xr
    ds = xr.open_dataset(path)
    lat = ds["latitude"].values.astype("float32")
    lon = ds["longitude"].values.astype("float32")
    giorni = ds["time"].values.astype("datetime64[s]").astype("int64")
    arr = {}
    for nome in VARIABILI + ["measurement_time"]:
        if nome not in ds:
            continue
        v = ds[nome].transpose("time", "latitude", "longitude", ...).values
        while v.ndim > 3:
            v = v[..., 0]
        arr[nome] = secondi(v) if nome == "measurement_time" else v.astype("float32")
    ws = arr["wind_speed"]
    celle = np.isfinite(ws).sum(axis=(1, 2))
    ok = celle >= 20
    passaggi = []
    ore = []
    for i in np.where(ok)[0]:
        mt = arr.get("measurement_time", np.full_like(ws, np.nan, dtype="float64"))[i]
        mt = mt[np.isfinite(mt) & np.isfinite(ws[i])]
        ora = float(np.median(mt)) if mt.size else float("nan")
        ore.append(ora)
        passaggi.append({"giorno": str(dt.datetime.utcfromtimestamp(int(giorni[i])).date()), "dataset": did,
                         "ora": dt.datetime.utcfromtimestamp(ora).strftime("%Y-%m-%d %H:%M:%S") if mt.size else None,
                         "minuti_tra_primo_e_ultimo_pixel": round(float(mt.max() - mt.min()) / 60, 1) if mt.size else None,
                         "celle": int(celle[i]), "vento_medio": round(float(np.nanmean(ws[i])), 2)})
    dati = {k: v[ok] for k, v in arr.items() if k != "measurement_time"}
    if "measurement_time" in arr:
        dati["ora_pixel"] = arr["measurement_time"][ok]
    meta = {"dataset": did, "riquadro": RIQUADRO, "prodotto": PRODOTTO,
            "variabili": {k: {a: str(ds[k].attrs.get(a, "")) for a in ("long_name", "units")} for k in VARIABILI if k in ds}}
    return lat, lon, giorni[ok], np.array(ore, dtype="float64"), dati, meta, passaggi


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--da", required=True)
    ap.add_argument("--a", default=str(dt.date.today()))
    ap.add_argument("--out", required=True)
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    da, a = dt.date.fromisoformat(o.da), dt.date.fromisoformat(o.a)
    mesi = []
    m = da.replace(day=1)
    while m <= a:
        fine = (m.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1)
        mesi.append((m, min(fine, a)))
        m = fine + dt.timedelta(days=1)
    tutti = []
    for did in dataset_sar():
        corto = did.replace("cmems_obs-wind_med_phy_nrt_l3-", "").replace("-0.01deg_P1D-i", "")
        for inizio, fine in mesi:
            p = scarica(did, str(inizio), str(fine), o.out)
            if not p:
                log(f"{did} {inizio:%Y-%m}: niente")
                continue
            lat, lon, giorni, ore, dati, meta, passaggi = compatta(p, did)
            os.remove(p)
            if not len(giorni):
                log(f"{did} {inizio:%Y-%m}: nessun passaggio sul riquadro")
                continue
            dst = os.path.join(o.out, f"radar_eolie_{inizio:%Y-%m}_{corto}.npz")
            np.savez_compressed(dst, lat=lat, lon=lon, giorno=giorni, ora=ore, meta=np.array(json.dumps(meta)), **dati)
            log(f"{did} {inizio:%Y-%m}: {len(giorni)} passaggi, {os.path.getsize(dst) / 1e6:.1f} MB")
            tutti += passaggi
    tutti.sort(key=lambda r: (r["ora"] or r["giorno"]))
    with open(os.path.join(o.out, "passaggi_nuovi.json"), "w") as f:
        json.dump(tutti, f, indent=1)
    log(f"passaggi in tutto: {len(tutti)}")
    if not tutti:
        sys.exit(0)


if __name__ == "__main__":
    main()
