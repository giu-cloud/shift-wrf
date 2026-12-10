"""Il fondo della pagina della previsione: rilievo ombreggiato con le curve di livello, come le carte di Shift e di Pistrice
(Giano, 9/12/2026). Dal rilievo Copernicus GLO-30 e da WorldCover dell'area (release dati-fissi).

    python strumenti/rilievo_pagina.py copdem.npz worldcover.npz AREA USCITA.webp

Immagine in proiezione di Mercatore sui confini della finestra (gli stessi di mappe_previsione.py), per Leaflet.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mappe_previsione import FINESTRE, griglia  # noqa: E402

# il fondo fisso di tutta la pagina (Giano 10/12: la carta resta tutta col rilievo, i modelli si accendono sopra)
FONDI = {"fondo-nord": (37.2, 39.05, 11.75, 15.75), "fondo-sud": (36.55, 37.25, 12.2, 15.75)}
PX_KM = {"fondo-nord": 10.0, "fondo-sud": 10.0, "eolie": 12.0, "tirreno-sud": 6.0, "golfo-palermo": 16.0, "kothon-palermo": 40.0, "kothon-golfo": 32.0}


def main():
    dem_p, wc_p, area, uscita = sys.argv[1:5]
    from PIL import Image, ImageDraw
    import contourpy
    from scipy.ndimage import gaussian_filter, map_coordinates
    d, w = np.load(dem_p), np.load(wc_p)
    s0, o0, p = float(d["sud"]), float(d["ovest"]), float(d["passo"])
    riq = FONDI[area] if area in FONDI else FINESTRE[area]["riq"]
    # solo la finestra, con un margine (il rilievo intero non sta in memoria comodo)
    r0, r1 = int((riq[0] - 0.05 - s0) / p), int((riq[1] + 0.05 - s0) / p)
    c0, c1 = int((riq[2] - 0.05 - o0) / p), int((riq[3] + 0.05 - o0) / p)
    r0, c0 = max(r0, 0), max(c0, 0)
    q = d["quota"][r0:r1, c0:c1].astype(np.float32)
    cl = w["classe"][r0:r1, c0:c1]
    s0, o0 = s0 + r0 * p, o0 + c0 * p
    lat, lon = griglia(riq, PX_KM[area])
    ny, nx = len(lat), len(lon)
    # righe e colonne del rilievo (riga 0 = sud)
    rr = (lat - s0) / p - 0.5
    cc = (lon - o0) / p - 0.5
    RR, CC = np.meshgrid(rr, cc, indexing="ij")
    passo_px = (riq[3] - riq[2]) / nx / p  # celle del rilievo per pixel
    qs = gaussian_filter(q, max(0.5, passo_px / 2.5))
    h = map_coordinates(qs, [RR, CC], order=1, mode="nearest")
    acqua = ((cl == 80) | (cl == 0)) & (q <= 1)
    fa = map_coordinates(gaussian_filter(acqua.astype(np.float32), max(0.5, passo_px / 2.5)), [RR, CC], order=1, mode="nearest")
    mare = fa > 0.5
    h = np.where(mare, 0, np.maximum(h, 0))
    # ombreggiatura da nord-ovest
    dy = 111200.0 * (riq[1] - riq[0]) / ny
    dx = 111200.0 * np.cos(np.radians((riq[0] + riq[1]) / 2)) * (riq[3] - riq[2]) / nx
    gy, gx = np.gradient(h, dy, dx)
    az, el = np.radians(315), np.radians(45)
    pend = np.arctan(np.hypot(gx, gy) * 1.6)
    asp = np.arctan2(-gx, gy)
    luce = np.clip(np.sin(el) * np.cos(pend) + np.cos(el) * np.sin(pend) * np.cos(az - asp), 0, 1)
    # colori di terra secondo la quota: dalla pianura chiara al monte bruno
    tappe = np.array([0, 200, 600, 1200, 2000, 3300])
    colori = np.array([[236, 236, 222], [226, 224, 200], [214, 204, 172], [196, 178, 146], [178, 160, 140], [236, 232, 228]], float)
    rgb = np.stack([np.interp(h, tappe, colori[:, k]) for k in range(3)], -1)
    rgb = rgb * (0.62 + 0.45 * luce[..., None])
    rgb[mare] = (0xCF, 0xE3, 0xEC)
    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    # curve di livello ogni 200 m, più marcate ogni 1000 m
    gen = contourpy.contour_generator(z=gaussian_filter(h, 1.0))
    for liv in range(200, 3400, 200):
        forte = liv % 1000 == 0
        for ln in gen.lines(liv):
            if len(ln) < 4:
                continue
            dr.line([tuple(x) for x in ln], fill=(120, 96, 70) if forte else (150, 128, 102), width=2 if forte else 1)
    img.save(uscita, "WEBP", quality=80, method=6)
    print(area, nx, ny, os.path.getsize(uscita), "byte")


if __name__ == "__main__":
    main()
