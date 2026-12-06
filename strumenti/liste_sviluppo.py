"""Le liste di sviluppo di Phoenician (F18, programma di precisione di Fable, sezione 2).

    python liste_sviluppo.py scene_plus.json uscita.json > liste.md

- Popolazione: passaggi pieni e ventosi fuori dalla cassaforte, senza le 6 del passo A.
- Le 40: sorteggio stratificato per classe di L e quadrante. Quota di ogni cella proporzionale alla
  sua popolazione, almeno 1 per ogni cella non vuota, il resto al massimo resto (a parità la prima cella
  in ordine di classe 1-4 e quadrante N, E, S, O). Dentro ogni cella si sorteggia senza ripetizione.
- Le 12, dentro le 40: 3 per classe; dentro la classe prima un quadrante diverso per volta, in ordine
  sorteggiato, poi il resto.
- Un solo generatore random.Random(20261206), celle in ordine di classe e quadrante, scene in ordine di ora.
"""
import json
import math
import random
import sys

SEME = 20261206
CLASSI, QUADRANTI = "1234", "NESO"


def main():
    d = json.load(open(sys.argv[1]))
    passo_a = {s["ora"] for s in d["passo_A"]}
    pool = [s for s in d["tutte_piene"] if not s["cassaforte"] and s["ventosa"] and s["ora"] not in passo_a]
    celle = {(c, q): sorted([s for s in pool if s["classe"] == c and s["quadrante"] == q], key=lambda s: s["ora"])
             for c in CLASSI for q in QUADRANTI}
    celle = {k: v for k, v in celle.items() if v}
    n = 40
    quota = {k: n * len(v) / len(pool) for k, v in celle.items()}
    alloc = {k: max(1, math.floor(x)) for k, x in quota.items()}
    ordine = sorted(celle, key=lambda k: (-(quota[k] - math.floor(quota[k])), CLASSI.index(k[0]), QUADRANTI.index(k[1])))
    i = 0
    while sum(alloc.values()) < n:
        k = ordine[i % len(ordine)]
        if alloc[k] < len(celle[k]):
            alloc[k] += 1
        i += 1
    rng = random.Random(SEME)
    quaranta = []
    for k in sorted(celle, key=lambda k: (CLASSI.index(k[0]), QUADRANTI.index(k[1]))):
        quaranta += rng.sample(celle[k], alloc[k])
    quaranta.sort(key=lambda s: s["ora"])
    dodici = []
    for c in CLASSI:
        della = sorted([s for s in quaranta if s["classe"] == c], key=lambda s: s["ora"])
        quad = sorted({s["quadrante"] for s in della}, key=QUADRANTI.index)
        rng.shuffle(quad)
        scelte = []
        for q in quad:
            if len(scelte) == 3:
                break
            scelte.append(rng.choice([s for s in della if s["quadrante"] == q]))
        resto = [s for s in della if s not in scelte]
        scelte += rng.sample(resto, 3 - len(scelte))
        dodici += scelte
    dodici.sort(key=lambda s: s["ora"])
    json.dump({"seme": SEME, "popolazione": len(pool), "quote": {f"{k[0]}{k[1]}": v for k, v in alloc.items()},
               "quaranta": quaranta, "dodici": dodici}, open(sys.argv[2], "w"), indent=1)

    def tab(lista, segna=()):
        r = ["| Ora (UTC) | ECMWF 10 m (m/s) | da | Quadr. | L (m) | Classe | Corsa ECMWF | Nelle 12 |",
             "|---|---|---|---|---|---|---|---|"]
        for s in lista:
            L = "neutra" if s["L"] is None or s["L"] > 1e5 else f"{s['L']:,.0f}".replace(",", ".")
            r.append(f"| {s['ora']} | {s['ecmwf_vento']:.1f}".replace(".", ",", 1) +
                     f" | {s['ecmwf_dir']}° | {s['quadrante']} | {L} | {s['classe']} | {s['corsa'].split(' +')[0]} | "
                     f"{'sì' if s['ora'] in segna else ''} |")
        return r
    print(f"Popolazione: {len(pool)} passaggi pieni e ventosi fuori dalla cassaforte, senza il passo A.")
    print("Quote per cella (classe e quadrante): " + ", ".join(f"{k[0]}{k[1]} {v}/{len(celle[k])}" for k, v in
                                                               sorted(alloc.items(), key=lambda x: (CLASSI.index(x[0][0]), QUADRANTI.index(x[0][1])))) + ".")
    print()
    print("\n".join(tab(quaranta, {s["ora"] for s in dodici})))


if __name__ == "__main__":
    main()
