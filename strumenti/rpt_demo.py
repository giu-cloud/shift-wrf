"""Materiale dimostrativo per Roma per Tutti (C1.2, 12/12): due immagini e un video di 20-30 s.

    python rpt_demo.py CARTELLA_GRIB CARTELLA_USCITA

Usa i GRIB delle prove rpt-ventotene (3 km e 1 km) e scarica lo 0,25° ECMWF della stessa corsa dalla copia Google
per il confronto. Dati di aprile 2026 (prova): la regata del 2027 non è ancora prevedibile.
"""
import datetime as dt
import glob
import json
import os
import subprocess
import sys
import urllib.request

import cartopy.crs as ccrs
import cartopy.feature as cf
import eccodes as ec
import matplotlib
matplotlib.use("Agg")
import matplotlib.colors as mc
import matplotlib.pyplot as plt
import numpy as np

ENT, USC = sys.argv[1], sys.argv[2]
os.makedirs(USC, exist_ok=True)
KN = 1.943844

# Percorso 2027 (Giano 12/12): Riva di Traiano → cancello Ventotene–Santo Stefano → Ischia → Napoli
# (Castel dell'Ovo–Torre del Greco) → Punta Campanella → Capri → ritorno
PERCORSO = [("Riva di Traiano", 42.065, 11.810), ("Ventotene", 40.795, 13.425), ("Ischia", 40.735, 13.960),
            ("Napoli", 40.828, 14.248), ("Torre del Greco", 40.780, 14.365), ("Punta Campanella", 40.565, 14.322),
            ("Capri", 40.548, 14.205), ("Riva di Traiano", 42.065, 11.810)]

COLORI = [(0, "#2b3a8c"), (5, "#2f7fc1"), (10, "#38b6a3"), (14, "#7bcf5a"), (18, "#e8d64a"),
          (22, "#f29b38"), (27, "#e0483a"), (33, "#b0236a"), (40, "#6d1b7b")]
CMAP = mc.LinearSegmentedColormap.from_list("nodi", [(v / 40, c) for v, c in COLORI])
NORM = mc.Normalize(0, 40)


def leggi(f):
    """{(shortName, istante): campo}, lat, lon, data di riferimento"""
    out, lat, lon, rif = {}, None, None, None
    with open(f, "rb") as fh:
        while (h := ec.codes_grib_new_from_file(fh)) is not None:
            sn = ec.codes_get(h, "shortName")
            r = dt.datetime.strptime(f"{ec.codes_get(h, 'dataDate')}{ec.codes_get(h, 'dataTime'):04d}", "%Y%m%d%H%M")
            un = ec.codes_get(h, "indicatorOfUnitOfTimeRange")
            st = ec.codes_get(h, "forecastTime")
            t = r + (dt.timedelta(minutes=st) if un == 0 else dt.timedelta(hours=st))
            ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj")
            if lat is None:
                la = ec.codes_get_array(h, "latitudes").reshape(nj, ni)
                lo = ec.codes_get_array(h, "longitudes").reshape(nj, ni)
                lat, lon, rif = la, lo, r
            out[(sn, t)] = ec.codes_get_values(h).reshape(nj, ni)
            ec.codes_release(h)
    return out, lat, lon, rif


def ecmwf_025(corsa, passo):
    """10u/10v dello 0,25° ECMWF (copia Google) per corsa AAAAMMGG_HH e passo in ore"""
    d, h = corsa.split("_")
    righe = None
    for fonte in ("https://storage.googleapis.com/ecmwf-open-data", "https://data.ecmwf.int/forecasts",
                  "https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com"):
        for coda in ("", "-sfc"):
            base = f"{fonte}/{d}/{h}z/ifs/0p25/oper/{d}{h}0000-{passo}h-oper-fc{coda}"
            try:
                righe = [json.loads(l) for l in urllib.request.urlopen(base + ".index").read().decode().splitlines() if l.strip()]
                print("ECMWF da", base)
                break
            except Exception as e:
                print("niente:", base, e)
        if righe:
            break
    campi = {}
    for r in righe:
        if r.get("param") in ("10u", "10v"):
            q = urllib.request.Request(base + ".grib2", headers={"Range": f"bytes={r['_offset']}-{r['_offset'] + r['_length'] - 1}"})
            h_ = ec.codes_new_from_message(urllib.request.urlopen(q).read())
            ni, nj = ec.codes_get(h_, "Ni"), ec.codes_get(h_, "Nj")
            campi[r["param"]] = ec.codes_get_values(h_).reshape(nj, ni)
            la = ec.codes_get_array(h_, "latitudes").reshape(nj, ni)
            lo = ec.codes_get_array(h_, "longitudes").reshape(nj, ni)
            ec.codes_release(h_)
    lo = np.where(lo > 180, lo - 360, lo)
    return campi["10u"], campi["10v"], la, lo


