"""Schede di Kothon per Giano (F58.1, 8/12/2026): per ogni scena di k12, sul riquadro di Kothon, stessa scala:
radar, ECMWF della corsa, Phoenician 1 km normale, Kothon 333 m. Ogni campo alla sua maglia vera (il radar a 0,012°,
ECMWF a 0,25° o 0,1°, il chilometro, i 333 m), così si vede che cosa aggiunge il dettaglio.

    python strumenti/kothon_schede.py ELENCO.json RADAR_DIR GRIB_DIR USCITA [--ecmwf]

Il 3 km di queste corse non è stato conservato: scritto nel titolo. In testa: data e ora, vento di fondo (ECMWF del
prodotto radar, media sul riquadro largo delle Eolie), da quante ore è acceso il 333 m (dal suo primo istante).
indice.json: schede ordinate dalla più ventosa, con il quadrante del vento.
"""
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402

NODI = 1.943844
QUADRANTI = ["N", "NE", "E", "SE", "S", "SO", "O", "NO"]


def nativo(istanti, t, margine):
    """Forza alla maglia propria del campo, all'ora t, ritagliata sul riquadro (s, n, w, e)."""
    glat, glon = istanti[min(istanti)][0], istanti[min(istanti)][1]
    s, n, w, e = margine
    la = np.sort(glat[(glat >= s - 0.3) & (glat <= n + 0.3)])
    lo = np.sort(glon[(glon >= w - 0.3) & (glon <= e + 0.3)])
    if len(la) < 2 or len(lo) < 2:
        return None
    f = cr.forza_al_tempo(istanti, t, la, lo)
    return None if f is None else (la, lo, f)


def disegna(pannelli, riquadro, titolo, percorso, vmax):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from global_land_mask import globe
    s, n, w, e = riquadro
    fig, assi = plt.subplots(2, 2, figsize=(12.4, 10.0), squeeze=False)
    TL, TO = np.meshgrid(np.arange(s, n, 0.002), np.arange(w, e, 0.002), indexing="ij")
    terra = globe.is_land(TL, TO).astype(float)
    for ax, (nome, x) in zip(assi.flat, pannelli):
        if x is None:
            ax.text(0.5, 0.5, f"{nome}\nnon disponibile", ha="center", va="center", transform=ax.transAxes)
            ax.axis("off")
            continue
        la, lo, f = x
        LA, LO = np.meshgrid(la, lo, indexing="ij")
        m = ax.pcolormesh(LO, LA, np.where(globe.is_land(LA, LO), np.nan, f * NODI), cmap="turbo", vmin=0, vmax=vmax,
                          shading="nearest")
        ax.contourf(TO, TL, terra, levels=[0.5, 1.5], colors=["#d9d4c7"])
        ax.contour(TO, TL, terra, levels=[0.5], colors="k", linewidths=0.6)
        ax.set_title(nome, fontsize=12)
        ax.set_aspect(1 / np.cos(np.radians((s + n) / 2)))
        ax.set_xlim(w, e)
        ax.set_ylim(s, n)
        ax.tick_params(labelsize=8)
        plt.colorbar(m, ax=ax, label="nodi", shrink=0.85)
    fig.suptitle(titolo, fontsize=12)
    fig.tight_layout()
    fig.savefig(percorso, dpi=110)
    plt.close(fig)


