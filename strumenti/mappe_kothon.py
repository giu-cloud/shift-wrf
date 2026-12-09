"""Le mappe di Kothon con i nomi (decisione di Giano, 9/12/2026: radar_confronto_giano_09_12.md; F88.1).

    python strumenti/mappe_kothon.py ELENCO.json RADAR_DIR GRIB_DIR USCITA [--etichette k12_tessere,tessere_prova] [--km b1_12]

Per ogni scena con almeno un pezzo di Kothon: le Eolie intere, quattro pannelli alla stessa ora e con la stessa scala
di colori in nodi: Kothon 333 m (le tessere unite, più il riquadro vecchio di k12), Phoenician 1 km, ECMWF della corsa,
e il radar come confronto. Frecce sui modelli; sul radar no (il radar misura solo la forza: la sua direzione è di ECMWF).
Dove una tessera non è stata calcolata, Kothon è vuoto e il riquadro lo dice.
"""
import datetime as dt
import glob
import json
import os
import sys
from zoneinfo import ZoneInfo

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402

NODI = 1.943844
RIQ = (38.28, 38.92, 14.18, 15.38)
PASSO = 0.004
ROMA = ZoneInfo("Europe/Rome")


def uv_al_tempo(istanti, quando, lat, lon):
    tempi = sorted(istanti)
    prima = [t for t in tempi if t <= quando]
    dopo = [t for t in tempi if t >= quando]
    if not prima or not dopo:
        return None
    t0, t1 = prima[-1], dopo[0]
    p = 0.0 if t1 == t0 else (quando - t0).total_seconds() / (t1 - t0).total_seconds()
    out = []
    for c in (2, 3):
        a = cr.bilineare(istanti[t0][0], istanti[t0][1], istanti[t0][c], lat, lon)
        b = cr.bilineare(istanti[t1][0], istanti[t1][1], istanti[t1][c], lat, lon)
        out.append(a + p * (b - a))
    return out


def disegna(pannelli, titolo, percorso, nota_k):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from global_land_mask import globe
    lat = np.arange(RIQ[0], RIQ[1], PASSO)
    lon = np.arange(RIQ[2], RIQ[3], PASSO)
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    terra = globe.is_land(LA, LO)
    vals = [np.nanpercentile(p[1], 99) for p in pannelli if p[1] is not None and np.isfinite(p[1]).any()]
    vmax = max(10.0, float(np.ceil(max(vals) / 5) * 5)) if vals else 30.0
    fig, assi = plt.subplots(2, 2, figsize=(14, 8.4), constrained_layout=True)
    for ax, (nome, f, u, v) in zip(assi.ravel(), pannelli):
        ax.set_facecolor("#f2f2f2")
        if f is not None:
            m = ax.pcolormesh(LO, LA, np.where(terra, np.nan, f), cmap="turbo", vmin=0, vmax=vmax, shading="auto")
        ax.contourf(LO, LA, terra.astype(float), levels=[0.5, 1.5], colors=["#cfc8b8"])
        if u is not None:
            s = 7
            uu, vv = np.where(terra, np.nan, u)[::s, ::s], np.where(terra, np.nan, v)[::s, ::s]
            ax.quiver(LO[::s, ::s], LA[::s, ::s], uu, vv, color="k", scale=420, width=0.0018, headwidth=3.5, alpha=0.75)
        ax.set_title(nome, fontsize=12, fontweight="bold")
        ax.set_xlim(RIQ[2], RIQ[3]); ax.set_ylim(RIQ[0], RIQ[1])
        ax.set_aspect(1 / np.cos(np.radians(38.6)))
        ax.tick_params(labelsize=8)
        if nome.startswith("Kothon") and nota_k:
            ax.text(0.01, 0.01, nota_k, transform=ax.transAxes, fontsize=8, va="bottom", bbox=dict(fc="white", ec="none", alpha=0.8))
    cb = fig.colorbar(m, ax=assi, shrink=0.8, pad=0.01)
    cb.set_label("vento a 10 m, nodi")
    fig.suptitle(titolo, fontsize=13)
    fig.savefig(percorso, dpi=110)
    plt.close(fig)


