"""La prova del palermitano del 29/11/2026 (F18, punto 3): la regola di Fable sulle uscite di WRF.

    python palermo_29_11.py CARTELLA_WRFOUT USCITA_PREFISSO

Legge wrfout_d02 (1 km) e, se c'è, wrfout_d03 (333 m), istanti ogni 15 minuti tra le 09:30 e le 12:00 UTC.
Zone (solo celle di mare del modello, tranne Punta Raisi e la Conca d'Oro):
- porto: entro 2 miglia dall'imboccatura del porto di Palermo (38,1285 N 13,3735 E);
- Acqua dei Corsari: entro 1,5 miglia da 38,093 N 13,420 E;
- Mongerbino: entro 2 miglia da 38,110 N 13,528 E;
- Punta Raisi: la cella più vicina a 38,180 N 13,105 E;
- Conca d'Oro: celle di terra sotto 150 m tra 38,04 e 38,16 N, 13,28 e 13,40 E.
Il vento di una zona: direzione dalla media dei vettori, forza come media delle forze; da dove viene, in nodi.

La regola (Fable, F18, scritta prima delle corse). Passa se nella stessa ora, tra le 09:30 e le 12:00, ci sono
tutte e due le cose: davanti al porto vento tra 200° e 300° sotto 10 nodi, per almeno due ore su tre; ad Acqua dei
Corsari vento tra 0° e 80° sopra 12 nodi. Lettura usata qui: gli istanti in cui valgono tutte e due insieme sono
almeno due terzi degli 11 istanti. Si scrive anche ciascuna delle due da sola.
In più: il riparo (nord-est forte a Mongerbino e porto sotto 10 nodi), la differenza aria-mare sulla Conca d'Oro,
la pioggia sulla Conca d'Oro, la rotazione del vento davanti al porto.
"""

import glob
import os
import sys
from datetime import datetime

import numpy as np
from netCDF4 import Dataset

KN = 1.94384
NM = 1852.0
ZONE = {"porto": (38.1285, 13.3735, 2 * NM), "corsari": (38.093, 13.420, 1.5 * NM), "mongerbino": (38.110, 13.528, 2 * NM)}
RAISI = (38.180, 13.105)
CONCA = (38.04, 38.16, 13.28, 13.40)


def distanza(lat, lon, la0, lo0):
    return np.hypot((lat - la0) * 111195.0, (lon - lo0) * 111195.0 * np.cos(np.radians(la0)))


def da_dove(u, v):
    return (np.degrees(np.arctan2(-u, -v)) + 360) % 360


def leggi(percorso):
    istanti = []
    with Dataset(percorso) as nc:
        lat = np.array(nc["XLAT"][0]); lon = np.array(nc["XLONG"][0])
        terra = np.array(nc["LANDMASK"][0]) > 0.5
        hgt = np.array(nc["HGT"][0])
        for k in range(nc["Times"].shape[0]):
            t = datetime.strptime("".join(c.decode() for c in nc["Times"][k]), "%Y-%m-%d_%H:%M:%S")
            istanti.append((t, {n: np.array(nc[n][k]) for n in ("U10", "V10", "T2", "TSK", "RAINNC", "RAINC")}))
    return lat, lon, terra, hgt, istanti


def analizza(cartella, dom):
    files = sorted(glob.glob(os.path.join(cartella, f"wrfout_d0{dom}_*")))
    if not files:
        return None
    lat, lon, terra, hgt, istanti = leggi(files[0])
    for f in files[1:]:
        istanti += leggi(f)[4]
    istanti.sort(key=lambda x: x[0])
    maschere = {z: (~terra) & (distanza(lat, lon, la, lo) <= r) for z, (la, lo, r) in ZONE.items()}
    d_raisi = distanza(lat, lon, *RAISI)
    jr, ir = np.unravel_index(np.argmin(d_raisi), lat.shape)
    raisi_dentro = d_raisi[jr, ir] < 3000
    s, n, w, e = CONCA
    conca = terra & (hgt < 150) & (lat >= s) & (lat <= n) & (lon >= w) & (lon <= e)
    mare_vicino = (~terra) & (distanza(lat, lon, 38.1285, 13.3735) <= 10000)
    righe = []
    for t, c in istanti:
        if not (9 * 60 + 30 <= t.hour * 60 + t.minute <= 12 * 60) or t.day != 29:
            continue
        r = {"ora": t.strftime("%H:%M")}
        for z, m in maschere.items():
            u, v = c["U10"][m], c["V10"][m]
            r[z] = (float(da_dove(u.mean(), v.mean())), float(np.hypot(u, v).mean() * KN), int(m.sum()))
        r["raisi"] = ((float(da_dove(c["U10"][jr, ir], c["V10"][jr, ir])), float(np.hypot(c["U10"][jr, ir], c["V10"][jr, ir]) * KN))
                      if raisi_dentro else (float("nan"), float("nan")))
        r["aria_mare"] = float(c["T2"][conca].mean() - c["TSK"][mare_vicino].mean()) if conca.any() else float("nan")
        r["pioggia"] = float((c["RAINNC"] + c["RAINC"])[conca].mean()) if conca.any() else float("nan")
        righe.append(r)
    return righe, (lat, lon, terra, maschere, istanti)


