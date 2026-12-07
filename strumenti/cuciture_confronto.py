"""Il giro delle cuciture (F18, punto 2): all'ora di cucitura T, quanto differiscono i pezzi.

    python cuciture_confronto.py CARTELLA_GRIB copdem_eolie.npz USCITA_PREFISSO SCENA [SCENA ...]

Per ogni scena (corsa ECMWF AAAAMMGG_HH) e T = corsa + 15 h, quattro campi a 1 km della stessa ora:
  A  = il pezzo che finisce a T (WRF da corsa+6, 9 ore);
  B3 = il pezzo che comincia a T con 3 ore di avvio (WRF da corsa+12);
  B6 = lo stesso con 6 ore di avvio (WRF da corsa+9);
  C  = il riferimento, con 12 ore di avvio (WRF da corsa+3).
File attesi: phoenician_cuciture_<SCENA>_<PEZZO>_1km.grb2 (wrf_grib.py).

Misure (Fable, F18):
- differenza vettoriale media |V_X − V_C| sul mare, entro 25 km dalle isole Eolie e al largo (oltre 30 km da ogni terra);
- le scie come oggetti dietro Salina e Lipari: lunghezza (fin dove il vento torna al 90% di quello a monte, al
  massimo 40 km) e vento minimo nei primi 15 km, lungo la direzione del vento medio;
- regola: se con 3 ore la differenza vicino alle isole supera 1 m/s in media, 3 ore non bastano.
Mare e terra dal rilievo Copernicus (quota > 0 = terra). Isole: la terra nel riquadro 38,3-38,9 N, 14,2-15,4 E.
"""

import os
import sys
from datetime import datetime, timedelta

import numpy as np
import eccodes as ec
from scipy import ndimage

PEZZI = {"A": 6, "B3": 12, "B6": 9, "C": 3}        # ore dalla corsa alla partenza di WRF
T_ORE = 15
ISOLE = {"Salina": (38.555, 14.845), "Lipari": (38.48, 14.945)}


def leggi(percorso):
    campi, rif = {}, None
    with open(percorso, "rb") as f:
        while True:
            h = ec.codes_grib_new_from_file(f)
            if h is None:
                break
            nome = ec.codes_get(h, "shortName")
            if nome in ("10u", "10v"):
                t = ec.codes_get(h, "forecastTime")
                rif = datetime.strptime(f"{ec.codes_get(h, 'dataDate')}{ec.codes_get(h, 'dataTime'):04d}", "%Y%m%d%H%M")
                ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj")
                la1, la2 = ec.codes_get(h, "latitudeOfFirstGridPointInDegrees"), ec.codes_get(h, "latitudeOfLastGridPointInDegrees")
                lo1, lo2 = ec.codes_get(h, "longitudeOfFirstGridPointInDegrees"), ec.codes_get(h, "longitudeOfLastGridPointInDegrees")
                campi.setdefault(rif + timedelta(minutes=t), {})[nome] = ec.codes_get_values(h).reshape(nj, ni)
            ec.codes_release(h)
    return campi, np.linspace(la1, la2, nj), np.linspace(lo1, lo2, ni)


def maschere(dem, lats, lons):
    q, s0, w0, p = dem["quota"], float(dem["sud"]), float(dem["ovest"]), float(dem["passo"])
    terra = q > 0
    la_c = s0 + (np.arange(q.shape[0]) + 0.5) * p
    lo_c = w0 + (np.arange(q.shape[1]) + 0.5) * p
    isole = terra & ((la_c >= 38.3) & (la_c <= 38.9))[:, None] & ((lo_c >= 14.2) & (lo_c <= 15.4))[None, :]
    passi = (p * 111195.0, p * 111195.0 * np.cos(np.radians(38.5)))
    d_isole = ndimage.distance_transform_edt(~isole, sampling=passi)
    d_terra = ndimage.distance_transform_edt(~terra, sampling=passi)
    r = np.clip(((lats - s0) / p).astype(int), 0, q.shape[0] - 1)
    c = np.clip(((lons - w0) / p).astype(int), 0, q.shape[1] - 1)
    mare = ~terra[np.ix_(r, c)]
    vicino = mare & (d_isole[np.ix_(r, c)] <= 25000)
    largo = mare & (d_terra[np.ix_(r, c)] > 30000)
    return mare, vicino, largo, terra[np.ix_(r, c)]


def campiona(f, lats, lons, la, lo):
    fj = np.interp(la, lats[::-1], np.arange(len(lats))[::-1])
    fi = np.interp(lo, lons, np.arange(len(lons)))
    return ndimage.map_coordinates(f, [[fj], [fi]], order=1)[0]