def main():
    elenco, radar_dir, grib_dir, uscita = sys.argv[1:5]
    con_ecmwf = "--ecmwf" in sys.argv
    os.makedirs(uscita, exist_ok=True)
    schede = []
    for sc in json.load(open(elenco)):
        quando = dt.datetime.strptime(sc["ora"], "%Y-%m-%d %H:%M")
        c = sc["corsa"].split()
        corsa = dt.datetime.strptime(c[0] + c[1][:2], "%Y-%m-%d%H")
        nc = corsa.strftime("%Y%m%d_%H")
        pk = os.path.join(grib_dir, f"phoenician_k12_{nc}_333m_333m.grb2")
        if not os.path.exists(pk):
            continue
        try:
            rad = cr.passaggio(radar_dir, quando)
        except LookupError as e:
            print(e)
            continue
        t = rad["ora"]
        ik = cr.istanti_grib(pk)
        kl, ko = ik[min(ik)][0], ik[min(ik)][1]
        riq = (kl.min() - 0.03, kl.max() + 0.03, ko.min() - 0.03, ko.max() + 0.03)
        acceso = (t - min(ik)).total_seconds() / 3600
        jj = (rad["lat"] >= riq[0]) & (rad["lat"] <= riq[1])
        ii = (rad["lon"] >= riq[2]) & (rad["lon"] <= riq[3])
        pannelli = [("Radar (Sentinel-1)", (rad["lat"][jj], rad["lon"][ii], rad["ws"][np.ix_(jj, ii)]))]
        ec = None
        if con_ecmwf:
            ore = (t - corsa).total_seconds() / 3600
            p0 = int(ore // 3 * 3)
            ris = "0p25" if corsa < dt.datetime(2026, 10, 21) else "0p1"
            try:
                ec = nativo(cr.ecmwf_istanti(corsa, [p0, p0 + 3], ris), t, riq)
            except Exception as e:  # noqa: BLE001
                print(f"ECMWF {nc}: {e}")
            pannelli.append((f"ECMWF della corsa ({ris.replace('0p', '0,')}°)", ec))
        p1 = os.path.join(grib_dir, f"phoenician_b1_12_{nc}_normale_1km.grb2")
        pannelli.append(("Phoenician 1 km", nativo(cr.istanti_grib(p1), t, riq) if os.path.exists(p1) else None))
        pannelli.append(("Kothon 333 m", nativo(ik, t, riq)))
        # vento di fondo: ECMWF del prodotto sul riquadro largo delle Eolie
        s, n, w, e = cr.ZONA_EOLIE
        bj = (rad["lat"] >= s) & (rad["lat"] <= n)
        bi = (rad["lon"] >= w) & (rad["lon"] <= e)
        mu, mv = np.nanmean(rad["mu"][np.ix_(bj, bi)]), np.nanmean(rad["mv"][np.ix_(bj, bi)])
        fondo = float(np.hypot(mu, mv)) * NODI
        da = float(np.degrees(np.arctan2(-mu, -mv)) % 360)
        quad = QUADRANTI[int((da + 22.5) // 45) % 8]
        vmax = max(10.0, float(np.nanpercentile(rad["ws"][np.ix_(jj, ii)] * NODI, 98)) * 1.15)
        nome = t.strftime("%Y%m%d_%H%M")
        titolo = (f"{t:%d/%m/%Y %H:%M} UTC · vento di fondo {fondo:.0f} nodi da {da:.0f}° ({quad}) · "
                  f"Kothon acceso da {acceso:.1f} ore · corsa ECMWF {corsa:%d/%m %H} UTC · il 3 km di queste corse non c'è")
        disegna(pannelli, riq, titolo, os.path.join(uscita, nome + ".png"), vmax)
        schede.append({"scena": nome, "file": nome + ".png", "ora_radar": t.strftime("%Y-%m-%d %H:%M"),
                       "vento_di_fondo_nodi": round(fondo), "da_gradi": round(da), "quadrante": quad,
                       "kothon_acceso_ore": round(acceso, 1),
                       "versioni": ["ECMWF", "Phoenician 1 km", "Kothon 333 m"]})
        print("scheda", nome, round(fondo), quad, flush=True)
    schede.sort(key=lambda x: -x["vento_di_fondo_nodi"])
    json.dump({"prefisso": "k12", "versioni": ["ECMWF", "Phoenician 1 km", "Kothon 333 m"], "schede": schede},
              open(os.path.join(uscita, "indice.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
