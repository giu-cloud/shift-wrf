"""F75.1 (8/12/2026): quali coppie scena-tessera di k12 lanciare. Si lancia solo dove il radar copre almeno il 30 %
del mare della tessera e il vento di fondo della scena è di almeno 4 m/s (come nelle schede). Ordine: più copertura prima.

    python strumenti/filtro_tessere.py K12.json RADAR_DIR GRIB_TESSERE_DIR USCITA.json
"""
import datetime as dt
import glob
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402


def main():
    elenco, radar_dir, gdir, uscita = sys.argv[1:5]
    from global_land_mask import globe
    tessere = {}
    for f in sorted(glob.glob(os.path.join(gdir, "*_333m-*_333m.grb2"))):
        nome = re.search(r"333m-([a-z]+)_333m", f).group(1)
        ist = cr.istanti_grib(f)
        la, lo = ist[min(ist)][0], ist[min(ist)][1]
        tessere[nome] = (float(la.min()), float(la.max()), float(lo.min()), float(lo.max()))
    print("tessere", tessere)
    righe = []
    for sc in json.load(open(elenco)):
        t = dt.datetime.strptime(sc["ora"], "%Y-%m-%d %H:%M")
        c = sc["corsa"].split()
        corsa = dt.datetime.strptime(c[0] + c[1][:2], "%Y-%m-%d%H").strftime("%Y%m%d_%H")
        try:
            rad = cr.passaggio(radar_dir, t)
        except LookupError:
            righe.append({"scena": sc["ora"], "corsa": corsa, "motivo": "nessun radar"})
            continue
        d_terra, d_isole, _, _ = cr.distanze(rad["lat"], rad["lon"])
        zona = (d_isole >= 1.5) & (d_isole <= 25) & (d_terra >= 1.5) & np.isfinite(rad["ws"])
        fondo = float(np.mean(rad["ws"][zona])) if zona.sum() > 50 else 0.0
        LA, LO = np.meshgrid(rad["lat"], rad["lon"], indexing="ij")
        mare = ~globe.is_land(LA, LO)
        for nome, (s, n, w, e) in tessere.items():
            dentro = mare & (LA >= s) & (LA <= n) & (LO >= w) & (LO <= e)
            cop = float(np.isfinite(rad["ws"][dentro]).mean()) if dentro.any() else 0.0
            righe.append({"scena": sc["ora"], "corsa": corsa, "tessera": nome, "copertura": round(cop, 2),
                          "fondo_ms": round(fondo, 1), "va": bool(cop >= 0.30 and fondo >= 4.0)})
            print(sc["ora"], corsa, nome, f"{cop:.0%}", round(fondo, 1), flush=True)
    righe.sort(key=lambda r: (not r.get("va", False), -r.get("copertura", 0)))
    json.dump(righe, open(uscita, "w"), indent=1, ensure_ascii=False)
    print("vanno:", [(r["corsa"], r["tessera"], r["copertura"]) for r in righe if r.get("va")])


if __name__ == "__main__":
    main()
