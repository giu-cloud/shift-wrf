"""Domanda di Giano (8/12/2026, 19:57): in certe schede le scie dei modelli stanno da tutt'altra parte rispetto al radar.
È un modello sbagliato o un vento giusto arrivato in un'ora diversa? Per ogni scheda della prima serie e ogni modello
vero: la somiglianza col radar (misura A, correlazione dei campi lisciati sul mare del riquadro) con il modello preso
all'ora del radar e spostato da -4 a +4 ore; l'ora migliore; la direzione del vento di fondo del modello.

    python strumenti/sfasamento_schede.py INDICE_K12 INDICE_VERI RADAR_COSTA RADAR_NOSTRO GRIB_DIR USCITA.md
"""
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402
from schede_occhio import EOLIE, ritaglio  # noqa: E402

NODI = 1.943844
SPOSTAMENTI = range(-4, 5)
CORSE = {"k12": None, "veri_cinque": {"20261104": "20261104_00", "20261105": "20261104_00", "20261128": "20261128_00",
                                      "20261129": "20261128_00", "20261205": "20261205_00"}}


def corsa_k12(scena_t, elenco):
    for sc in elenco:
        q = dt.datetime.strptime(sc["ora"], "%Y-%m-%d %H:%M")
        if abs((q - scena_t).total_seconds()) < 3600:
            c = sc["corsa"].split()
            return dt.datetime.strptime(c[0] + c[1][:2], "%Y-%m-%d%H")
    return None


def direzione(ist, t, riq):
    tempi = sorted(ist)
    v = min(tempi, key=lambda x: abs((x - t).total_seconds()))
    glat, glon, u, vv = ist[v]
    s, n, w, e = riq
    jj = (glat >= s) & (glat <= n)
    ii = (glon >= w) & (glon <= e)
    uu, vv2 = u[np.ix_(jj, ii)], vv[np.ix_(jj, ii)]
    if not np.isfinite(uu).any():
        return None
    mu, mv = np.nanmean(uu), np.nanmean(vv2)
    return float(np.degrees(np.arctan2(-mu, -mv)) % 360), float(np.nanmean(np.hypot(uu, vv2)) * NODI)


def main():
    ind_k, ind_v, rad_costa, rad_nostro, grib, uscita = sys.argv[1:7]
    elenco_k12 = json.load(open("k12.json"))
    from global_land_mask import globe
    righe = ["| Scena | Modello | A all'ora del radar | A migliore | ora migliore | vento del modello (da, nodi) |",
             "|---|---|---|---|---|---|"]
    riassunto = []
    for serie, percorso, rdir in (("k12", ind_k, rad_costa), ("veri_cinque", ind_v, rad_nostro)):
        for sc in json.load(open(percorso))["schede"]:
            t = dt.datetime.strptime(sc["ora_radar"], "%Y-%m-%d %H:%M")
            rad = cr.passaggio(rdir, t)
            t = rad["ora"]
            if serie == "k12":
                corsa = corsa_k12(t, elenco_k12)
            else:
                corsa = dt.datetime.strptime(CORSE[serie][t.strftime("%Y%m%d")], "%Y%m%d_%H")
            nc = corsa.strftime("%Y%m%d_%H")
            nomi = set(sc["lettere"].values())
            kl = None
            if "Kothon 333 m" in nomi:
                ik = cr.istanti_grib(os.path.join(grib, f"phoenician_k12_{nc}_333m_333m.grb2"))
                kl, ko = ik[min(ik)][0], ik[min(ik)][1]
                riq = (kl.min(), kl.max(), ko.min(), ko.max())
            else:
                riq = EOLIE
            rl, ro, rw = ritaglio(rad["lat"], rad["lon"], rad["ws"], riq)
            s, n, w, e = riq
            LA, LO = np.meshgrid(rl, ro, indexing="ij")
            zona = (LA >= s) & (LA <= n) & (LO >= w) & (LO <= e) & ~globe.is_land(LA, LO)
            ore = (t - corsa).total_seconds() / 3600
            p0 = int(ore // 3 * 3)
            sorgenti = {}
            for nm in nomi:
                try:
                    if nm == "Kothon 333 m":
                        sorgenti[nm] = ik
                    elif nm == "Phoenician 1 km":
                        f = (f"phoenician_b1_12_{nc}_normale_1km.grb2" if serie == "k12" else f"phoenician_veri_{nc}_normale_1km.grb2")
                        sorgenti[nm] = cr.istanti_grib(os.path.join(grib, f))
                    elif nm == "Phoenician 3 km":
                        sorgenti[nm] = cr.istanti_grib(os.path.join(grib, f"phoenician_veri_{nc}_normale_3km.grb2"))
                    elif nm == "ICON-2I":
                        sorgenti[nm] = cr.istanti_grib(os.path.join(grib, f"icon-2i_{corsa:%Y%m%d%H}.grb2"))
                    elif nm.startswith("ECMWF"):
                        ris = "0p25" if corsa < dt.datetime(2026, 10, 21) else "0p1"
                        sorgenti[nm] = cr.ecmwf_istanti(corsa, [p for p in range(max(0, p0 - 6), p0 + 10, 3)], ris)
                except Exception as ex:  # noqa: BLE001
                    print(sc["scena"], nm, ex, flush=True)
            for nm, ist in sorted(sorgenti.items()):
                a = {}
                for k in SPOSTAMENTI:
                    f = cr.forza_al_tempo(ist, t + dt.timedelta(hours=k), rl, ro)
                    a[k] = None if f is None else cr.misura_a(f, rw, zona)
                ok = {k: v for k, v in a.items() if v is not None}
                if 0 not in ok:
                    continue
                kb = max(ok, key=ok.get)
                d = direzione(ist, t, riq)
                righe.append(f"| {sc['ora_radar']} | {nm} | {ok[0]:+.2f} | {ok[kb]:+.2f} | {kb:+d} h | "
                             + ("–" if d is None else f"{d[0]:.0f}°, {d[1]:.0f}") + " |")
                riassunto.append({"scena": sc["ora_radar"], "modello": nm, "a0": ok[0], "a_migliore": ok[kb], "ore": kb,
                                  "curva": {str(k): (None if v is None else round(v, 3)) for k, v in a.items()},
                                  "da": None if d is None else round(d[0]), "nodi": None if d is None else round(d[1])})
                print(sc["ora_radar"], nm, round(ok[0], 2), round(ok[kb], 2), kb, flush=True)
            righe.append(f"| {sc['ora_radar']} | *radar: vento di fondo {sc['vento_di_fondo_nodi']} nodi; direzione dal modello del prodotto, {sc['da_gradi']}°* | | | | |")
    open(uscita, "w").write("\n".join(righe) + "\n")
    json.dump(riassunto, open(uscita.replace(".md", ".json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
