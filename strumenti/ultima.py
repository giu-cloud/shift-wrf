"""F78 (9/12/2026): ultima.json, l'indice dell'ultima previsione quotidiana intera delle Eolie, per Shift.

    python strumenti/ultima.py ELENCO_ASSET.json CARTELLA_GRIB USCITA.json

ELENCO_ASSET.json: gli asset della release prove-grib (nome, browser_download_url, size, updated_at).
Si prende la corsa più recente che ha tutti e sei i pezzi, 1 km e 3 km; i GRIB di quella corsa devono essere già in
CARTELLA_GRIB (il flusso li scarica) per leggere ore e domini. Il formato è scritto in posta/da_modello.md (M42).
"""
import datetime as dt
import json
import os
import re
import sys

import eccodes as ec

# l'area si sceglie con ULTIMA_AREA (di serie eolie → ultima.json; tirreno-sud-palermo → ultima_tirreno-sud-palermo.json, 9/12)
AREA = os.environ.get("ULTIMA_AREA", "eolie")
NOME = re.compile(r"^phoenician_" + re.escape(AREA) + r"_(\d{8}_\d{2})_h(\d+)_inv-no_2dom_(1km|3km)\.grb2$")
PEZZI = 6


def leggi(path):
    """Ore valide e dominio (estremi e passo) di un GRIB di Phoenician."""
    ore, dom = set(), None
    with open(path, "rb") as f:
        while True:
            h = ec.codes_grib_new_from_file(f)
            if h is None:
                break
            try:
                d, t = ec.codes_get(h, "validityDate"), ec.codes_get(h, "validityTime")
                ore.add(dt.datetime.strptime(f"{d}{t:04d}", "%Y%m%d%H%M"))
                if dom is None:
                    g = {k: ec.codes_get(h, k) for k in ("latitudeOfFirstGridPointInDegrees", "latitudeOfLastGridPointInDegrees",
                                                         "longitudeOfFirstGridPointInDegrees", "longitudeOfLastGridPointInDegrees",
                                                         "iDirectionIncrementInDegrees", "jDirectionIncrementInDegrees", "Ni", "Nj")}
                    dom = {"sud": round(min(g["latitudeOfFirstGridPointInDegrees"], g["latitudeOfLastGridPointInDegrees"]), 4),
                           "nord": round(max(g["latitudeOfFirstGridPointInDegrees"], g["latitudeOfLastGridPointInDegrees"]), 4),
                           "ovest": round(g["longitudeOfFirstGridPointInDegrees"], 4),
                           "est": round(g["longitudeOfLastGridPointInDegrees"], 4),
                           "passo_lat": g["jDirectionIncrementInDegrees"], "passo_lon": g["iDirectionIncrementInDegrees"],
                           "ni": g["Ni"], "nj": g["Nj"]}
            finally:
                ec.codes_release(h)
    return sorted(ore), dom


def iso(t):
    return t.strftime("%Y-%m-%dT%H:%MZ")


def main():
    elenco, cartella, uscita = sys.argv[1:4]
    asset = {a["name"]: a for a in json.load(open(elenco))}
    corse = {}
    for nome in asset:
        m = NOME.match(nome)
        if m:
            corse.setdefault(m.group(1), {}).setdefault(int(m.group(2)), {})[m.group(3)] = asset[nome]
    intere = sorted(c for c, p in corse.items() if len(p) >= PEZZI and all(len(v) == 2 for v in p.values()))
    if not intere:
        sys.exit("nessuna corsa intera")
    corsa = intere[-1]
    pezzi = []
    domini = {}
    for inizio in sorted(corse[corsa]):
        voce = {"inizio": inizio}
        for ris in ("1km", "3km"):
            a = corse[corsa][inizio][ris]
            ore, dom = leggi(os.path.join(cartella, a["name"]))
            domini.setdefault(ris, dom)
            voce[ris] = {"url": a["browser_download_url"], "byte": a["size"], "da": iso(ore[0]), "a": iso(ore[-1]), "ore": len(ore)}
        voce["da"], voce["a"] = voce["1km"]["da"], voce["1km"]["a"]
        pezzi.append(voce)
    # all'ora in cui due pezzi si toccano vale il pezzo dopo (il più fresco), come sulla pagina e in caso_modelli
    for i, p in enumerate(pezzi):
        p["vale_da"] = p["da"] if i == 0 else (dt.datetime.strptime(p["da"], "%Y-%m-%dT%H:%MZ")).strftime("%Y-%m-%dT%H:%MZ")
        p["vale_fino_a"] = p["a"] if i == len(pezzi) - 1 else \
            iso(dt.datetime.strptime(pezzi[i + 1]["da"], "%Y-%m-%dT%H:%MZ") - dt.timedelta(hours=1))
    c = dt.datetime.strptime(corsa, "%Y%m%d_%H")
    out = {
        "modello": "Phoenician", "versione": "0", "verificata": False, "area": AREA,
        "corsa": iso(c), "corsa_id": corsa, "fonte_bordo": "ECMWF IFS 0.1 deg (open data)",
        "aggiornato": iso(dt.datetime.utcnow()),
        "copre": {"da": pezzi[0]["da"], "a": pezzi[-1]["a"]},
        "domini": domini,
        "campi": "vento a 10 m (u, v), raffica, pressione al livello del mare, pioggia, temperatura a 2 m (come nei GRIB)",
        "cuciture": "dove due pezzi si toccano vale il pezzo dopo (vale_da / vale_fino_a); nessuna sfumatura",
        "pezzi": pezzi,
        "corse_intere_recenti": intere[-3:],
    }
    json.dump(out, open(uscita, "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("corsa_id", "copre", "domini")}, indent=1))


if __name__ == "__main__":
    main()
