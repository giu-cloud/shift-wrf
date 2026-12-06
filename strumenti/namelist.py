"""Scrive namelist.wps e namelist.input di un'area dai suoi modelli.

    python namelist.py wps   AREA INIZIO FINE MAX_DOM GEOG [RIS] [--tardi D:ORE]      > namelist.wps
    python namelist.py input AREA INIZIO FINE ORE MAX_DOM LIVELLI_MET [--tardi D:ORE] > namelist.input

INIZIO e FINE nella forma AAAA-MM-GG_HH. FINE è l'ultima ora dei bordi (per real),
ORE la durata della corsa di WRF.

--tardi D:ORE fa partire il dominio D (e quelli dentro di lui) ORE ore dopo gli altri:
metgrid gli prepara i campi a quell'ora, real ne fa il wrfinput a quell'ora, e WRF lo
accende allora, leggendo dal wrfinput solo i campi fissi se l'area ha fine_input_stream = 2.

Segnaposto dei modelli (le liste hanno tante voci quante colonne ha la riga e_we):
  wps:   {MAX_DOM} {INIZIO_TUTTI} {INIZIO_DOMINI} {FINE_TUTTI} {GEOG} {RIS} {TABELLA_GEOGRID}
  input: {ORE} {MAX_DOM} {LIVELLI_MET}, le date {A0} {M0} {G0} {H0} {A1} {M1} {G1} {H1}
         e le liste per dominio {A0L} {M0L} {G0L} {H0L} {A1L} {M1L} {G1L} {H1L}
Solo libreria standard: gira anche nel contenitore.
"""

import datetime as dt
import os
import re
import sys


def leggi(area, nome):
    with open(os.path.join(area, nome + ".modello")) as f:
        return f.read()


def ora(s):
    return dt.datetime.strptime(s, "%Y-%m-%d_%H")


def colonne(testo):
    riga = re.search(r"^\s*e_we\s*=\s*(.*)$", testo, re.M).group(1)
    return len([x for x in riga.split(",") if x.strip()])


def inizi(t0, n, tardi):
    """Inizio di ogni dominio: quelli da D in poi partono ORE ore dopo."""
    if not tardi:
        return [t0] * n
    d, ore = tardi
    return [t0 + dt.timedelta(hours=ore) if k + 1 >= d else t0 for k in range(n)]


def main():
    argomenti = sys.argv[1:]
    tardi = None
    if "--tardi" in argomenti:
        k = argomenti.index("--tardi")
        d, ore = argomenti[k + 1].split(":")
        tardi = (int(d), int(ore))
        del argomenti[k:k + 2]
    tipo, area = argomenti[0], argomenti[1]
    t0, t1 = ora(argomenti[2]), ora(argomenti[3])
    if tipo == "wps":
        max_dom, geog = int(argomenti[4]), argomenti[5]
        ris = argomenti[6] if len(argomenti) > 6 else "default"
        tabella = os.path.join(os.path.dirname(os.path.abspath(area)), "comune", "geogrid") + "/"
        testo = leggi(area, "namelist.wps")
        n = colonne(testo)
        if tardi and tardi[0] > max_dom:
            tardi = None
        lista = lambda tt: ", ".join(f"'{t:%Y-%m-%d_%H:%M:%S}'" for t in tt)
        testo = (testo.replace("{MAX_DOM}", str(max_dom)).replace("{INIZIO_TUTTI}", lista([t0] * n))
                 .replace("{INIZIO_DOMINI}", lista(inizi(t0, n, tardi)))
                 .replace("{FINE_TUTTI}", lista([t1] * n)).replace("{GEOG}", geog)
                 .replace("{RIS}", ris).replace("{TABELLA_GEOGRID}", tabella))
    elif tipo == "input":
        ore, max_dom, livelli = int(argomenti[4]), int(argomenti[5]), int(argomenti[6])
        fine_corsa = t0 + dt.timedelta(hours=ore)
        testo = leggi(area, "namelist.input")
        n = colonne(testo)
        if tardi and tardi[0] > max_dom:
            tardi = None
        tt0 = inizi(t0, n, tardi)
        if tardi and tt0[-1] >= fine_corsa:
            sys.exit(f"il dominio {tardi[0]} partirebbe alla fine della corsa o dopo")
        lista = lambda vv: ", ".join(str(v) for v in vv)
        sost = {"{ORE}": ore, "{MAX_DOM}": max_dom, "{LIVELLI_MET}": livelli,
                "{A0L}": lista(t.year for t in tt0), "{M0L}": lista(f"{t.month:02d}" for t in tt0),
                "{G0L}": lista(f"{t.day:02d}" for t in tt0), "{H0L}": lista(f"{t.hour:02d}" for t in tt0),
                "{A1L}": lista([t1.year] * n), "{M1L}": lista([f"{t1.month:02d}"] * n),
                "{G1L}": lista([f"{t1.day:02d}"] * n), "{H1L}": lista([f"{t1.hour:02d}"] * n),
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
