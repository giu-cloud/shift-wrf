"""Phoenician: dalle uscite di WRF (wrfout) a GRIB2 su griglia regolare lat/lon, leggibile da Shift.

    python wrf_grib.py CARTELLA_WRFOUT CARTELLA_USCITA NOME [DOMINI] [ORE_DI_AVVIO]

- Cerca i file wrfout_d0N_* in CARTELLA_WRFOUT (anche nelle sottocartelle). DOMINI, per esempio "2,3" (predefinito).
- ORE_DI_AVVIO (predefinito 0): le prime ore dalla partenza di WRF non si scrivono, così nessun file pubblicato
  contiene ore di avvio (F40, 7/12/2026: "tutte le ore buone"). La previsione quotidiana usa 3.
- Per ogni dominio scrive CARTELLA_USCITA/phoenician_NOME_<maglia>.grb2 (maglia dal DX del file: 9km, 3km,
  1km, 333m; passo lat/lon 0,09°, 0,03°, 0,01°, 0,003°), con tutti gli istanti del dominio.
- Campi (come li legge Shift, app/regata/core/Grib.kt):
    vento a 10 m: 0/2/2 e 0/2/3, superficie 103, livello 10 (verso est e verso nord);
    pressione al livello del mare: 0/3/1, superficie 101;
    temperatura a 2 m: 0/0/0, superficie 103, livello 2.
- Compressione GRIB2 5.3 (differenze spaziali), un decimo di m/s per il vento, 1 Pa, 0,1 K.
  Ordine di eccodes provato dalla chat di Shift: prima la precisione, poi la compressione.
- Tempo: riferimento = partenza di WRF; passo in minuti (Shift legge l'unità 0, minuti).
- Griglia: WRF è in Mercatore, quindi le colonne seguono i meridiani e le righe i paralleli. L'interpolazione
  è bilineare: la longitudine è lineare negli indici, la latitudine si legge dalla prima colonna del modello.
  Si scartano 5 celle per lato (la cornice dove il dominio si raccorda a quello esterno).
- Il vento si ruota con SINALPHA/COSALPHA (in Mercatore valgono 0 e 1: nessuna rotazione).
- Controllo finale: ogni file si rilegge con eccodes e si confronta con i valori interpolati.
"""
import glob
import json
import os
import sys
from datetime import datetime, timezone

import numpy as np
import eccodes as ec

CORNICE = 5
# maglia di WRF (m) → nome e passo della griglia lat/lon in milionesimi di grado
MAGLIE = {9000: ("9km", 90000), 3000: ("3km", 30000), 1000: ("1km", 10000), 333: ("333m", 3000)}


def maglia(dx):
    m = min(MAGLIE, key=lambda k: abs(k - dx))
    return MAGLIE[m]
G, RD = 9.80665, 287.05

# nome, disciplina, categoria, numero, superficie, livello, cifre decimali
CAMPI = [
    ("u10", 0, 2, 2, 103, 10, 1),
    ("v10", 0, 2, 3, 103, 10, 1),
    ("prmsl", 0, 3, 1, 101, 0, 0),
    ("t2m", 0, 0, 0, 103, 2, 1),
    # raffica a 10 m (Giano 11/12: "un valore di raffica come quando lo leggo su ECMWF"): la formula di ECMWF,
    # U10 + 7,71 u* f(z/L) + 0,6 max(0, U850 - U925), massima nell'ora prima dell'istante (come la 10fg di ECMWF)
    ("gust", 0, 2, 22, 103, 10, 1),
]
K_RAFFICA, CP, KARMAN = 7.71, 1004.0, 0.4


def griglia_latlon(xlat, xlon, passo):
    """Griglia regolare dentro il dominio, cornice esclusa. Restituisce latitudini (da nord) e longitudini, in micro."""
    lat_col = xlat[CORNICE:-CORNICE, 0]
    lon_row = xlon[0, CORNICE:-CORNICE]
    la_s = int(np.ceil(lat_col.min() * 1e6 / passo)) * passo
    la_n = int(np.floor(lat_col.max() * 1e6 / passo)) * passo
    lo_w = int(np.ceil(lon_row.min() * 1e6 / passo)) * passo
    lo_e = int(np.floor(lon_row.max() * 1e6 / passo)) * passo
    lats = np.arange(la_n, la_s - 1, -passo)
    lons = np.arange(lo_w, lo_e + 1, passo)
    return lats, lons


