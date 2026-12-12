"""Un GRIB solo per giorno di Kothon (Giano 12/12: "non hai modo di fonderli?").

Per ogni giorno coperto dalle ultime emissioni di Kothon (palermo-largo, poi palermo-ampio), prende ogni istante
dall'emissione più recente che lo copre e scrive un file con nome fisso nella release prove-grib:
    kothon_golfo_<AAAAMMGG>_333m.grb2  e  kothon_golfo_<AAAAMMGG>_1km.grb2
(ore UTC del giorno; dentro vento, pressione, temperatura, raffica, come i pezzi).

    python kothon_giorno.py CARTELLA_DEI_PEZZI CARTELLA_USCITA
"""
import collections
import datetime as dt
import glob
import os
import re
import sys

import eccodes as ec

ent, usc = sys.argv[1], sys.argv[2]
os.makedirs(usc, exist_ok=True)
NOME = re.compile(r"phoenician_(palermo-largo|palermo-ampio)_(\d{8}_\d{2})_h(\d+)_inv-no_3dom_(333m|1km)\.grb2$")

for ris in ("333m", "1km"):
    # (corsa, inizio, file) dalla più vecchia alla più recente: la più recente sovrascrive
    pezzi = sorted((m.group(2), int(m.group(3)), f) for f in glob.glob(os.path.join(ent, "*.grb2"))
                   if (m := NOME.search(os.path.basename(f))) and m.group(4) == ris)
    giorni = collections.defaultdict(dict)
    for corsa, inizio, f in pezzi:
        with open(f, "rb") as fh:
            while True:
                h = ec.codes_grib_new_from_file(fh)
                if h is None:
                    break
                rif = dt.datetime.strptime(f"{ec.codes_get(h, 'dataDate')}{ec.codes_get(h, 'dataTime'):04d}", "%Y%m%d%H%M")
                t = rif + dt.timedelta(minutes=ec.codes_get(h, "forecastTime"))
                k = (t, ec.codes_get(h, "parameterCategory"), ec.codes_get(h, "parameterNumber"),
                     ec.codes_get(h, "typeOfFirstFixedSurface"), ec.codes_get(h, "level"))
                giorni[t.strftime("%Y%m%d")][k] = ec.codes_get_message(h)
                ec.codes_release(h)
    for g, msgs in sorted(giorni.items()):
        out = os.path.join(usc, f"kothon_golfo_{g}_{ris}.grb2")
        with open(out, "wb") as o:
            for k in sorted(msgs):
                o.write(msgs[k])
        print(out, len({k[0] for k in msgs}), "istanti")
