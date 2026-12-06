"""Rilievo a inviluppo: le isole tengono l'altezza della cima nella maglia di WRF.

    python inviluppo.py geo_em.d02.nc copdem_AREA.npz [SUD NORD OVEST EST]

Per ogni cella del file di geogrid, dentro il riquadro (di serie le Eolie, senza la
Sicilia), HGT_M diventa il massimo dei punti del rilievo Copernicus a 30 m che cadono
nella cella, se è più alto di quello che c'è. HGT_U e HGT_V si rifanno come medie.
Modifica il file sul posto e stampa che cosa ha cambiato.
"""

import math
import sys

import numpy as np
from netCDF4 import Dataset

EOLIE = (38.30, 38.90, 14.30, 15.30)


def main():
    geo, dem = sys.argv[1], sys.argv[2]
    sud, nord, ovest, est = map(float, sys.argv[3:7]) if len(sys.argv) >= 7 else EOLIE
    d = np.load(dem)
    q = d["quota"].astype(np.float32)          # righe da sud a nord
    s0, o0, passo = float(d["sud"]), float(d["ovest"]), float(d["passo"])
    with Dataset(geo, "r+") as nc:
        lat = nc.variables["XLAT_M"][0]
        lon = nc.variables["XLONG_M"][0]
        h = nc.variables["HGT_M"][0]
        dx = float(nc.getncattr("DX"))
        nuovo = h.copy()
        cambiate = 0
        prima_max = {}
        for j in range(h.shape[0]):
            for i in range(h.shape[1]):
                la, lo = float(lat[j, i]), float(lon[j, i])
                if not (sud <= la <= nord and ovest <= lo <= est):
                    continue
                mezza_lat = 0.5 * dx / 111320.0
                mezza_lon = 0.5 * dx / (111320.0 * math.cos(math.radians(la)))
                r0 = max(0, int((la - mezza_lat - s0) / passo))
                r1 = min(q.shape[0], int((la + mezza_lat - s0) / passo) + 1)
                c0 = max(0, int((lo - mezza_lon - o0) / passo))
                c1 = min(q.shape[1], int((lo + mezza_lon - o0) / passo) + 1)
                if r1 <= r0 or c1 <= c0:
                    continue
                cima = float(q[r0:r1, c0:c1].max())
                if cima > nuovo[j, i] and cima > 0:
                    nuovo[j, i] = cima
                    cambiate += 1
        nc.variables["HGT_M"][0] = nuovo
        if "HGT_U" in nc.variables:
            hu = nc.variables["HGT_U"][0]
            hu[:, 1:-1] = 0.5 * (nuovo[:, 1:] + nuovo[:, :-1])
            nc.variables["HGT_U"][0] = hu
        if "HGT_V" in nc.variables:
            hv = nc.variables["HGT_V"][0]
            hv[1:-1, :] = 0.5 * (nuovo[1:, :] + nuovo[:-1, :])
            nc.variables["HGT_V"][0] = hv
        dentro = (lat >= sud) & (lat <= nord) & (lon >= ovest) & (lon <= est)
        print(f"celle alzate: {cambiate}; quota massima nel riquadro {float(h[dentro].max()):.0f} → "
              f"{float(nuovo[dentro].max()):.0f} m; alzata media sulle celle cambiate "
              f"{float((nuovo - h)[nuovo > h].mean()) if cambiate else 0:.0f} m")
        # pendenza massima nel riquadro, dopo
        gy, gx = np.gradient(nuovo, dx, dx)
        pend = np.degrees(np.arctan(np.hypot(gx, gy)))
        print(f"pendenza massima nel riquadro dopo: {float(pend[dentro].max()):.0f}°")


if __name__ == "__main__":
    main()