def pesi(xlat, xlon, lats_u, lons_u):
    """Indici e pesi bilineari dalla griglia di Mercatore alla griglia lat/lon."""
    ny, nx = xlat.shape
    fj = np.interp(lats_u / 1e6, xlat[:, 0], np.arange(ny))
    fi = np.interp(lons_u / 1e6, xlon[0, :], np.arange(nx))
    j0 = np.clip(np.floor(fj).astype(int), 0, ny - 2)
    i0 = np.clip(np.floor(fi).astype(int), 0, nx - 2)
    return j0[:, None], (fj - j0)[:, None], i0[None, :], (fi - i0)[None, :]


def interpola(f, w):
    j0, wy, i0, wx = w
    return ((1 - wy) * ((1 - wx) * f[j0, i0] + wx * f[j0, i0 + 1])
            + wy * ((1 - wx) * f[j0 + 1, i0] + wx * f[j0 + 1, i0 + 1]))


def messaggio(valori, lats_u, lons_u, rif, minuti, campo):
    nome, disc, cat, num, sup, liv, cifre = campo
    h = ec.codes_grib_new_from_samples("GRIB2")
    chiavi = [
        ("centre", 255),
        ("significanceOfReferenceTime", 1),
        ("dataDate", int(rif.strftime("%Y%m%d"))),
        ("dataTime", int(rif.strftime("%H%M"))),
        ("typeOfProcessedData", 1),
        ("gridType", "regular_ll"),
        ("Ni", len(lons_u)),
        ("Nj", len(lats_u)),
        ("iScansNegatively", 0),
        ("jScansPositively", 0),
        ("latitudeOfFirstGridPoint", int(lats_u[0])),
        ("longitudeOfFirstGridPoint", int(lons_u[0])),
        ("latitudeOfLastGridPoint", int(lats_u[-1])),
        ("longitudeOfLastGridPoint", int(lons_u[-1])),
        ("iDirectionIncrement", int(lons_u[1] - lons_u[0])),
        ("jDirectionIncrement", int(lats_u[0] - lats_u[1])),
        ("productDefinitionTemplateNumber", 0),
        ("discipline", disc),
        ("parameterCategory", cat),
        ("parameterNumber", num),
        ("typeOfGeneratingProcess", 2),
        ("indicatorOfUnitOfTimeRange", 0),
        ("forecastTime", int(minuti)),
        ("typeOfFirstFixedSurface", sup),
        ("scaleFactorOfFirstFixedSurface", 0),
        ("scaledValueOfFirstFixedSurface", liv),
        ("bitsPerValue", 24),
    ]
    for k, v in chiavi:
        ec.codes_set(h, k, v)
    ec.codes_set_values(h, np.ascontiguousarray(valori, dtype=float).ravel())
    ec.codes_set(h, "changeDecimalPrecision", cifre)
    ec.codes_set(h, "packingType", "grid_complex_spatial_differencing")
    return h


def leggi_wrfout(percorso):
    """Tutti gli istanti di un file wrfout (WRF ne mette più d'uno con frames_per_outfile > 1)."""
    import netCDF4
    uscita = []
    with netCDF4.Dataset(percorso) as nc:
        rif = datetime.strptime(nc.getncattr("SIMULATION_START_DATE"), "%Y-%m-%d_%H:%M:%S").replace(tzinfo=timezone.utc)
        dx = float(nc.getncattr("DX"))
        for k in range(nc.variables["Times"].shape[0]):
            t = "".join(c.decode() for c in nc.variables["Times"][k])
            d = {n: np.array(nc.variables[n][k], dtype=float) for n in ("U10", "V10", "T2", "PSFC", "HGT", "XLAT", "XLONG")}
            for n in ("SINALPHA", "COSALPHA", "UST", "PBLH", "HFX"):
                d[n] = np.array(nc.variables[n][k], dtype=float) if n in nc.variables else None
            d["U850"] = d["U925"] = None
            if all(n in nc.variables for n in ("U", "V", "P", "PB")):
                d["U850"], d["U925"] = vento_pressione(nc, k, (85000.0, 92500.0))
            quando = datetime.strptime(t, "%Y-%m-%d_%H:%M:%S").replace(tzinfo=timezone.utc)
            d["DX"] = dx
            uscita.append((quando, rif, d))
    return uscita


