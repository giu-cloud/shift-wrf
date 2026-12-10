"""La linea di costa della pagina della previsione, da WorldCover e dal rilievo Copernicus (release dati-fissi).

    python strumenti/costa_pagina.py copdem.npz worldcover.npz AREA USCITA.json [PASSO_M] [SEMPLIFICA_GRADI]

Linee [[lat, lon], ...] dove la frazione d'acqua, mediata su celle di PASSO_M metri (90 di serie), vale 0,5;
semplificate con Douglas-Peucker (0,0004° di serie). Le finestre sono quelle di mappe_previsione.py.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mappe_previsione import FINESTRE  # noqa: E402
from rilievo_pagina import FONDI  # noqa: E402


def semplifica(pt, tol):
    if len(pt) < 3:
        return pt
    a, b = pt[0], pt[-1]
    d = b - a
    n = np.hypot(*d)
    if n == 0:
        dist = np.hypot(*(pt - a).T)
    else:
        dist = np.abs(d[0] * (pt[:, 1] - a[1]) - d[1] * (pt[:, 0] - a[0])) / n
    i = int(np.argmax(dist))
    if dist[i] <= tol:
        return np.array([a, b])
    return np.vstack([semplifica(pt[: i + 1], tol)[:-1], semplifica(pt[i:], tol)])


def main():
    dem_p, wc_p, area, uscita = sys.argv[1:5]
    passo_m = float(sys.argv[5]) if len(sys.argv) > 5 else 90.0
    tol = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0004
    import contourpy
    d, w = np.load(dem_p), np.load(wc_p)
    s0, o0, p = float(d["sud"]), float(d["ovest"]), float(d["passo"])
    riq = FONDI[area] if area in FONDI else FINESTRE[area]["riq"]
    m = 0.03
    r0, r1 = max(int((riq[0] - m - s0) / p), 0), int((riq[1] + m - s0) / p)
    c0, c1 = max(int((riq[2] - m - o0) / p), 0), int((riq[3] + m - o0) / p)
    q = d["quota"][r0:r1, c0:c1]
    cl = w["classe"][r0:r1, c0:c1]
    acqua = (((cl == 80) | (cl == 0)) & (q <= 1)).astype(np.float32)
    k = max(1, int(round(passo_m / (p * 111200.0))))
    ny, nx = acqua.shape[0] // k, acqua.shape[1] // k
    fa = acqua[: ny * k, : nx * k].reshape(ny, k, nx, k).mean(axis=(1, 3))
    lat = s0 + (r0 + (np.arange(ny) + 0.5) * k) * p
    lon = o0 + (c0 + (np.arange(nx) + 0.5) * k) * p
    linee = []
    for ln in contourpy.contour_generator(z=fa).lines(0.5):
        pt = np.column_stack([np.interp(ln[:, 1], np.arange(ny), lat), np.interp(ln[:, 0], np.arange(nx), lon)])
        pt = semplifica(pt, tol)
        if len(pt) >= 2:
            linee.append([[round(a, 5), round(b, 5)] for a, b in pt])
    json.dump(linee, open(uscita, "w"), separators=(",", ":"))
    print(area, len(linee), "linee", sum(len(x) for x in linee), "punti", os.path.getsize(uscita), "byte")


if __name__ == "__main__":
    main()
