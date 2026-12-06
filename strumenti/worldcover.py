"""ESA WorldCover 2021 (10 m) ritagliato su un'area, sulla griglia di 1" del rilievo Copernicus.

    python worldcover.py USCITA.npz SUD NORD OVEST EST

Tessere di 3° x 3° dal bucket pubblico esa-worldcover su AWS (lettura a finestre: sono COG).
Dove la tessera non esiste è mare aperto (classe 80, acqua). Si prende la classe più frequente in
blocchi di 3 x 3 pixel (0,9"), poi ogni pixel di 1" prende il blocco più vicino. Righe da sud a nord, come copdem_<area>.npz.
Classi: 10 alberi, 20 arbusti, 30 prati, 40 coltivi, 50 costruito, 60 nudo, 70 neve, 80 acqua,
90 zone umide, 95 mangrovie, 100 muschi e licheni.
Dati: ESA WorldCover 2021 v200, © ESA WorldCover project / Contains modified Copernicus Sentinel data (2021),
licenza CC BY 4.0.
"""

import math
import sys

import numpy as np

PASSO = 1.0 / 3600.0
CLASSI = np.array([10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100], dtype=np.uint8)
URL = "https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_{}_Map.tif"


def nome(lat, lon):
    return f"{'N' if lat >= 0 else 'S'}{abs(lat):02d}{'E' if lon >= 0 else 'W'}{abs(lon):03d}"


def main():
    import rasterio
    from rasterio.windows import Window
    uscita = sys.argv[1]
    sud, nord, ovest, est = map(float, sys.argv[2:6])
    ny = int(round((nord - sud) / PASSO))
    nx = int(round((est - ovest) / PASSO))
    classe = np.full((ny, nx), 80, dtype=np.uint8)
    for lat3 in range(math.floor(sud / 3) * 3, math.ceil(nord / 3) * 3, 3):
        for lon3 in range(math.floor(ovest / 3) * 3, math.ceil(est / 3) * 3, 3):
            url = URL.format(nome(lat3, lon3))
            try:
                src = rasterio.open(url)
            except Exception:
                print(f"tessera {nome(lat3, lon3)}: non c'è (mare)")
                continue
            with src:
                t = src.transform          # da nord-ovest, passo 1/12000°
                s, n = max(sud, lat3), min(nord, lat3 + 3)
                w, e = max(ovest, lon3), min(est, lon3 + 3)
                if s >= n or w >= e:
                    continue
                c0 = int(round((w - t.c) / t.a)); c1 = int(round((e - t.c) / t.a))
                r0 = int(round((n - t.f) / t.e)); r1 = int(round((s - t.f) / t.e))
                c0, r0 = c0 - c0 % 3, r0 - r0 % 3
                c1, r1 = c1 - (c1 - c0) % 3, r1 - (r1 - r0) % 3
                z = src.read(1, window=Window(c0, r0, c1 - c0, r1 - r0))
                h, wd = z.shape[0] // 3, z.shape[1] // 3
                z = z[:h * 3, :wd * 3].reshape(h, 3, wd, 3)
                conti = np.stack([(z == k).sum(axis=(1, 3), dtype=np.uint8) for k in CLASSI])
                moda = CLASSI[conti.argmax(axis=0)]
                moda[conti.sum(axis=0) == 0] = 80
                # sulla griglia d'uscita: 1" = 3,33 pixel di WorldCover, quindi i blocchi da 3 (0,9")
                # si portano sui pixel di 1" per vicinanza
                lat_n = t.f + r0 * t.e                       # bordo nord della finestra
                lon_w = t.c + c0 * t.a
                passo_b = 3 * abs(t.e)
                lat_c = sud + (np.arange(ny) + 0.5) * PASSO
                lon_c = ovest + (np.arange(nx) + 0.5) * PASSO
                righe = np.where((lat_c > lat_n - h * passo_b) & (lat_c < lat_n))[0]
                colonne = np.where((lon_c > lon_w) & (lon_c < lon_w + wd * passo_b))[0]
                br = np.clip(((lat_n - lat_c[righe]) / passo_b).astype(int), 0, h - 1)
                bc = np.clip(((lon_c[colonne] - lon_w) / passo_b).astype(int), 0, wd - 1)
                classe[np.ix_(righe, colonne)] = moda[np.ix_(br, bc)]
                vals, cnt = np.unique(moda, return_counts=True)
                print(f"tessera {nome(lat3, lon3)}: {h} x {wd} blocchi di 0,9\"; classi {dict(zip(vals.tolist(), cnt.tolist()))}")
    np.savez_compressed(uscita, classe=classe, sud=sud, ovest=ovest, passo=PASSO)
    acqua = (classe == 80).mean()
    print(f"{uscita}: {ny} x {nx}, acqua {acqua:.1%}")


if __name__ == "__main__":
    main()
