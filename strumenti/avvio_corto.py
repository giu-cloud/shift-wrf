"""F75.2 (8/12/2026): il 333 m acceso 2 ore prima del radar vale quanto acceso 5 ore prima?
Tessera nord, scena 20260218_12, radar del 19/2/2026 05:03. Per ogni isola: rapporto di scia con l'avvio lungo e con quello
corto (stessi riquadri delle ombre del rapporto di scia); e la differenza media della forza sul mare della tessera.

    python strumenti/avvio_corto.py RADAR_DIR LUNGO.grb2 CORTO.grb2 USCITA.md
Esiti (F75.2): vale se ogni rapporto entro 0,03 e differenza media sotto 0,5 m/s; non vale se un rapporto oltre 0,06 o la
differenza media oltre 1 m/s; in mezzo altrimenti.
"""
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402
import eventi_ombre as eo  # noqa: E402
from scia_rapporto import rapporto  # noqa: E402


def main():
    radar_dir, lungo, corto, uscita = sys.argv[1:5]
    rad = cr.passaggio(radar_dir, dt.datetime(2026, 2, 19, 5, 3))
    lat, lon, t = rad["lat"], rad["lon"], rad["ora"]
    fl = cr.forza_al_tempo(cr.istanti_grib(lungo), t, lat, lon)
    fc = cr.forza_al_tempo(cr.istanti_grib(corto), t, lat, lon)
    d_terra, _, _, _ = cr.distanze(lat, lon)
    mare = (d_terra >= 1.5) & np.isfinite(fl) & np.isfinite(fc)
    diff = float(np.mean(np.abs(fl[mare] - fc[mare])))
    diff_seg = float(np.mean(fc[mare] - fl[mare]))
    box, _ = eo.riquadri(lat, lon, rad)
    righe, scarti = [], []
    for nome, (tipo, b) in box.items():
        if tipo != "ombra":
            continue
        # la tessera copre solo pezzi dei riquadri: si confrontano i due avvii sulle stesse celle dentro la tessera
        b = {k: b[k] & mare for k in ("scia", "sx", "dx")}
        rl, rc, rr = rapporto(fl, b), rapporto(fc, b), rapporto(rad["ws"], b)
        if rl and rc:
            d = abs(rc["rapporto"] - rl["rapporto"])
            scarti.append(d)
            righe.append(f"| {nome} | {rl['rapporto']:.3f} | {rc['rapporto']:.3f} | {d:.3f} | "
                         + (f"{rr['rapporto']:.3f}" if rr else "–") + " |")
    if not scarti:
        esito = "nessuna isola valutabile"
    elif max(scarti) <= 0.03 and diff < 0.5:
        esito = "l'avvio corto vale"
    elif max(scarti) > 0.06 or diff > 1.0:
        esito = "non vale"
    else:
        esito = "in mezzo"
    md = ["# Avvio corto (F75.2): tessera nord, 19/2/2026 05:03", "",
          f"Ora del radar {t:%Y-%m-%d %H:%M}. Celle di mare confrontate: {int(mare.sum())}.", "",
          f"- **Differenza media della forza** (valore assoluto): **{diff:.2f} m/s** (con il segno, corto meno lungo: {diff_seg:+.2f})",
          f"- **Scarto massimo del rapporto di scia:** {max(scarti) if scarti else float('nan'):.3f} su {len(scarti)} isole", "",
          "Riquadri delle ombre tagliati alla tessera (stesse celle per i due avvii; almeno 5 celle per parte).", "", "| isola | rapporto, avvio lungo | rapporto, avvio corto | scarto | radar (stesse celle) |", "|---|---|---|---|---|", *righe, "",
          f"**Esito: {esito}.**"]
    os.makedirs(os.path.dirname(uscita) or ".", exist_ok=True)
    open(uscita, "w").write("\n".join(md) + "\n")
    json.dump({"diff_media": diff, "scarti": scarti, "esito": esito}, open(uscita.replace(".md", ".json"), "w"))
    print("\n".join(md))


if __name__ == "__main__":
    main()
