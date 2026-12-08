"""Schede per l'occhio di Giano, rifatte (F65, 8/12/2026).

    python strumenti/schede_occhio.py SERIE ELENCO.json RADAR_DIR GRIB_DIR USCITA

SERIE = k12 (riquadro di Kothon: ECMWF della corsa, Phoenician 1 km, Kothon 333 m) oppure veri_cinque (riquadro delle
Eolie: ECMWF della corsa 0,1°, Phoenician 3 km, Phoenician 1 km, la versione 0 vera).

Regole di F65:
1. si mostra solo se il radar ha un dato valido in almeno il 60 % (soglia di Giano, 8/12 16:13) del mare dentro il riquadro e il fondo (media del
   radar tra 1,5 e 25 km dalle Eolie, come nel conto degli eventi) è di almeno 4 m/s; le altre vanno nell'elenco "non giudicabili a occhio" col motivo;
2. stesso riquadro, stessa scala di colori, stessa legenda per tutti i pannelli; ogni campo alla sua maglia vera;
3. il radar è il primo pannello, più grande, con data, ora e direzione del vento di fondo;
5. i modelli hanno una lettera (A, B, C) in ordine a caso per scheda (fisso: dipende solo da serie e scena); i nomi sono
   in indice.json e la pagina li scopre dopo il voto.
"""
import datetime as dt
import hashlib
import itertools
import json
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402

NODI = 1.943844
EOLIE = (38.30, 38.86, 14.25, 15.30)
SOGLIA = 0.30  # F66.1 (Giano, 8/12 16:47): radar su almeno il 30 % del mare del riquadro; le non valutabili le segna lui


def ritaglio(la, lo, f, riq):
    s, n, w, e = riq
    jj = (la >= s - 0.02) & (la <= n + 0.02)
    ii = (lo >= w - 0.02) & (lo <= e + 0.02)
    return la[jj], lo[ii], f[np.ix_(jj, ii)]


def nativo(istanti, t, riq):
    glat, glon = istanti[min(istanti)][0], istanti[min(istanti)][1]
    s, n, w, e = riq
    la = np.sort(glat[(glat >= s - 0.3) & (glat <= n + 0.3)])
    lo = np.sort(glon[(glon >= w - 0.3) & (glon <= e + 0.3)])
    if len(la) < 2 or len(lo) < 2:
        return None
    f = cr.forza_al_tempo(istanti, t, la, lo)
    return None if f is None else (la, lo, f)  # non ritagliato: ECMWF a 0,25° ha poche celle nel riquadro; i limiti li fa il disegno


def copertura(rad, riq):
    from global_land_mask import globe
    rl, ro, rw = ritaglio(rad["lat"], rad["lon"], rad["ws"], riq)
    s, n, w, e = riq
    LA, LO = np.meshgrid(rl, ro, indexing="ij")
    mare = (LA >= s) & (LA <= n) & (LO >= w) & (LO <= e) & ~globe.is_land(LA, LO)
    return float(np.isfinite(rw[mare]).mean()) if mare.any() else 0.0


