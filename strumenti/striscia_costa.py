"""La striscia di calma lungo le coste del 333 m, prima e dopo la costa da WorldCover (F18, terza attesa della costa).

    python striscia_costa.py CARTELLA_VECCHIA CARTELLA_NUOVA worldcover_AREA.npz USCITA_DIR [dominio]

Le due cartelle hanno le uscite di WRF della stessa prova (stessa corsa, stessi domini): la vecchia con la
costa di WPS, la nuova con la costa da WorldCover. Dominio di base d03.

Misura, fissata prima dei numeri (6/12, 18:55 UTC):
- vento a 10 m mediato sugli istanti dell'ultima mezz'ora;
- E = celle che erano terra nella vecchia e sono mare nella nuova;
- R = celle di mare in tutte e due, con il centro tra 1 e 3 km dalla costa vera (WorldCover);
- rapporto = mediana della forza in E / mediana della forza in R, nella vecchia e nella nuova;
- la striscia "sparisce dove era terra" se il rapporto nella nuova è almeno 0,8.
Si scrive anche la forza media per fasce di distanza dalla costa vera, sulle celle di mare vero.
"""

import os
import sys
import glob

import numpy as np
from netCDF4 import Dataset
from scipy import ndimage

FASCE = [(0, 333), (333, 667), (667, 1000), (1000, 2000), (2000, 3000), (3000, 6000)]


def leggi(cartella, dominio):
    f = sorted(glob.glob(os.path.join(cartella, f"wrfout_{dominio}_*")))
    if not f:
        sys.exit(f"nessun wrfout_{dominio} in {cartella}")
    u, v, ore = [], [], []
    for p in f:
        with Dataset(p) as d:
            tempi = ["".join(x.astype(str)) for x in d["Times"][:]]
            for k, t in enumerate(tempi):
                u.append(np.array(d["U10"][k])); v.append(np.array(d["V10"][k])); ore.append(t)
            lat = np.array(d["XLAT"][0]); lon = np.array(d["XLONG"][0])
            mask = np.array(d["LANDMASK"][0]); dx = float(d.getncattr("DX"))
    ordine = np.argsort(ore)
    u = np.array(u)[ordine]; v = np.array(v)[ordine]; ore = [ore[i] for i in ordine]
    return u, v, ore, lat, lon, mask, dx


def distanza_costa(wc, lat, lon):
    """Distanza in metri del centro di ogni cella dalla costa vera; positiva in mare, negativa in terra."""
    classe, s0, w0, p = wc["classe"], float(wc["sud"]), float(wc["ovest"]), float(wc["passo"])
    terra = classe != 80
    lat0 = np.radians(s0 + classe.shape[0] * p / 2)
    passi = (p * 111195.0, p * 111195.0 * np.cos(lat0))
    in_mare = ndimage.distance_transform_edt(~terra, sampling=passi)
    in_terra = ndimage.distance_transform_edt(terra, sampling=passi)
    r = np.clip(np.round((lat - s0) / p - 0.5).astype(int), 0, classe.shape[0] - 1)
    c = np.clip(np.round((lon - w0) / p - 0.5).astype(int), 0, classe.shape[1] - 1)
    return np.where(terra[r, c], -in_terra[r, c], in_mare[r, c])


def forza_finale(u, v, ore):
    """Forza media sugli istanti dell'ultima mezz'ora (o sull'ultimo, se è l'unico)."""
    ultimo = ore[-1]
    h, m = int(ultimo[11:13]), int(ultimo[14:16])
    fine = h * 60 + m
    scelti = [k for k, t in enumerate(ore) if t[:10] == ultimo[:10] and fine - (int(t[11:13]) * 60 + int(t[14:16])) <= 30]
    return np.hypot(u[scelti], v[scelti]).mean(axis=0), [ore[k] for k in scelti]