def mappa(ax, est):
    ax.set_extent(est, ccrs.PlateCarree())
    ax.add_feature(cf.NaturalEarthFeature("physical", "land", "10m"), facecolor="#d9d4c7", edgecolor="none", zorder=2, alpha=0.0)
    ax.add_feature(cf.NaturalEarthFeature("physical", "coastline", "10m"), facecolor="none", edgecolor="#1b1b1b", linewidth=0.7, zorder=4)
    ax.add_feature(cf.NaturalEarthFeature("physical", "minor_islands_coastline", "10m"), facecolor="none", edgecolor="#1b1b1b", linewidth=0.7, zorder=4)


def percorso(ax, nomi=True, z=6):
    xs, ys = [p[2] for p in PERCORSO], [p[1] for p in PERCORSO]
    ax.plot(xs, ys, color="white", lw=3.2, transform=ccrs.PlateCarree(), zorder=z, solid_capstyle="round")
    ax.plot(xs, ys, color="#111", lw=1.4, ls=(0, (4, 2)), transform=ccrs.PlateCarree(), zorder=z + 1)
    if nomi:
        visti = set()
        for n, la, lo in PERCORSO:
            if n in visti:
                continue
            visti.add(n)
            ax.plot(lo, la, "o", ms=5, mfc="white", mec="#111", transform=ccrs.PlateCarree(), zorder=z + 2)
            ax.text(lo + 0.06, la + 0.04, n, fontsize=8.5, transform=ccrs.PlateCarree(), zorder=z + 3,
                    color="#111", bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))


def frecce(ax, lon, lat, u, v, passo, z=5):
    s = np.hypot(u, v) + 1e-6
    ax.quiver(lon[::passo, ::passo], lat[::passo, ::passo], (u / s)[::passo, ::passo], (v / s)[::passo, ::passo],
              transform=ccrs.PlateCarree(), scale=38, width=0.0022, headwidth=3.5, color="#111", alpha=0.75, zorder=z)


def firma(fig, testo):
    fig.text(0.012, 0.035, testo, fontsize=7.5, color="#333", ha="left", va="bottom")
    fig.text(0.012, 0.008, "Phoenician Forecast · modello sperimentale", fontsize=9, color="#111",
             ha="left", va="bottom", weight="bold")


def barra(fig, ax):
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=NORM, cmap=CMAP), ax=ax, orientation="horizontal",
                      fraction=0.035, pad=0.03, aspect=45)
    cb.set_label("vento a 10 m (nodi)", fontsize=8.5)
    cb.ax.tick_params(labelsize=8)


ora = lambda t: (t + dt.timedelta(hours=2)).strftime("%a %d/%m %H:%M").replace("Sat", "sab").replace("Sun", "dom")

f3 = glob.glob(os.path.join(ENT, "phoenician_rpt-ventotene_*_3km.grb2"))[0]
f1 = glob.glob(os.path.join(ENT, "phoenician_rpt-napoli_*_1km.grb2"))[0]
c3, la3, lo3, rif = leggi(f3)
c1, la1, lo1, _ = leggi(f1)
corsa = rif.strftime("%Y%m%d_") + f"{rif.hour:02d}"
# la corsa del GRIB è quella dell'avvio di WRF (06): la corsa ECMWF è quella del nome del file
corsa_ec = os.path.basename(f3).split("_")[2] + "_" + os.path.basename(f3).split("_")[3]
tempi3 = sorted({t for (s, t) in c3 if s == "10u"})
tempi1 = sorted({t for (s, t) in c1 if s == "10u"})
EST = [11.0, 15.0, 39.8, 42.4]

# 1) il percorso sul 3 km, all'istante con più vento lungo la rotta (semplice: il massimo medio)
vel = {t: np.hypot(c3[("10u", t)], c3[("10v", t)]) * KN for t in tempi3}
t_im = max(tempi3[2:], key=lambda t: np.nanmean(vel[t]))
fig = plt.figure(figsize=(10, 8.4), dpi=150)
ax = fig.add_axes([0.02, 0.1, 0.96, 0.82], projection=ccrs.PlateCarree())
mappa(ax, EST)
ax.pcolormesh(lo3, la3, vel[t_im], cmap=CMAP, norm=NORM, shading="auto", transform=ccrs.PlateCarree(), zorder=1)
frecce(ax, lo3, la3, c3[("10u", t_im)], c3[("10v", t_im)], 5)
percorso(ax)
ax.set_title(f"Roma per Tutti · percorso 2027 sul vento a 3 km · {ora(t_im)} (ora italiana)", fontsize=11.5, loc="left")
barra(fig, ax)
firma(fig, f"Dati di prova: WRF 3 km su ECMWF {corsa_ec.replace('_', ' ')} UTC (aprile 2026). Fonti: ECMWF open data, Copernicus DEM, ESA WorldCover.")
fig.savefig(os.path.join(USC, "rpt_percorso_3km.png"))
plt.close(fig)