def disegna(radar, modelli, riq, titolo, percorso, vmax):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from global_land_mask import globe
    s, n, w, e = riq
    k = len(modelli)
    # il radar in alto, grande; i modelli sotto, tre per riga, tutti della stessa misura
    righe = (k + 2) // 3
    fig = plt.figure(figsize=(15, 8 + 4.6 * righe))
    gs = fig.add_gridspec(1 + righe, 6, height_ratios=[2.2] + [1] * righe)
    assi = [fig.add_subplot(gs[0, 1:5])] + [fig.add_subplot(gs[1 + i // 3, 2 * (i % 3):2 * (i % 3) + 2]) for i in range(k)]
    TL, TO = np.meshgrid(np.arange(s, n, 0.002), np.arange(w, e, 0.002), indexing="ij")
    terra = globe.is_land(TL, TO).astype(float)
    m = None
    for ax, (nome, x) in zip(assi, [("Radar (Sentinel-1)", radar)] + modelli):
        if x is None:
            ax.text(0.5, 0.5, f"{nome}: non disponibile", ha="center", va="center", transform=ax.transAxes)
            ax.axis("off")
            continue
        la, lo, f = x
        LA, LO = np.meshgrid(la, lo, indexing="ij")
        m = ax.pcolormesh(LO, LA, np.where(globe.is_land(LA, LO), np.nan, f * NODI), cmap="turbo", vmin=0, vmax=vmax,
                          shading="nearest")
        ax.contourf(TO, TL, terra, levels=[0.5, 1.5], colors=["#d9d4c7"])
        ax.contour(TO, TL, terra, levels=[0.5], colors="k", linewidths=0.6)
        ax.set_title(nome, fontsize=15 if ax is assi[0] else 13, fontweight="bold")
        ax.set_aspect(1 / np.cos(np.radians((s + n) / 2)))
        ax.set_xlim(w, e)
        ax.set_ylim(s, n)
        ax.tick_params(labelsize=7)
    if m is not None:
        fig.colorbar(m, ax=assi, orientation="horizontal", fraction=0.04, pad=0.06, label="vento, nodi (stessa scala per tutti)")
    fig.suptitle(titolo, fontsize=13)
    fig.savefig(percorso, dpi=100, bbox_inches="tight")
    plt.close(fig)


def main():
    serie, elenco, radar_dir, grib_dir, uscita = sys.argv[1:6]
    os.makedirs(uscita, exist_ok=True)
    # F69: EXTRA = piano di falsi_fini.py (pannelli in più dello stesso modello fine, presi da un altro giorno);
    # NOME_SERIE = il nome della serie per le lettere a sorte; i nomi dei modelli vanno in chiave.json, non in indice.json
    extra = {}
    if os.environ.get("EXTRA"):
        for r in json.load(open(os.environ["EXTRA"]))["righe"]:
            if r["serie"] == serie:
                extra[r["scena"]] = r
    nome_serie = os.environ.get("NOME_SERIE", serie)
    chiave = {}
    from global_land_mask import globe
    schede, scartate = [], []
    n_scheda = 0
    for sc in json.load(open(elenco)):
        quando = dt.datetime.strptime(sc["ora"], "%Y-%m-%d %H:%M")
        c = sc["corsa"].split()
        corsa = dt.datetime.strptime(c[0] + c[1][:2], "%Y-%m-%d%H")
        nc = corsa.strftime("%Y%m%d_%H")
        try:
            rad = cr.passaggio(radar_dir, quando)
        except LookupError as e:
            scartate.append({"scena": sc["ora"], "motivo": "nessun passaggio del radar"})
            print(e)
            continue
        t = rad["ora"]
        ris = "0p25" if corsa < dt.datetime(2026, 10, 21) else "0p1"
        ore = (t - corsa).total_seconds() / 3600
        p0 = int(ore // 3 * 3)
        if serie == "k12":
            pk = os.path.join(grib_dir, f"phoenician_k12_{nc}_333m_333m.grb2")
            if not os.path.exists(pk):
                continue
            ik = cr.istanti_grib(pk)
            kl, ko = ik[min(ik)][0], ik[min(ik)][1]
            riq = (kl.min(), kl.max(), ko.min(), ko.max())
            if copertura(rad, riq) < SOGLIA:  # F66.2: senza radar nel riquadro di Kothon, scheda sul chilometro
                riq = EOLIE
                campi = {"Phoenician 1 km": lambda: nativo(cr.istanti_grib(os.path.join(grib_dir, f"phoenician_b1_12_{nc}_normale_1km.grb2")), t, riq)}
            else:
              campi = {"Kothon 333 m": lambda: nativo(ik, t, riq),
                       "Phoenician 1 km": lambda: nativo(cr.istanti_grib(os.path.join(grib_dir, f"phoenician_b1_12_{nc}_normale_1km.grb2")), t, riq)}
        else:
            riq = EOLIE
            campi = {d: (lambda d=d: nativo(cr.istanti_grib(os.path.join(grib_dir, f"phoenician_veri_{nc}_normale_{d[-4:].replace(' ', '')}.grb2")), t, riq))
                     for d in ("Phoenician 1 km", "Phoenician 3 km")}
        campi[f"ECMWF della corsa ({ris.replace('0p', '0,')}°)"] = lambda: nativo(cr.ecmwf_istanti(corsa, [p0, p0 + 3], ris), t, riq)
        pi = os.path.join(grib_dir, f"icon-2i_{corsa:%Y%m%d%H}.grb2")
        if os.path.exists(pi):  # F65.9: ICON-2I dove l'archivio di shift-grib ha la stessa corsa
            campi["ICON-2I"] = lambda: nativo(cr.istanti_grib(pi), t, riq)
        # copertura e fondo del radar nel riquadro
        rl, ro, rw = ritaglio(rad["lat"], rad["lon"], rad["ws"], riq)
        s, n, w, e = riq
        dentro = (rl[:, None] >= s) & (rl[:, None] <= n) & (ro[None, :] >= w) & (ro[None, :] <= e)
        LA, LO = np.meshgrid(rl, ro, indexing="ij")
        mare = dentro & ~globe.is_land(LA, LO)
        cop = float(np.isfinite(rw[mare]).mean()) if mare.any() else 0.0
        # vento di fondo della scena, come nel conto degli eventi: radar tra 1,5 e 25 km dalle Eolie
        d_terra, d_isole, _, _ = cr.distanze(rad["lat"], rad["lon"])
        zona = (d_isole >= 1.5) & (d_isole <= 25) & (d_terra >= 1.5) & np.isfinite(rad["ws"])
        fondo = float(np.mean(rad["ws"][zona])) if zona.sum() > 50 else 0.0
        mu, mv = np.nanmean(rad["mu"]), np.nanmean(rad["mv"])
        da = float(np.degrees(np.arctan2(-mu, -mv)) % 360)
        nome = t.strftime("%Y%m%d_%H%M")
        if extra:
            if nome not in extra:
                continue
            r = extra[nome]
            if not (r.get("lontano") or r.get("vicino")):  # F69.1: senza nessun pannello in più la scheda resta fuori
                continue
            for tipo in ("lontano", "vicino"):
                if r.get(tipo):
                    fx, tx = os.path.join(grib_dir, r[tipo]["file"]), dt.datetime.strptime(r[tipo]["t"], "%Y-%m-%d %H:%M")
                    campi[f"{r['fine']} · falso {tipo} ({tx:%d/%m/%Y %H:%M})"] = (lambda fx=fx, tx=tx: nativo(cr.istanti_grib(fx), tx, riq))
        if cop < SOGLIA or fondo < 4.0:
            motivo = []
            if cop < SOGLIA:
                motivo.append(f"radar parziale ({cop:.0%} del mare)")
            if fondo < 4.0:
                motivo.append(f"poco vento ({fondo * NODI:.0f} nodi di fondo)")
            scartate.append({"scena": t.strftime("%Y-%m-%d %H:%M"), "motivo": ", ".join(motivo)})
            print("non giudicabile", nome, motivo, flush=True)
            continue
        # ordine delle lettere: a caso ma bilanciato (ogni modello passa per tutte le lettere lungo la serie), così
        # nessuna lettera diventa "il solito modello"
        nomi = sorted(campi)
        random.Random(int(hashlib.sha256(f"{nome_serie}/{nome}".encode()).hexdigest(), 16)).shuffle(nomi)
        r = n_scheda % len(nomi)  # rotazione: lungo la serie ogni modello cambia lettera a ogni scheda
        nomi = nomi[r:] + nomi[:r]
        n_scheda += 1
        lettere = {chr(65 + i): nm for i, nm in enumerate(nomi)}
        modelli = []
        for L, nm in lettere.items():
            try:
                modelli.append((f"Modello {L}", campi[nm]()))
            except Exception as ex:  # noqa: BLE001
                print(nm, ex)
                modelli.append((f"Modello {L}", None))
        vmax = max(10.0, float(np.nanpercentile(rw[mare] * NODI, 98)) * 1.15)
        titolo = (f"{t:%d/%m/%Y %H:%M} UTC ({(t + dt.timedelta(hours=1)):%H:%M} ora italiana) · vento di fondo "
                  f"{fondo * NODI:.0f} nodi da {da:.0f}°")
        radar_r = ritaglio(rad["lat"], rad["lon"], rad["ws"], riq)
        disegna(radar_r, modelli, riq, titolo, os.path.join(uscita, nome + ".png"), vmax)
        if os.environ.get("PANNELLI"):  # i campi dei pannelli (solo dati aperti), per rifare la scheda con un pannello in più
            pan = {"riq": np.array(riq), "vmax": vmax, "titolo": titolo, "r_la": radar_r[0], "r_lo": radar_r[1], "r_f": radar_r[2]}
            for L, nm in lettere.items():
                x = dict(modelli)[f"Modello {L}"]
                if x is not None:
                    pan[f"{nm}|la"], pan[f"{nm}|lo"], pan[f"{nm}|f"] = x
            np.savez_compressed(os.path.join(uscita, nome + "_pannelli.npz"), **pan)
        if extra:
            chiave[nome] = lettere
            lettere = {L: "" for L in lettere}
        schede.append({"scena": nome, "file": nome + ".png", "ora_radar": t.strftime("%Y-%m-%d %H:%M"),
                       "vento_di_fondo_nodi": round(fondo * NODI), "da_gradi": round(da), "copertura": round(cop, 2),
                       "lettere": lettere})
        print("scheda", nome, f"{cop:.0%}", round(fondo * NODI), flush=True)
    schede.sort(key=lambda x: (-x["vento_di_fondo_nodi"], -x["copertura"]))
    json.dump({"serie": nome_serie, "schede": schede, "non_giudicabili": scartate, **({"coperte": True} if extra else {})},
              open(os.path.join(uscita, "indice.json"), "w"), indent=1, ensure_ascii=False)
    if extra:
        json.dump(chiave, open(os.path.join(uscita, "chiave.json"), "w"), indent=1, ensure_ascii=False)
    print(f"{serie}: {len(schede)} schede giudicabili, {len(scartate)} no")


if __name__ == "__main__":
    main()
