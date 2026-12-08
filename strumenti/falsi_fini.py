"""F69 (8/12/2026): sceglie, per ogni scheda già votata, due pannelli in più dello stesso modello fine presi da un altro
giorno (un "lontano" e un "vicino" nel vento di fondo). Scrive il piano; le schede le fa schede_occhio.py con EXTRA=piano.

    python strumenti/falsi_fini.py INDICE_K12 INDICE_VERI GRIB_DIR PIANO.json

Regole (M34):
- modello fine della scheda: Kothon 333 m dove c'è, altrimenti Phoenician 1 km;
- vento di fondo della scena vera: quello del radar (indice.json, titolo della scheda); del candidato: quello del campo
  del modello, con la stessa misura (forza media tra 1,5 e 25 km dalle Eolie e ad almeno 1,5 km da terra; direzione
  del vettore medio nella stessa zona);
- lontano: direzione girata di almeno 60°; vicino: entro 20°; forza entro il 20 % in tutti e due; niente riscalature;
- mai entro 36 ore dalla scena vera, mai la stessa corsa, mai le prime 3 ore di una corsa;
- fra i candidati buoni uno a sorte fissa, preferendo la stessa ora del giorno (entro 4 ore) e un candidato non già usato.
"""
import datetime as dt
import glob
import hashlib
import json
import os
import random
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402

NODI = 1.943844
KOTHON, P1 = "Kothon 333 m", "Phoenician 1 km"


def fondo_campo(glat, glon, u, v, cache):
    if glat[0] > glat[-1]:
        glat, u, v = glat[::-1], u[::-1], v[::-1]
    chiave = (len(glat), len(glon), round(float(glat[0]), 4), round(float(glon[0]), 4))
    if chiave not in cache:
        d_terra, d_isole, terra, _ = cr.distanze(glat, glon)
        cache[chiave] = (d_isole >= 1.5) & (d_isole <= 25) & (d_terra >= 1.5) & ~terra
    zona = cache[chiave] & np.isfinite(u) & np.isfinite(v)
    if zona.sum() < 50:
        return None
    forza = float(np.mean(np.hypot(u[zona], v[zona])))
    mu, mv = float(np.mean(u[zona])), float(np.mean(v[zona]))
    return forza * NODI, float(np.degrees(np.arctan2(-mu, -mv)) % 360), (float(glat.min()), float(glat.max()),
                                                                          float(glon.min()), float(glon.max()))


def candidati(grib_dir):
    file_p1 = sorted(glob.glob(os.path.join(grib_dir, "phoenician_b1_12_*_normale_1km.grb2")) +
                     glob.glob(os.path.join(grib_dir, "phoenician_veri_*_normale_1km.grb2")) +
                     glob.glob(os.path.join(grib_dir, "phoenician_quotidiana_*_1km.grb2")))
    file_k = sorted(glob.glob(os.path.join(grib_dir, "phoenician_k12_*_333m_333m.grb2")))
    cache, uscita = {}, []
    for modello, elenco in ((P1, file_p1), (KOTHON, file_k)):
        for f in elenco:
            ist = cr.istanti_grib(f)
            if not ist:
                continue
            inizio = min(ist)
            for t, (glat, glon, u, v) in sorted(ist.items()):
                if (t - inizio).total_seconds() < 3 * 3600:
                    continue
                r = fondo_campo(np.asarray(glat), np.asarray(glon), u, v, cache)
                if r is None:
                    continue
                uscita.append({"modello": modello, "file": os.path.basename(f), "t": t, "nodi": r[0], "da": r[1], "estensione": r[2]})
            print(modello, os.path.basename(f), len(ist), "uscite", flush=True)
    return uscita


def angolo(a, b):
    return abs((a - b + 180) % 360 - 180)


def main():
    ind_k, ind_v, grib_dir, piano = sys.argv[1:5]
    cand = candidati(grib_dir)
    usati, righe = set(), []
    for serie, percorso in (("k12", ind_k), ("veri_cinque", ind_v)):
        for sc in json.load(open(percorso))["schede"]:
            fine = KOTHON if KOTHON in sc["lettere"].values() else P1
            t = dt.datetime.strptime(sc["ora_radar"], "%Y-%m-%d %H:%M")
            nodi, da = sc["vento_di_fondo_nodi"], sc["da_gradi"]
            riga = {"serie": serie, "scena": sc["scena"], "fine": fine, "fondo_radar_nodi": nodi, "da_radar": da}
            buoni = [c for c in cand if c["modello"] == fine and abs((c["t"] - t).total_seconds()) > 36 * 3600
                     and 0.8 * nodi <= c["nodi"] <= 1.2 * nodi]
            # stessa corsa: per le scene di sviluppo il nome del file porta la corsa; i veri hanno la loro corsa nel nome
            buoni = [c for c in buoni if t.strftime("%Y%m%d") not in c["file"] and
                     (t - dt.timedelta(days=1)).strftime("%Y%m%d") not in c["file"]]
            rng = random.Random(int(hashlib.sha256(f"falsi/{serie}/{sc['scena']}".encode()).hexdigest(), 16))
            for tipo, ok in (("lontano", lambda c: angolo(c["da"], da) >= 60), ("vicino", lambda c: angolo(c["da"], da) <= 20)):
                tutti = [c for c in buoni if ok(c)]
                riga[f"n_{tipo}"] = len(tutti)
                riga[f"giorni_{tipo}"] = len({c["t"].date() for c in tutti})
                if not tutti:
                    riga[tipo] = None
                    continue
                def peso(c):
                    ora = angolo(c["t"].hour * 15 + c["t"].minute / 4, t.hour * 15 + t.minute / 4) <= 60  # entro 4 ore
                    return ((c["file"], c["t"]) in usati, not ora)
                migliori = min(peso(c) for c in tutti)
                scelta = rng.choice(sorted([c for c in tutti if peso(c) == migliori], key=lambda c: (c["file"], c["t"])))
                usati.add((scelta["file"], scelta["t"]))
                riga[tipo] = {"file": scelta["file"], "t": scelta["t"].strftime("%Y-%m-%d %H:%M"), "nodi": round(scelta["nodi"], 1),
                              "da": round(scelta["da"]), "scarto_gradi": round(angolo(scelta["da"], da))}
            righe.append(riga)
            print(serie, sc["scena"], fine, "lontano", riga["n_lontano"], "vicino", riga["n_vicino"], flush=True)
    conto = {"schede": len(righe), "con_lontano": sum(r["lontano"] is not None for r in righe),
             "con_vicino": sum(r["vicino"] is not None for r in righe),
             "con_almeno_uno": sum(r["lontano"] is not None or r["vicino"] is not None for r in righe),
             "candidati": {m: sum(c["modello"] == m for c in cand) for m in (P1, KOTHON)}}
    json.dump({"conto": conto, "righe": righe}, open(piano, "w"), indent=1, ensure_ascii=False)
    print(json.dumps(conto, ensure_ascii=False))


if __name__ == "__main__":
    main()
