"""Controllo veloce delle uscite di WRF: valori plausibili, niente buchi.

    python controlla_wrfout.py CARTELLA > controllo.md
"""

import glob
import os
import sys

import numpy as np
from netCDF4 import Dataset


def main():
    righe = ["# Controllo delle uscite di WRF", "",
             "| File | Ora | Vento 10 m sul mare: min / media / max (m/s) | T2 (°C) | PSFC (hPa) | HGT max (m) | NaN |",
             "|---|---|---|---|---|---|---|"]
    for f in sorted(glob.glob(os.path.join(sys.argv[1], "wrfout_d0*"))):
        with Dataset(f) as nc:
            tempi = ["".join(x.decode() for x in t) for t in nc.variables["Times"][:]]
            mare = nc.variables["LANDMASK"][0] < 0.5
            hgt = float(nc.variables["HGT"][0].max())
            for k, t in enumerate(tempi):
                u, v = nc.variables["U10"][k], nc.variables["V10"][k]
                w = np.hypot(u, v)[mare]
                t2 = nc.variables["T2"][k] - 273.15
                ps = nc.variables["PSFC"][k] / 100.0
                nan = int(sum(np.isnan(np.asarray(nc.variables[x][k])).sum() for x in ("U10", "V10", "T2", "PSFC")))
                righe.append(f"| {os.path.basename(f)[:10]} | {t} | {w.min():.1f} / {w.mean():.1f} / {w.max():.1f} | "
                             f"{float(t2.min()):.1f} / {float(t2.max()):.1f} | {float(ps.min()):.0f} / {float(ps.max()):.0f} | "
                             f"{hgt:.0f} | {nan} |")
    print("\n".join(righe))


if __name__ == "__main__":
    main()