def main():
    a = sys.argv
    elenco, radar_dir, grib_dir, uscita = a[1:5]
    etichette = a[a.index("--etichette") + 1].split(",") if "--etichette" in a else ["k12_tessere", "tessere_prova"]
    km = a[a.index("--km") + 1] if "--km" in a else "b1_12"
    os.makedirs(uscita, exist_ok=True)
    lat = np.arange(RIQ[0], RIQ[1], PASSO)
    lon = np.arange(RIQ[2], RIQ[3], PASSO)
    indice = []
    for sc in json.load(open(elenco)):
        quando = dt.datetime.strptime(sc["ora"], "%Y-%m-%d %H:%M")
        c = sc["corsa"].split()
        corsa = dt.datetime.strptime(c[0] + c[1][:2], "%Y-%m-%d%H")
        nc = corsa.strftime("%Y%m%d_%H")
        pezzi = [p for p in [os.path.join(grib_dir, f"phoenician_k12_{nc}_333m_333m.grb2")] if os.path.exists(p)]
        tessere = []
        for et in etichette:
            for p in sorted(glob.glob(os.path.join(grib_dir, f"phoenician_{et}_{nc}_333m-*_333m.grb2"))):
                pezzi.append(p)
                tessere.append(p.split("_333m-")[1].split("_")[0])
        if not pezzi:
            continue
        try:
            rad = cr.passaggio(radar_dir, quando)
            t = rad["ora"]
        except LookupError:
            rad, t = None, quando
        uk, vk = [], []
        for p in pezzi:
            r = uv_al_tempo(cr.istanti_grib(p), t, lat, lon)
            if r:
                uk.append(r[0]); vk.append(r[1])
        with np.errstate(all="ignore"):
            U, V = np.nanmean(np.stack(uk), 0), np.nanmean(np.stack(vk), 0)
        pann = [("Kothon 333 m", np.hypot(U, V) * NODI, U, V)]
        p1 = os.path.join(grib_dir, f"phoenician_{km}_{nc}_normale_1km.grb2")
        r = uv_al_tempo(cr.istanti_grib(p1), t, lat, lon) if os.path.exists(p1) else None
        pann.append(("Phoenician 1 km", None if r is None else np.hypot(*r) * NODI, *(r or (None, None))))
        ore = (t - corsa).total_seconds() / 3600
        p0 = int(ore // 3 * 3)
        try:
            ris = "0p25" if corsa < dt.datetime(2026, 10, 21) else "0p1"
            r = uv_al_tempo(cr.ecmwf_istanti(corsa, [p0, p0 + 3], ris), t, lat, lon)
            nome_e = f"ECMWF {'0,25°' if ris == '0p25' else '0,1°'} (la corsa da cui parte Phoenician)"
        except Exception as e:  # noqa: BLE001
            print("ECMWF", nc, e); r, nome_e = None, "ECMWF (non disponibile)"
        pann.append((nome_e, None if r is None else np.hypot(*r) * NODI, *(r or (None, None))))
        if rad is not None:
            fr = cr.bilineare(rad["lat"], rad["lon"], rad["ws"], lat, lon) * NODI
            pann.append(("Radar Sentinel-1 (solo forza; confronto)", fr, None, None))
        else:
            pann.append(("Radar: nessun passaggio a quest'ora", None, None, None))
        loc = t.replace(tzinfo=dt.timezone.utc).astimezone(ROMA)
        mancano = sorted({"ovest", "nord", "sud", "est"} - set(tessere))
        nota = ("tessere: " + (", ".join(sorted(set(tessere))) or "nessuna") + (" + riquadro centrale" if os.path.exists(pezzi[0]) and "k12_" in pezzi[0] else "")
                + ("; non calcolate: " + ", ".join(mancano) if mancano else ""))
        titolo = f"Eolie, {loc:%d/%m/%Y ore %H:%M} ora italiana ({t:%H:%M} UTC) · corsa ECMWF {corsa:%d/%m %H}z · stessa scala per tutti"
        nome = t.strftime("%Y%m%d_%H%M") + ".png"
        disegna(pann, titolo, os.path.join(uscita, nome), nota)
        indice.append({"file": nome, "ora_utc": t.strftime("%Y-%m-%d %H:%M"), "corsa": nc, "tessere": sorted(set(tessere)), "nota": nota})
        print(nome, nota, flush=True)
    json.dump(indice, open(os.path.join(uscita, "indice.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
