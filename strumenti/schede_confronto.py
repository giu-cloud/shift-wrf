"""Schede "Confronti" per Giano (F44 punto 3, 7/12/2026): per ogni scena con il radar, il radar e le versioni di
Phoenician affiancati, stessa scala, stesso riquadro (le Eolie), senza numeri.

    python schede_confronto.py ELENCO.json RADAR_DIR GRIB_DIR PREFISSO VERSIONI USCITA

Stessi ingressi di `confronto_radar.py scene`. Scrive USCITA/<scena>.png e USCITA/indice.json
({"prefisso", "versioni", "schede": [{"scena", "file", "ora_radar"}]}). I numeri delle misure A-E si calcolano
prima e a parte (`confronto_radar.py`): le schede non li mostrano, perché l'occhio di Giano sia un giudizio in più.
"""
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402

NODI = 1.943844
RIQUADRO = (38.30, 38.86, 14.25, 15.30)  # sud, nord, ovest, est


def scheda(rad, campi, titolo, percorso):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from global_land_mask import globe
    lat, lon = rad["lat"], rad["lon"]
    s, n, w, e = RIQUADRO
    jj = (lat >= s) & (lat <= n)
    ii = (lon >= w) & (lon <= e)
    LA, LO = np.meshgrid(lat[jj], lon[ii], indexing="ij")
    terra = globe.is_land(LA, LO)
    pannelli = [("Radar (Sentinel-1)", rad["ws"])] + list(campi.items())
    vmax = max(10.0, float(np.nanpercentile(rad["ws"][np.ix_(jj, ii)] * NODI, 98)) * 1.1)
    k = len(pannelli)
    colonne = 2 if k <= 4 else 3
    righe = int(np.ceil(k / colonne))
    fig, assi = plt.subplots(righe, colonne, figsize=(6.2 * colonne, 4.6 * righe), squeeze=False)
    for ax in assi.flat[k:]:
        ax.axis("off")
    for ax, (nome, f) in zip(assi.flat, pannelli):
        x = np.where(terra, np.nan, f[np.ix_(jj, ii)] * NODI)
        m = ax.pcolormesh(LO, LA, x, cmap="turbo", vmin=0, vmax=vmax, shading="nearest")
        ax.contourf(LO, LA, terra.astype(float), levels=[0.5, 1.5], colors=["#d9d4c7"])
        ax.contour(LO, LA, terra.astype(float), levels=[0.5], colors="k", linewidths=0.6)
        ax.set_title(nome, fontsize=12)
        ax.set_aspect(1 / np.cos(np.radians(38.55)))
        ax.set_xlim(w, e)
        ax.set_ylim(s, n)
        ax.tick_params(labelsize=8)
        plt.colorbar(m, ax=ax, label="nodi", shrink=0.85)
    fig.suptitle(titolo, fontsize=13)
    fig.tight_layout()
    fig.savefig(percorso, dpi=110)
    plt.close(fig)


def main():
    elenco, radar_dir, grib_dir, prefisso, versioni, uscita = sys.argv[1:7]
    versioni = versioni.split(",")
    os.makedirs(uscita, exist_ok=True)
    lista = json.load(open(elenco))
    schede = []
    for sc in lista:
        quando = dt.datetime.strptime(sc["ora"], "%Y-%m-%d %H:%M")
        c = sc["corsa"].split()
        corsa = dt.datetime.strptime(c[0] + c[1][:2], "%Y-%m-%d%H")
        nome_corsa = corsa.strftime("%Y%m%d_%H")
        try:
            rad = cr.passaggio(radar_dir, quando)
        except LookupError as e:
            print(e)
            continue
        campi = {}
        for v in versioni:
            p = os.path.join(grib_dir, f"phoenician_{prefisso}_{nome_corsa}_{v}_1km.grb2")
            if os.path.exists(p):
                f = cr.forza_al_tempo(cr.istanti_grib(p), rad["ora"], rad["lat"], rad["lon"])
                if f is not None:
                    campi[f"Phoenician {v}"] = f
        if not campi:
            continue
        nome = rad["ora"].strftime("%Y%m%d_%H%M")
        mu, mv = rad["mu"], rad["mv"]
        fondo = float(np.hypot(np.nanmean(mu), np.nanmean(mv))) * NODI
        verso = float(np.degrees(np.arctan2(-np.nanmean(mu), -np.nanmean(mv))) % 360)
        titolo = (f"{rad['ora']:%d/%m/%Y %H:%M} UTC · vento di fondo (ECMWF) {fondo:.0f} nodi da {verso:.0f}° · "
                  f"Phoenician dalla corsa ECMWF {corsa:%d/%m %H} UTC")
        scheda(rad, campi, titolo, os.path.join(uscita, nome + ".png"))
        schede.append({"scena": nome, "file": nome + ".png", "ora_radar": rad["ora"].strftime("%Y-%m-%d %H:%M"),
                       "vento_di_fondo_nodi": round(fondo), "da_gradi": round(verso),
                       "versioni": list(campi)})
        print("scheda", nome, flush=True)
    json.dump({"prefisso": prefisso, "versioni": versioni, "schede": schede},
              open(os.path.join(uscita, "indice.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