def vento_pressione(nc, k, livelli):
    """Forza del vento sui livelli di pressione chiesti (Pa), interpolata in log p; NaN dove il livello è sotto terra."""
    u = np.array(nc.variables["U"][k], dtype=np.float32)
    v = np.array(nc.variables["V"][k], dtype=np.float32)
    u = 0.5 * (u[:, :, :-1] + u[:, :, 1:])
    v = 0.5 * (v[:, :-1, :] + v[:, 1:, :])
    f = np.hypot(u, v)
    lp = np.log(np.array(nc.variables["P"][k], dtype=np.float32) + np.array(nc.variables["PB"][k], dtype=np.float32))
    out = []
    for pl in livelli:
        x = np.log(pl)
        sotto = lp >= x                       # livelli con pressione maggiore (più in basso)
        kk = sotto.sum(axis=0) - 1            # ultimo livello sotto il piano di pressione
        ok = (kk >= 0) & (kk < lp.shape[0] - 1)
        kk = np.clip(kk, 0, lp.shape[0] - 2)
        j, i = np.indices(kk.shape)
        a, b = lp[kk, j, i], lp[kk + 1, j, i]
        w = np.clip((a - x) / np.where(a - b == 0, 1, a - b), 0, 1)
        val = f[kk, j, i] * (1 - w) + f[kk + 1, j, i] * w
        out.append(np.where(ok, val, np.nan).astype(float))
    return out


def raffica_ecmwf(d, u, v):
    """Raffica a 10 m istantanea con la formula di ECMWF: turbolenza (Panofsky, con la stabilità) più parte convettiva."""
    u10 = np.hypot(u, v)
    ust = d["UST"]
    f = np.ones_like(u10)
    if d.get("HFX") is not None and d.get("PBLH") is not None:
        rho = d["PSFC"] / (RD * d["T2"])
        h = d["HFX"]
        with np.errstate(all="ignore"):
            L = -rho * CP * d["T2"] * np.maximum(ust, 0.01) ** 3 / (KARMAN * G * h)
            inst = (h > 0) & (L < 0)
            f = np.where(inst, np.cbrt(1 - 0.5 * d["PBLH"] / (12.0 * L)), 1.0)
    conv = 0.0
    if d.get("U850") is not None:
        conv = 0.6 * np.nan_to_num(np.maximum(0.0, d["U850"] - d["U925"]), nan=0.0)
    return u10 + K_RAFFICA * ust * f + conv


def campi_terra(d):
    u, v = d["U10"], d["V10"]
    if d["SINALPHA"] is not None:
        s, c = d["SINALPHA"], d["COSALPHA"]
        u, v = u * c - v * s, v * c + u * s
    z = d["HGT"]
    tm = d["T2"] + 0.0065 * z / 2.0
    prmsl = d["PSFC"] * np.exp(G * z / (RD * tm))
    out = {"u10": u, "v10": v, "prmsl": prmsl, "t2m": d["T2"]}
    if d.get("UST") is not None:
        out["gust"] = raffica_ecmwf(d, u, v)
    return out


def scrivi_dominio(files, uscita, nome, dom, avvio=0.0):
    istanti = sorted((x for f in files for x in leggi_wrfout(f)), key=lambda x: x[0])
    istanti = [x for x in istanti if (x[0] - x[1]).total_seconds() >= avvio * 3600 - 1]
    if not istanti:
        raise SystemExit(f"d0{dom}: nessun istante dopo {avvio} ore di avvio")
    nome_maglia, passo = maglia(istanti[0][2]["DX"])
    percorso = os.path.join(uscita, f"phoenician_{nome}_{nome_maglia}.grb2")
    attesi, w, lats_u, lons_u, rif0 = [], None, None, None, None
    vento, passate = [], []
    with open(percorso, "wb") as fo:
        visti = set()
        for quando, rif, d in istanti:
            if quando in visti:
                continue
            visti.add(quando)
            if w is None:
                lats_u, lons_u = griglia_latlon(d["XLAT"], d["XLONG"], passo)
                w = pesi(d["XLAT"], d["XLONG"], lats_u, lons_u)
                rif0 = rif
            minuti = round((quando - rif0).total_seconds() / 60)
            fisici = campi_terra(d)
            if "gust" in fisici:
                # come la 10fg di ECMWF: la massima dell'ora che finisce in questo istante (con le uscite che ci sono)
                passate.append((minuti, fisici["gust"]))
                passate[:] = [(m, g) for m, g in passate if minuti - m < 60]
                fisici["gust"] = np.nanmax(np.stack([g for _, g in passate]), axis=0)
            for campo in CAMPI:
                if campo[0] not in fisici:
                    continue
                val = interpola(fisici[campo[0]], w)
                h = messaggio(val, lats_u, lons_u, rif0, minuti, campo)
                ec.codes_write(h, fo)
                ec.codes_release(h)
                attesi.append((campo[0], minuti, val))
            vel = np.hypot(interpola(fisici["u10"], w), interpola(fisici["v10"], w))
            vento.append({"minuti": minuti, "media": round(float(vel.mean()), 2),
                          "min": round(float(vel.min()), 2), "max": round(float(vel.max()), 2)})
    return percorso, attesi, lats_u, lons_u, rif0, vento


