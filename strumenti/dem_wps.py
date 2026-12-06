"""Copernicus DEM GLO-30 nel formato dei dati fissi di WPS (per HGT_M a 1 km e 333 m).

    python dem_wps.py USCITA SUD NORD OVEST EST

Scarica le tessere da 1° (bucket pubblico copernicus-dem-30m su AWS); dove la tessera
non esiste è mare (quota 0). Scrive USCITA/copdem_30m/index e i tasselli binari
(interi a 16 bit, little-endian, righe da sud a nord), più USCITA/copdem_30m.npz con
la griglia intera, che serve anche per il rilievo a inviluppo.
"""

import math
import os
import sys

import numpy as np

PASSO = 1.0 / 3600.0      # 1 secondo d'arco


def tessera(lat, lon):
    ns = "N" if lat >= 0 else "S"
    ew = "E" if lon >= 0 else "W"
    nome = f"Copernicus_DSM_COG_10_{ns}{abs(lat):02d}_00_{ew}{abs(lon):03d}_00_DEM"
    return f"https://copernicus-dem-30m.s3.amazonaws.com/{nome}/{nome}.tif"


def main():
    import rasterio
    from rasterio.enums import Resampling
    uscita = sys.argv[1]
    sud, nord, ovest, est = map(float, sys.argv[2:6])
    ny = int(round((nord - sud) / PASSO))
    nx = int(round((est - ovest) / PASSO))
    quota = np.zeros((ny, nx), dtype=np.float32)        # righe da sud a nord
    lat_c = sud + (np.arange(ny) + 0.5) * PASSO
    lon_c = ovest + (np.arange(nx) + 0.5) * PASSO
    for lat in range(math.floor(sud), math.ceil(nord)):
        for lon in range(math.floor(ovest), math.ceil(est)):
            url = tessera(lat, lon)
            try:
                src = rasterio.open(url)
            except Exception:
                print(f"tessera {lat} {lon}: non c'è (mare)")
                continue
            with src:
                # sopra i 50° le tessere hanno passo diverso in longitudine: qui no
                righe = np.where((lat_c >= lat) & (lat_c < lat + 1))[0]
                colonne = np.where((lon_c >= lon) & (lon_c < lon + 1))[0]
                if righe.size == 0 or colonne.size == 0:
                    continue
                z = src.read(1, out_shape=(src.height, src.width), resampling=Resampling.nearest).astype(np.float32)
                t = src.transform
                # indici nella tessera (la tessera va da nord a sud)
                cc = np.clip(((lon_c[colonne] - t.c) / t.a).astype(int), 0, src.width - 1)
                rr = np.clip(((lat_c[righe] - t.f) / t.e).astype(int), 0, src.height - 1)
                quota[np.ix_(righe, colonne)] = z[np.ix_(rr, cc)]
                print(f"tessera {lat} {lon}: letta, quota massima {z.max():.0f} m")
    quota = np.nan_to_num(np.clip(quota, -50, 9000))
    cartella = os.path.join(uscita, "copdem_30m")
    os.makedirs(cartella, exist_ok=True)
    # tasselli: dimensioni che dividono la griglia
    def divisore(n, vicino):
        migliori = [d for d in range(vicino // 2, vicino * 2) if n % d == 0]
        return min(migliori, key=lambda d: abs(d - vicino)) if migliori else n
    tx, ty = divisore(nx, 1800), divisore(ny, 1800)
    with open(os.path.join(cartella, "index"), "w") as f:
        f.write("type=continuous\nsigned=yes\nprojection=regular_ll\n"
                f"dx={PASSO:.9f}\ndy={PASSO:.9f}\nknown_x=1.0\nknown_y=1.0\n"
                f"known_lat={lat_c[0]:.9f}\nknown_lon={lon_c[0]:.9f}\n"
                f"wordsize=2\ntile_x={tx}\ntile_y={ty}\ntile_z=1\nendian=little\n"
                "units=\"meters MSL\"\ndescription=\"Copernicus DEM GLO-30 (ESA, 2021)\"\n")
    q16 = np.round(quota).astype("<i2")
    n = 0
    for j0 in range(0, ny, ty):
        for i0 in range(0, nx, tx):
            blocco = q16[j0:j0 + ty, i0:i0 + tx]
            nome = f"{i0 + 1:05d}-{i0 + tx:05d}.{j0 + 1:05d}-{j0 + ty:05d}"
            blocco.tofile(os.path.join(cartella, nome))
            n += 1
    np.savez_compressed(os.path.join(uscita, "copdem_30m.npz"), quota=q16, sud=sud, ovest=ovest, passo=PASSO)
    print(f"griglia {nx} x {ny}, tasselli {tx} x {ty} ({n}), quota massima {quota.max():.0f} m")


if __name__ == "__main__":
    main()