def main():
    vecchia, nuova, npz, uscita = sys.argv[1:5]
    dominio = sys.argv[5] if len(sys.argv) > 5 else "d03"
    os.makedirs(uscita, exist_ok=True)
    wc = np.load(npz)
    uo, vo, oo, lat, lon, m_old, dx = leggi(vecchia, dominio)
    un, vn, on, lat2, lon2, m_new, _ = leggi(nuova, dominio)
    if lat.shape != lat2.shape or np.abs(lat - lat2).max() > 1e-4 or np.abs(lon - lon2).max() > 1e-4:
        sys.exit("le due corse non hanno la stessa griglia")
    so, ist_o = forza_finale(uo, vo, oo)
    sn, ist_n = forza_finale(un, vn, on)
    dist = distanza_costa(wc, lat, lon)
    E = (m_old > 0.5) & (m_new < 0.5)
    R = (m_old < 0.5) & (m_new < 0.5) & (dist >= 1000) & (dist <= 3000)
    righe = [f"# La striscia di calma lungo le coste ({dominio}, {dx:.0f} m)", "",
             f"- Vecchia (costa di WPS): `{os.path.basename(os.path.normpath(vecchia))}`, istanti {', '.join(t[11:16] for t in ist_o)}.",
             f"- Nuova (costa da WorldCover): `{os.path.basename(os.path.normpath(nuova))}`, istanti {', '.join(t[11:16] for t in ist_n)}.",
             f"- E, celle da terra a mare: {int(E.sum())}. R, celle di mare tra 1 e 3 km dalla costa vera: {int(R.sum())}.", ""]
    if E.sum() == 0 or R.sum() == 0:
        righe.append("Niente da confrontare (E o R vuoti).")
    else:
        ro = np.median(so[E]) / np.median(so[R]); rn = np.median(sn[E]) / np.median(sn[R])
        righe += ["| | Mediana in E (m/s) | Mediana in R (m/s) | Rapporto E/R |", "|---|---|---|---|",
                  f"| Vecchia | {np.median(so[E]):.2f} | {np.median(so[R]):.2f} | {ro:.2f} |",
                  f"| Nuova | {np.median(sn[E]):.2f} | {np.median(sn[R]):.2f} | **{rn:.2f}** |", "",
                  f"**Esito, con la soglia fissata prima (rapporto nella nuova almeno 0,8): {'passa' if rn >= 0.8 else 'non passa'}.**", ""]
        # E per distanza dalla costa vera
        righe += ["Celle E per distanza del centro dalla costa vera:", "",
                  "| Distanza | Celle | Vecchia (m/s) | Nuova (m/s) |", "|---|---|---|---|"]
        for a, b in [(-1e9, 0), (0, dx / 2), (dx / 2, 1e9)]:
            s = E & (dist >= a) & (dist < b)
            nome = "centro in terra vera" if b == 0 else (f"mare, entro mezza maglia" if b == dx / 2 else "mare, oltre mezza maglia (terra falsa)")
            if s.sum():
                righe.append(f"| {nome} | {int(s.sum())} | {so[s].mean():.2f} | {sn[s].mean():.2f} |")
    righe += ["", "Forza media sulle celle con il centro in mare vero, per fasce di distanza dalla costa vera:", "",
              "| Fascia | Celle | Vecchia (m/s) | Nuova (m/s) | Celle segnate terra, vecchia | nuova |", "|---|---|---|---|---|---|"]
    for a, b in FASCE:
        s = (dist >= a) & (dist < b)
        if s.sum():
            righe.append(f"| {a}-{b} m | {int(s.sum())} | {so[s].mean():.2f} | {sn[s].mean():.2f} | "
                         f"{int((s & (m_old > 0.5)).sum())} | {int((s & (m_new > 0.5)).sum())} |")
    open(os.path.join(uscita, "striscia.md"), "w").write("\n".join(righe) + "\n")
    print("\n".join(righe))
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 3, figsize=(18, 6))
        kn = 1.94384
        for a, campo, titolo in [(ax[0], so, "costa di WPS"), (ax[1], sn, "costa da WorldCover")]:
            pm = a.pcolormesh(lon, lat, campo * kn, cmap="turbo", vmin=0, vmax=max(5, np.percentile(sn * kn, 99)), shading="auto")
            a.contour(lon, lat, dist, levels=[0], colors="w", linewidths=0.8)
            a.contour(lon, lat, (m_old if campo is so else m_new), levels=[0.5], colors="k", linewidths=0.6)
            a.set_title(f"{titolo}: forza a 10 m (nodi); bianco costa vera, nero costa del modello", fontsize=9)
            plt.colorbar(pm, ax=a, shrink=0.8)
        d = (sn - so) * kn
        pm = ax[2].pcolormesh(lon, lat, d, cmap="RdBu_r", vmin=-8, vmax=8, shading="auto")
        ax[2].contour(lon, lat, dist, levels=[0], colors="k", linewidths=0.8)
        ax[2].contour(lon, lat, E.astype(float), levels=[0.5], colors="m", linewidths=0.6)
        ax[2].set_title("nuova meno vecchia (nodi); magenta le celle passate da terra a mare", fontsize=9)
        plt.colorbar(pm, ax=ax[2], shrink=0.8)
        for a in ax:
            a.set_aspect(1 / np.cos(np.radians(lat.mean())))
        plt.tight_layout(); plt.savefig(os.path.join(uscita, "striscia.png"), dpi=90)
    except Exception as e:
        print(f"figura non fatta: {e}")


if __name__ == "__main__":
    main()