def controlla(percorso, attesi):
    """Rilegge il file e confronta campo per campo; verifica le chiavi che Shift usa."""
    scarti, n = {}, 0
    with open(percorso, "rb") as fi:
        while True:
            h = ec.codes_grib_new_from_file(fi)
            if h is None:
                break
            nome, minuti, val = attesi[n]
            assert ec.codes_get(h, "packingType") == "grid_complex_spatial_differencing"
            assert ec.codes_get(h, "indicatorOfUnitOfTimeRange") == 0
            assert ec.codes_get(h, "forecastTime") == minuti
            letti = ec.codes_get_values(h).reshape(val.shape)
            scarti[nome] = max(scarti.get(nome, 0.0), float(np.abs(letti - val).max()))
            ec.codes_release(h)
            n += 1
    assert n == len(attesi), f"messaggi {n} invece di {len(attesi)}"
    return n, scarti


def main():
    cartella, uscita, nome = sys.argv[1], sys.argv[2], sys.argv[3]
    domini = [int(x) for x in (sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] else "2,3").split(",")]
    avvio = float(sys.argv[5]) if len(sys.argv) > 5 and sys.argv[5] else 0.0
    os.makedirs(uscita, exist_ok=True)
    resoconto = []
    for dom in domini:
        files = sorted(glob.glob(os.path.join(cartella, "**", f"wrfout_d0{dom}_*"), recursive=True))
        if not files:
            print(f"d0{dom}: nessun wrfout, salto")
            continue
        percorso, attesi, lats_u, lons_u, rif, vento = scrivi_dominio(files, uscita, nome, dom, avvio)
        n, scarti = controlla(percorso, attesi)
        resoconto.append({
            "file": os.path.basename(percorso), "dominio": dom, "byte": os.path.getsize(percorso),
            "messaggi": n, "ore": sorted({m for _, m, _ in attesi}), "partenza": rif.strftime("%Y-%m-%d %H UTC"), "ore_di_avvio_tolte": avvio,
            "nord": lats_u[0] / 1e6, "sud": lats_u[-1] / 1e6, "ovest": lons_u[0] / 1e6, "est": lons_u[-1] / 1e6,
            "passo_gradi": (lons_u[1] - lons_u[0]) / 1e6, "punti": [len(lons_u), len(lats_u)],
            "scarto_massimo": {k: round(v, 3) for k, v in scarti.items()}, "vento_10m": vento,
        })
    with open(os.path.join(uscita, "resoconto.json"), "w") as f:
        json.dump(resoconto, f, indent=1)
    righe = ["| file | MB | punti | passo | riquadro | minuti | scarto vento |", "|---|---|---|---|---|---|---|"]
    for r in resoconto:
        righe.append(f"| {r['file']} | {r['byte'] / 1e6:.2f} | {r['punti'][0]}×{r['punti'][1]} | {r['passo_gradi']}° | "
                     f"{r['sud']:.3f}-{r['nord']:.3f} N, {r['ovest']:.3f}-{r['est']:.3f} E | {r['ore']} | "
                     f"{max(r['scarto_massimo']['u10'], r['scarto_massimo']['v10'])} m/s |")
    righe.append("")
    for r in resoconto:
        righe.append(f"{r['file']}, vento a 10 m (m/s): " + "; ".join(
            f"+{v['minuti']}′ media {v['media']} ({v['min']}-{v['max']})" for v in r["vento_10m"]))
    testo = "\n".join(righe)
    print(testo)
    with open(os.path.join(uscita, "resoconto.md"), "w") as f:
        f.write(testo + "\n")


if __name__ == "__main__":
    main()
