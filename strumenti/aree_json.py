"""I riquadri delle aree di Phoenician, per la pagina di stato.

    python aree_json.py CARTELLA_AREE USCITA.json

Legge aree/<nome>/namelist.wps.modello (Mercatore) e scrive, per ogni area e dominio, maglia, punti e
riquadro lat/lon dei punti di massa. Stessa geometria di WPS: riferimento al centro del dominio 1,
i domini annidati partono dall'angolo indicato da i/j_parent_start.
"""
import json
import math
import os
import re
import sys

R = 6370000.0


def leggi_namelist(percorso):
    testo = open(percorso).read()
    valori = {}
    for chiave in ("parent_grid_ratio", "i_parent_start", "j_parent_start", "e_we", "e_sn", "dx",
                   "ref_lat", "ref_lon", "truelat1", "map_proj", "max_dom"):
        m = re.search(rf"^\s*{chiave}\s*=\s*([^\n/]*)", testo, re.M | re.I)
        if m:
            voci = [v.strip().strip("'\"") for v in m.group(1).split(",") if v.strip()]
            valori[chiave] = voci
    return valori


def domini(v):
    if v.get("map_proj", ["mercator"])[0].lower() != "mercator":
        return []
    lat0, lon0 = float(v["ref_lat"][0]), float(v["ref_lon"][0])
    c = math.cos(math.radians(float(v["truelat1"][0])))
    y_di = lambda la: R * c * math.log(math.tan(math.pi / 4 + math.radians(la) / 2))
    la_di = lambda y: math.degrees(2 * math.atan(math.exp(y / (R * c))) - math.pi / 2)
    n = len(v["e_we"])
    dx = float(v["dx"][0])
    x0 = -(int(v["e_we"][0]) - 1) / 2 * dx
    y0 = y_di(lat0) - (int(v["e_sn"][0]) - 1) / 2 * dx
    d = dx
    out = []
    for k in range(n):
        if k > 0:
            x0 += (int(v["i_parent_start"][k]) - 1) * d
            y0 += (int(v["j_parent_start"][k]) - 1) * d
            d = d / int(v["parent_grid_ratio"][k])
        nx, ny = int(v["e_we"][k]) - 1, int(v["e_sn"][k]) - 1
        ovest = lon0 + math.degrees((x0 + 0.5 * d) / (R * c))
        est = lon0 + math.degrees((x0 + (nx - 0.5) * d) / (R * c))
        sud, nord = la_di(y0 + 0.5 * d), la_di(y0 + (ny - 0.5) * d)
        km2 = (nx * d / 1000) * (ny * d / 1000)
        out.append({"dominio": k + 1, "maglia_m": round(d), "punti": [nx, ny], "km2": round(km2),
                    "sud": round(sud, 4), "nord": round(nord, 4), "ovest": round(ovest, 4), "est": round(est, 4)})
    return out


def main():
    cartella, uscita = sys.argv[1:3]
    aree = {}
    for nome in sorted(os.listdir(cartella)):
        p = os.path.join(cartella, nome, "namelist.wps.modello")
        if os.path.exists(p):
            dd = domini(leggi_namelist(p))
            if dd:
                aree[nome] = dd
    json.dump(aree, open(uscita, "w"), ensure_ascii=False, indent=1)
    for nome, dd in aree.items():
        print(nome, [(x["maglia_m"], x["punti"], x["km2"]) for x in dd])


if __name__ == "__main__":
    main()