def scia(u, v, lats, lons, mare, isola):
    la0, lo0 = ISOLE[isola]
    sp = np.hypot(u, v)
    # direzione del vento medio sul mare entro 30 km dall'isola
    dy = (lats[:, None] - la0) * 111.195
    dx = (lons[None, :] - lo0) * 111.195 * np.cos(np.radians(la0))
    vic = mare & (np.hypot(dx, dy) < 30)
    um, vm = u[vic].mean(), v[vic].mean()
    ex, ey = um / np.hypot(um, vm), vm / np.hypot(um, vm)          # verso cui va il vento
    monte = vic & ((dx * ex + dy * ey) < -5) & (np.hypot(dx, dy) > 8)
    v_monte = sp[monte].mean()
    km = np.arange(0, 45.5, 0.5)
    la = la0 + km * ey / 111.195
    lo = lo0 + km * ex / (111.195 * np.cos(np.radians(la0)))
    lungo = np.array([campiona(sp, lats, lons, a, b) for a, b in zip(la, lo)])
    in_mare = np.array([campiona(mare.astype(float), lats, lons, a, b) > 0.5 for a, b in zip(la, lo)])
    k0 = np.argmax(in_mare) if in_mare.any() else 0
    dopo = lungo[k0:]
    rec = np.where(dopo >= 0.9 * v_monte)[0]
    lunghezza = float(km[rec[0]] if rec.size else min(40.0, km[-1] - km[k0]))
    minimo = float(dopo[:31].min()) if dopo.size else float("nan")
    return lunghezza, minimo, float(v_monte)


def main():
    cartella, dem_p, prefisso = sys.argv[1], sys.argv[2], sys.argv[3]
    scene = sys.argv[4:]
    dem = np.load(dem_p)
    righe = ["# Cuciture: la differenza all'ora di cucitura", "",
             "T = corsa ECMWF + 15 h. Differenza vettoriale media |V − V_C| in m/s sul mare; scie dietro Salina e Lipari.", "",
             "| Scena | Pezzo | Entro 25 km dalle isole | Al largo | Scia Salina (km, min m/s) | Scia Lipari (km, min m/s) |",
             "|---|---|---|---|---|---|"]
    riass = {k: [] for k in ("A", "B3", "B6")}
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    for scena in scene:
        corsa = datetime.strptime(scena, "%Y%m%d_%H")
        T = corsa + timedelta(hours=T_ORE)
        campi = {}
        for p in PEZZI:
            f = os.path.join(cartella, f"phoenician_cuciture_{scena}_{p}_1km.grb2")
            if not os.path.exists(f):
                continue
            c, lats, lons = leggi(f)
            if T in c:
                campi[p] = c[T]
        if "C" not in campi:
            righe.append(f"| {scena} | manca il riferimento C | | | | |")
            continue
        mare, vicino, largo, terra = maschere(dem, lats, lons)
        uc, vc = campi["C"]["10u"], campi["C"]["10v"]
        for p in ("A", "B3", "B6", "C"):
            if p not in campi:
                righe.append(f"| {scena} | {p}: manca | | | | |")
                continue
            u, v = campi[p]["10u"], campi[p]["10v"]
            dv = np.hypot(u - uc, v - vc)
            sc = [scia(u, v, lats, lons, mare, i) for i in ISOLE]
            dvic = float(dv[vicino].mean()); dlar = float(dv[largo].mean()) if largo.any() else float("nan")
            if p != "C":
                riass[p].append(dvic)
            righe.append(f"| {scena} | {p} | {dvic:.2f} | {dlar:.2f} | {sc[0][0]:.0f}, {sc[0][1]:.1f} | {sc[1][0]:.0f}, {sc[1][1]:.1f} |")
        fig, ax = plt.subplots(2, 2, figsize=(12, 10))
        for a, p in zip(ax.ravel(), ("A", "B3", "B6", "C")):
            if p not in campi:
                a.set_axis_off(); continue
            sp = np.hypot(campi[p]["10u"], campi[p]["10v"]) * 1.94384
            m = a.pcolormesh(lons, lats, np.where(mare, sp, np.nan), cmap="turbo", vmin=0, vmax=30, shading="auto")
            a.contour(lons, lats, terra.astype(float), levels=[0.5], colors="k", linewidths=0.7)
            st = 6
            a.quiver(lons[::st], lats[::st], campi[p]["10u"][::st, ::st], campi[p]["10v"][::st, ::st], scale=350, width=0.002)
            nomi = {"A": "A: finisce a T (9 h dopo la partenza)", "B3": "B: comincia a T, 3 h di avvio",
                    "B6": "B: comincia a T, 6 h di avvio", "C": "C: riferimento, 12 h di avvio"}
            a.set_title(nomi[p], fontsize=10)
            a.set_aspect(1 / np.cos(np.radians(38.5)))
            plt.colorbar(m, ax=a, shrink=0.8, label="nodi")
        fig.suptitle(f"Cucitura, corsa {scena[:4]}-{scena[4:6]}-{scena[6:8]} {scena[9:]}z, T = {T:%d/%m %H} UTC")
        plt.tight_layout()
        plt.savefig(f"{prefisso}_{scena}.png", dpi=85)
        plt.close(fig)
    righe += ["", "## In media sulle scene", ""]
    for p, v in riass.items():
        if v:
            righe.append(f"- {p}: {np.mean(v):.2f} m/s entro 25 km dalle isole ({len(v)} scene).")
    if riass["B3"]:
        m3 = float(np.mean(riass["B3"]))
        righe.append("")
        righe.append(f"Con 3 ore la differenza vicino alle isole è {m3:.2f} m/s. **Non è il verdetto:** la regola "
                     "(piano senza Fable, sezione 5) usa D = differenza vicino alle isole meno quella al largo, con il "
                     "controllo di senso D(B3) ≥ D(B6) ≥ D(A); vedi modello_meteo/cuciture_risultati.md (F38, 7/12/2026).")
    open(prefisso + ".md", "w").write("\n".join(righe) + "\n")
    print("\n".join(righe))


if __name__ == "__main__":
    main()
