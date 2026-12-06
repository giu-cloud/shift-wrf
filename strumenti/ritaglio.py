"""Ritaglia campi GRIB2 su griglia regolare lat/lon a un riquadro.

Uso:
    python ritaglio.py ENTRATA.grib2 USCITA.grib2 SUD NORD OVEST EST

Ogni messaggio viene decodificato, ritagliato e riscritto con lo stesso
tipo di compressione e lo stesso numero di bit. Il riquadro si allarga
ai punti di griglia che lo contengono. I valori ricodificati possono
differire dagli originali entro la precisione della compressione.
"""

import sys

import numpy as np
import eccodes as ec


def _longitudini(lon1, dlon, ni):
    lons = lon1 + dlon * np.arange(ni)
    return ((lons + 180.0) % 360.0) - 180.0


def ritaglia_messaggio(gid, sud, nord, ovest, est):
    """Restituisce un nuovo messaggio ritagliato (o None se fuori area)."""
    if ec.codes_get(gid, "gridType") != "regular_ll":
        raise ValueError("griglia non regolare lat/lon")
    ni = ec.codes_get(gid, "Ni")
    nj = ec.codes_get(gid, "Nj")
    lat1 = ec.codes_get(gid, "latitudeOfFirstGridPointInDegrees")
    lon1 = ec.codes_get(gid, "longitudeOfFirstGridPointInDegrees")
    dlat = ec.codes_get(gid, "jDirectionIncrementInDegrees")
    dlon = ec.codes_get(gid, "iDirectionIncrementInDegrees")
    j_positivo = ec.codes_get(gid, "jScansPositively")
    if ec.codes_get(gid, "iScansNegatively") or not ec.codes_get(gid, "jPointsAreConsecutive") == 0:
        raise ValueError("ordine dei punti non previsto")

    lats = lat1 + (dlat if j_positivo else -dlat) * np.arange(nj)
    lons = _longitudini(lon1, dlon, ni)

    # piccola tolleranza, poi allargo di un punto per contenere il riquadro
    eps = 1e-6
    righe = np.where((lats >= sud - dlat + eps) & (lats <= nord + dlat - eps))[0]
    colonne = np.where((lons >= ovest - dlon + eps) & (lons <= est + dlon - eps))[0]
    if righe.size == 0 or colonne.size == 0:
        return None
    if np.any(np.diff(colonne) != 1):
        raise ValueError("il riquadro attraversa il bordo della griglia")

    valori = ec.codes_get_values(gid).reshape(nj, ni)
    sotto = valori[righe[0]:righe[-1] + 1, colonne[0]:colonne[-1] + 1]

    nuovo = ec.codes_clone(gid)
    bit = ec.codes_get(gid, "bitsPerValue")
    ec.codes_set(nuovo, "Ni", sotto.shape[1])
    ec.codes_set(nuovo, "Nj", sotto.shape[0])
    ec.codes_set(nuovo, "latitudeOfFirstGridPointInDegrees", float(lats[righe[0]]))
    ec.codes_set(nuovo, "latitudeOfLastGridPointInDegrees", float(lats[righe[-1]]))
    ec.codes_set(nuovo, "longitudeOfFirstGridPointInDegrees", float(lons[colonne[0]] % 360.0))
    ec.codes_set(nuovo, "longitudeOfLastGridPointInDegrees", float(lons[colonne[-1]] % 360.0))
    ec.codes_set_values(nuovo, sotto.ravel())
    if bit:
        try:
            ec.codes_set(nuovo, "bitsPerValue", bit)
            ec.codes_set_values(nuovo, sotto.ravel())
        except ec.CodesInternalError:
            pass
    return nuovo


def ritaglia_file(entrata, uscita, sud, nord, ovest, est):
    n = 0
    with open(entrata, "rb") as fi, open(uscita, "ab") as fo:
        while True:
            gid = ec.codes_grib_new_from_file(fi)
            if gid is None:
                break
            try:
                nuovo = ritaglia_messaggio(gid, sud, nord, ovest, est)
                if nuovo is not None:
                    ec.codes_write(nuovo, fo)
                    ec.codes_release(nuovo)
                    n += 1
            finally:
                ec.codes_release(gid)
    return n


if __name__ == "__main__":
    if len(sys.argv) != 7:
        sys.exit(__doc__)
    e, u = sys.argv[1], sys.argv[2]
    s, n, o, est = map(float, sys.argv[3:])
    print(ritaglia_file(e, u, s, n, o, est), "messaggi ritagliati")