# 2) 1 km attorno a Ventotene contro ECMWF 0,25° alla stessa ora
corsa_ec1 = "_".join(os.path.basename(f1).split("_")[2:4])
r1 = dt.datetime.strptime(corsa_ec1, "%Y%m%d_%H")
# l'ora (multiplo di 3 della corsa) con più vento medio nel 1 km
cand = [t for t in tempi1 if t.minute == 0 and int((t - r1).total_seconds() // 3600) % 3 == 0]
t_c = max(cand, key=lambda t: np.nanmean(np.hypot(c1[("10u", t)], c1[("10v", t)])))
passo_ec = int((t_c - r1).total_seconds() // 3600)
corsa_ec = corsa_ec1
ue, ve, lae, loe = ecmwf_025(corsa_ec, passo_ec)
E1 = [float(lo1.min()), float(lo1.max()), float(la1.min()), float(la1.max())]
fig = plt.figure(figsize=(12, 5.6), dpi=150)
for i, (tit, lo_, la_, u_, v_, pa) in enumerate([
        ("ECMWF 0,25° (≈ 25 km)", loe, lae, ue, ve, 1),
        ("Phoenician 1 km", lo1, la1, c1[("10u", t_c)], c1[("10v", t_c)], 3)]):
    ax = fig.add_axes([0.02 + i * 0.49, 0.16, 0.47, 0.74], projection=ccrs.PlateCarree())
    mappa(ax, E1)
    ax.pcolormesh(lo_, la_, np.hypot(u_, v_) * KN, cmap=CMAP, norm=NORM, shading="nearest" if pa == 1 else "auto",
                  transform=ccrs.PlateCarree(), zorder=1)
    frecce(ax, lo_, la_, u_, v_, pa)
    percorso(ax, nomi=False)
    for n, la, lo in PERCORSO:
        if E1[0] < lo < E1[1] and E1[2] < la < E1[3] and n != "Torre del Greco":
            ax.text(lo + 0.01, la + 0.012, n, fontsize=8, transform=ccrs.PlateCarree(), zorder=9,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.8))
    ax.set_title(tit, fontsize=11, loc="left")
fig.suptitle(f"Stesso istante, stessa scala: {ora(t_c)} (ora italiana)", x=0.02, ha="left", fontsize=12)
cax = fig.add_axes([0.25, 0.115, 0.5, 0.025])
cb = fig.colorbar(plt.cm.ScalarMappable(norm=NORM, cmap=CMAP), cax=cax, orientation="horizontal")
cb.set_label("vento a 10 m (nodi)", fontsize=8.5)
firma(fig, f"Dati di prova (aprile 2026), corsa ECMWF {corsa_ec.replace('_', ' ')} UTC. Fonti: ECMWF open data, Copernicus DEM, ESA WorldCover.")
fig.savefig(os.path.join(USC, "rpt_napoli_1km_vs_ecmwf.png"))
plt.close(fig)

# 3) video: il 3 km sul percorso, ore interpolate (8 fotogrammi per ora, 6 al secondo)
fig = plt.figure(figsize=(9.6, 8.0), dpi=100)  # 960×800
ax = fig.add_axes([0.02, 0.1, 0.96, 0.82], projection=ccrs.PlateCarree())
mappa(ax, EST)
m = ax.pcolormesh(lo3, la3, vel[tempi3[0]], cmap=CMAP, norm=NORM, shading="auto", transform=ccrs.PlateCarree(), zorder=1)
P = 5
s0 = lambda t: (c3[("10u", t)], c3[("10v", t)])
u0, v0 = s0(tempi3[0])
q = ax.quiver(lo3[::P, ::P], la3[::P, ::P], u0[::P, ::P], v0[::P, ::P], transform=ccrs.PlateCarree(), scale=38,
              width=0.0022, headwidth=3.5, color="#111", alpha=0.75, zorder=5)
percorso(ax)
tit = ax.set_title("", fontsize=11.5, loc="left")
barra(fig, ax)
firma(fig, "Dati di prova: WRF 3 km su ECMWF (aprile 2026). Fonti: ECMWF open data, Copernicus DEM, ESA WorldCover.")
W, H = fig.canvas.get_width_height()
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                       "-r", "6", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                       "-vf", "minterpolate=fps=24:mi_mode=blend", os.path.join(USC, "rpt_vento_3km.mp4")], stdin=subprocess.PIPE)
N = 8
for a, b in zip(tempi3[:-1], tempi3[1:]):
    ua, va = s0(a)
    ub, vb = s0(b)
    for k in range(N):
        w = k / N
        u, v = ua * (1 - w) + ub * w, va * (1 - w) + vb * w
        m.set_array((np.hypot(u, v) * KN).ravel())
        s = np.hypot(u, v) + 1e-6
        q.set_UVC((u / s)[::P, ::P], (v / s)[::P, ::P])
        tit.set_text(f"Roma per Tutti · vento a 3 km · {ora(a + (b - a) * w)}")
        fig.canvas.draw()
        ff.stdin.write(fig.canvas.buffer_rgba().tobytes())
ff.stdin.close()
ff.wait()
print("fatto", os.listdir(USC))
