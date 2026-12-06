"""Scrive namelist.wps e namelist.input di un'area dai suoi modelli.

    python namelist.py wps   AREA INIZIO FINE MAX_DOM GEOG [RIS]      > namelist.wps
    python namelist.py input AREA INIZIO FINE ORE MAX_DOM LIVELLI_MET > namelist.input

INIZIO e FINE nella forma AAAA-MM-GG_HH. FINE è l'ultima ora dei bordi (per real),
ORE la durata della corsa di WRF. Solo libreria standard: gira anche nel contenitore.
"""

import datetime as dt
import os
import sys


def leggi(area, nome):
    with open(os.path.join(area, nome + ".modello")) as f:
        return f.read()


def ora(s):
    return dt.datetime.strptime(s, "%Y-%m-%d_%H")


def main():
    tipo, area = sys.argv[1], sys.argv[2]
    t0, t1 = ora(sys.argv[3]), ora(sys.argv[4])
    if tipo == "wps":
        max_dom, geog = int(sys.argv[5]), sys.argv[6]
        ris = sys.argv[7] if len(sys.argv) > 7 else "default"
        tabella = os.path.join(os.path.dirname(os.path.abspath(area)), "comune", "geogrid") + "/"
        testo = leggi(area, "namelist.wps")
        tutti0 = ", ".join([f"'{t0:%Y-%m-%d_%H:%M:%S}'"] * 3)
        tutti1 = ", ".join([f"'{t1:%Y-%m-%d_%H:%M:%S}'"] * 3)
        testo = (testo.replace("{MAX_DOM}", str(max_dom)).replace("{INIZIO_TUTTI}", tutti0)
                 .replace("{FINE_TUTTI}", tutti1).replace("{GEOG}", geog)
                 .replace("{RIS}", ris).replace("{TABELLA_GEOGRID}", tabella))
    elif tipo == "input":
        ore, max_dom, livelli = int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
        fine_corsa = t0 + dt.timedelta(hours=ore)
        testo = leggi(area, "namelist.input")
        sost = {"{ORE}": ore, "{MAX_DOM}": max_dom, "{LIVELLI_MET}": livelli,
                "{A0}": t0.year, "{M0}": f"{t0.month:02d}", "{G0}": f"{t0.day:02d}", "{H0}": f"{t0.hour:02d}",
                # la fine scritta è quella dei bordi (serve a real); la durata di WRF la dà run_hours
                "{A1}": t1.year, "{M1}": f"{t1.month:02d}", "{G1}": f"{t1.day:02d}", "{H1}": f"{t1.hour:02d}"}
        for k, v in sost.items():
            testo = testo.replace(k, str(v))
        if fine_corsa > t1:
            sys.exit(f"la corsa finisce dopo i bordi ({fine_corsa} > {t1})")
    else:
        sys.exit(__doc__)
    sys.stdout.write(testo)


if __name__ == "__main__":
    main()
