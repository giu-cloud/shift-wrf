"""Ritaglia il pacchetto dei dati fissi di WPS (geog_high_res_mandatory) sul Tirreno.

    python dati_fissi.py ARCHIVIO.tar.gz USCITA [SUD NORD OVEST EST]

Due passate sull'archivio: prima i file "index" di ogni insieme di dati, poi solo i
tasselli che toccano il riquadro (più un grado di margine). Gli insiemi fatti di un
solo tassello si tengono interi.
"""

import os
import re
import sys
import tarfile

RIQUADRO = (34.0, 46.0, 6.0, 20.5)


def leggi_index(testo):
    d = {}
    for riga in testo.splitlines():
        if "=" in riga:
            k, v = riga.split("=", 1)
            d[k.strip().lower()] = v.strip().strip('"')
    return d


def tasselli_utili(idx, sud, nord, ovest, est):
    if idx.get("projection", "regular_ll") != "regular_ll":
        return None  # non so ritagliare: tengo tutto
    dx, dy = float(idx["dx"]), float(idx["dy"])
    kx, ky = float(idx.get("known_x", 1)), float(idx.get("known_y", 1))
    klat, klon = float(idx["known_lat"]), float(idx["known_lon"])
    tx, ty = int(idx["tile_x"]), int(idx["tile_y"])

    def i_di(lon):
        return int((lon - klon) / dx + kx)

    def j_di(lat):
        return int((lat - klat) / dy + ky)

    return (i_di(ovest), i_di(est), j_di(sud), j_di(nord), tx, ty)


def main():
    archivio, uscita = sys.argv[1], sys.argv[2]
    sud, nord, ovest, est = map(float, sys.argv[3:7]) if len(sys.argv) >= 7 else RIQUADRO
    sud, nord, ovest, est = sud - 1, nord + 1, ovest - 1, est + 1
    os.makedirs(uscita, exist_ok=True)
    # 1. gli index
    indici = {}
    with tarfile.open(archivio, "r:gz") as tf:
        for m in tf:
            if m.isfile() and os.path.basename(m.name) == "index":
                indici[os.path.dirname(m.name)] = leggi_index(tf.extractfile(m).read().decode("latin-1"))
    print(f"insiemi di dati: {len(indici)}")
    limiti = {d: tasselli_utili(i, sud, nord, ovest, est) for d, i in indici.items()}
    tassello = re.compile(r"^(\d{5,6})-(\d{5,6})\.(\d{5,6})-(\d{5,6})$")
    # 2. i tasselli
    tenuti = scartati = 0
    peso = 0
    with tarfile.open(archivio, "r:gz") as tf:
        for m in tf:
            if not m.isfile():
                continue
            cartella, nome = os.path.dirname(m.name), os.path.basename(m.name)
            tieni = True
            g = tassello.match(nome)
            lim = limiti.get(cartella)
            if g and lim:
                x0, x1, y0, y1 = map(int, g.groups())
                i0, i1, j0, j1, tx, ty = lim
                # longitudine: i tasselli possono avvolgere il globo
                larghezza = round(360.0 / float(indici[cartella]["dx"]))
                def interseca_x(a, b):
                    for s in (0, larghezza, -larghezza):
                        if a + s <= i1 and b + s >= i0:
                            return True
                    return False
                tieni = interseca_x(x0, x1) and y0 <= j1 and y1 >= j0
            if tieni:
                tf.extract(m, uscita)
                tenuti += 1
                peso += m.size
            else:
                scartati += 1
    print(f"tasselli tenuti {tenuti}, scartati {scartati}, peso {peso / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