def regola(righe):
    porto = [200 <= r["porto"][0] <= 300 and r["porto"][1] < 10 for r in righe]
    corsari = [0 <= r["corsari"][0] <= 80 and r["corsari"][1] > 12 for r in righe]
    insieme = [a and b for a, b in zip(porto, corsari)]
    riparo = [0 <= r["mongerbino"][0] <= 80 and r["mongerbino"][1] > 12 and r["porto"][1] < 10 for r in righe]
    n = len(righe)
    return {"istanti": n, "porto": sum(porto), "corsari": sum(corsari), "insieme": sum(insieme), "riparo": sum(riparo),
            "passa": n > 0 and sum(insieme) >= 2 * n / 3}


def tabella(nome, righe):
    out = [f"### {nome}", "",
           "| Ora UTC | Porto (da °, nodi) | Acqua dei Corsari | Mongerbino | Punta Raisi | Conca d'Oro: aria − mare (°C) | Pioggia cumulata sulla Conca (mm) |",
           "|---|---|---|---|---|---|---|"]
    for r in righe:
        out.append(f"| {r['ora']} | {r['porto'][0]:.0f}° {r['porto'][1]:.1f} | {r['corsari'][0]:.0f}° {r['corsari'][1]:.1f} | "
                   f"{r['mongerbino'][0]:.0f}° {r['mongerbino'][1]:.1f} | {r['raisi'][0]:.0f}° {r['raisi'][1]:.1f} | "
                   f"{r['aria_mare']:+.1f} | {r['pioggia']:.1f} |")
    g = regola(righe)
    rot = ((righe[-1]["porto"][0] - righe[0]["porto"][0] + 180) % 360 - 180) if righe else float("nan")
    out += ["", f"- Celle di mare nelle zone: porto {righe[0]['porto'][2]}, Acqua dei Corsari {righe[0]['corsari'][2]}, "
                f"Mongerbino {righe[0]['mongerbino'][2]}." if righe else "",
            f"- Porto da ovest (200-300°) sotto 10 nodi: {g['porto']} istanti su {g['istanti']}.",
            f"- Acqua dei Corsari da nord-est (0-80°) sopra 12 nodi: {g['corsari']} su {g['istanti']}.",
            f"- Tutte e due insieme: {g['insieme']} su {g['istanti']} → **{'PASSA' if g['passa'] else 'NON PASSA'}** "
            f"(servono almeno {int(np.ceil(2 * g['istanti'] / 3))}).",
            f"- Riparo (nord-est sopra 12 nodi a Mongerbino e porto sotto 10 nodi): {g['riparo']} su {g['istanti']}.",
            f"- Rotazione del vento davanti al porto dalle 09:30 alle 12:00: {rot:+.0f}° (+ = a destra).", ""]
    return out, g


def figura(dati, uscita):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, len(dati), figsize=(7.5 * len(dati), 6.5))
    ax = np.atleast_1d(ax)
    for a, (nome, (lat, lon, terra, maschere, istanti)) in zip(ax, dati.items()):
        scelto = min(istanti, key=lambda x: abs((x[0].hour * 60 + x[0].minute) - 630))
        c = scelto[1]
        sp = np.hypot(c["U10"], c["V10"]) * KN
        m = a.pcolormesh(lon, lat, np.where(terra, np.nan, sp), cmap="turbo", vmin=0, vmax=25, shading="auto")
        a.contour(lon, lat, terra.astype(float), levels=[0.5], colors="k", linewidths=0.8)
        st = max(1, lat.shape[1] // 30)
        a.quiver(lon[::st, ::st], lat[::st, ::st], c["U10"][::st, ::st], c["V10"][::st, ::st], scale=300, width=0.002)
        for z, mm in maschere.items():
            a.contour(lon, lat, mm.astype(float), levels=[0.5], colors="w", linewidths=1.2, linestyles="--")
        a.set_title(f"{nome}, 29/11 {scelto[0]:%H:%M} UTC: vento a 10 m sul mare (nodi)", fontsize=10)
        a.set_aspect(1 / np.cos(np.radians(38.1)))
        plt.colorbar(m, ax=a, shrink=0.8)
    plt.tight_layout()
    plt.savefig(uscita, dpi=95)


def main():
    cartella, prefisso = sys.argv[1], sys.argv[2]
    testo = ["# Palermitano, 29/11/2026: la regola di Fable", ""]
    dati = {}
    for dom, nome in ((2, "1 km"), (3, "333 m")):
        ris = analizza(cartella, dom)
        if ris is None:
            continue
        righe, geo = ris
        if not righe:
            continue
        t, g = tabella(nome, righe)
        testo += t
        dati[nome] = geo
    open(prefisso + ".md", "w").write("\n".join(testo) + "\n")
    print("\n".join(testo))
    if dati:
        figura(dati, prefisso + ".png")


if __name__ == "__main__":
    main()
