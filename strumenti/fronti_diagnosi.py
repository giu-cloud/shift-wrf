"""Il tempo dei fronti: diagnosi senza corse nuove (F54.2, 7/12/2026).

    python strumenti/fronti_diagnosi.py CARTELLA_GRIB USCITA

Per le scene della guardia che pesano (B1: 20251120_12, 20260120_00, 20260218_12; passo A: 20250112_00), versione
normale, file a 1 km (il 3 km di queste corse non è stato conservato: lo si scrive), oltre 30 km da terra:

1. la curva ogni ora da corsa + 9 a + 18 della differenza vettoriale media tra Phoenician e la previsione di ECMWF da
   cui parte (interpolata nel tempo tra i passi di 3 ore, come fanno i bordi di WRF), e contro l'analisi di ECMWF dove
   c'è (+12, +18): cresce piano o salta?
2. l'errore della previsione di ECMWF stessa contro la sua analisi a +12 e +18: il fronte era difficile per tutti?
3. lo sfasamento: Phoenician a + 18 contro la previsione di ECMWF a + 12, + 15, + 18, + 21, + 24: a quale ora
   somiglia di più? Ritardo = ora migliore − 18 (positivo: Phoenician è in ritardo su ECMWF). E Phoenician a + 15,
   + 16, + 17, + 18 contro l'analisi delle + 18: se un'ora prima va meglio, Phoenician è in anticipo. (Il ritardo
   contro il vero si misura col radar, misura E, nel confronto di b1_12.)
"""
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import deriva_pezzi as dp  # noqa: E402
import confronto_radar as cr  # noqa: E402
import passo_a_lettura as pl  # noqa: E402

SCENE = {"20251120_12": "b1_12", "20260120_00": "b1_12", "20260218_12": "b1_12", "20250112_00": "giro1"}


def main():
    cartella, uscita = sys.argv[1], sys.argv[2]
    os.makedirs(uscita, exist_ok=True)
    risultati = {}
    md = ["# Il tempo dei fronti: diagnosi (F54.2)", "",
          "Oltre 30 km da terra, versione normale a 1 km (il 3 km di queste corse non c'è). m/s, differenza vettoriale media.", ""]
    for scena, pref in SCENE.items():
        corsa = dt.datetime.strptime(scena, "%Y%m%d_%H")
        f = os.path.join(cartella, f"phoenician_{pref}_{scena}_normale_1km.grb2")
        if not os.path.exists(f):
            md.append(f"## {scena}: manca il file")
            continue
        ist = cr.istanti_grib(f)
        cache = {}

        def fc(passo):
            if passo not in cache:
                cache[passo] = dp.vento_ecmwf(corsa, passo)
            return cache[passo]

        T18 = corsa + dt.timedelta(hours=18)
        glat, glon, _, _ = ist[T18]
        LA, LO = np.meshgrid(glat, glon, indexing="ij")
        m = dp.largo(LA, LO)

        def su(campo_ec, k):
            return dp.interpola(campo_ec[0], campo_ec[1], campo_ec[k], LA, LO)

        def ec_t(ore):  # previsione ECMWF all'ora corsa+ore, lineare tra i passi di 3 ore
            a = (ore // 3) * 3
            b = a if ore % 3 == 0 else a + 3
            p = 0 if a == b else (ore - a) / 3
            ua, va = su(fc(a), 2), su(fc(a), 3)
            if a == b:
                return ua, va
            ub, vb = su(fc(b), 2), su(fc(b), 3)
            return ua + p * (ub - ua), va + p * (vb - va)

        def ph(ore):
            t = corsa + dt.timedelta(hours=ore)
            g = ist[t]
            return g[2], g[3]

        def dv(a, b):
            return float(np.hypot(a[0] - b[0], a[1] - b[1])[m].mean())

        an = {}
        for o in (12, 18):
            A = pl.analisi(corsa + dt.timedelta(hours=o))
            an[o] = (su(A, 2), su(A, 3))
        curva = []
        for o in range(9, 19):
            r = {"ore": o, "vento_phoenician": float(np.hypot(*ph(o))[m].mean()), "contro_ecmwf_prev": dv(ph(o), ec_t(o))}
            if o in an:
                r["contro_analisi"] = dv(ph(o), an[o])
                r["ecmwf_contro_analisi"] = dv(ec_t(o), an[o])
                r["vento_analisi"] = float(np.hypot(*an[o])[m].mean())
            curva.append(r)
        sfas = {str(o): dv(ph(18), ec_t(o)) for o in (12, 15, 18, 21, 24)}
        migliore = min(sfas, key=sfas.get)
        anticipo = {str(o): dv(ph(o), an[18]) for o in (15, 16, 17, 18)}
        risultati[scena] = {"curva": curva, "ph18_contro_ecmwf": sfas, "ritardo_ore": int(migliore) - 18,
                            "ph_contro_analisi18": anticipo, "punti": int(m.sum())}
        md += [f"## {scena} ({int(m.sum())} punti)", "",
               "| ora | vento Phoenician | Phoenician − ECMWF previsione | Phoenician − analisi | ECMWF previsione − analisi | vento analisi |",
               "|---|---|---|---|---|---|"]
        for r in curva:
            md.append(f"| +{r['ore']} | {r['vento_phoenician']:.1f} | {r['contro_ecmwf_prev']:.2f} | "
                      f"{r.get('contro_analisi', float('nan')):.2f} | {r.get('ecmwf_contro_analisi', float('nan')):.2f} | "
                      f"{r.get('vento_analisi', float('nan')):.1f} |")
        md += ["", "Phoenician a + 18 contro la previsione di ECMWF alle ore: "
               + ", ".join(f"+{k} {v:.2f}" for k, v in sfas.items())
               + f" → somiglia di più a + {migliore} (ritardo {int(migliore) - 18:+d} ore).",
               "Phoenician alle ore contro l'analisi delle + 18: " + ", ".join(f"+{k} {v:.2f}" for k, v in anticipo.items()), ""]
        print(json.dumps(risultati[scena]), flush=True)
    json.dump(risultati, open(os.path.join(uscita, "fronti.json"), "w"), indent=1)
    testo = "\n".join(md) + "\n"
    open(os.path.join(uscita, "fronti.md"), "w").write(testo)
    print(testo)


if __name__ == "__main__":
    main()
