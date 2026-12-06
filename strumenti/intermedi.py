"""Da ECMWF (GRIB2 ritagliato dell'archivio) ai file intermedi di WPS, senza ungrib.

    python intermedi.py ARCHIVIO.grib2 CARTELLA [PASSI]      PASSI es. "9,12,15,18" (tutti se assente)

Scrive CARTELLA/ECMWF:AAAA-MM-GG_HH, uno per passo, nel formato intermedio di WPS
(versione 5, Fortran sequenziale, big-endian, marcatori di record a 4 byte), pronti
per metgrid. Così si evitano i due problemi di ungrib con i dati aperti: la
compressione CCSDS e il suolo codificato per strati invece che per profondità.

Campi: TT, RH, UU, VV, GHT sui livelli di pressione; PSFC, PMSL, TT e RH a 2 m,
UU e VV a 10 m, SOILHGT, LANDSEA, SKINTEMP, SST (= SKINTEMP sul mare), SEAICE (0),
SNOW, e i quattro strati del suolo ST000007…ST100289, SM000007…SM100289.
"""

import datetime as dt
import os
import struct
import sys

import numpy as np
import eccodes as ec

RAGGIO_TERRA_KM = 6367.47
STRATI = {1: "000007", 2: "007028", 3: "028100", 4: "100289"}
SUPERFICIE = 200100.0
LIVELLO_MARE = 201300.0


def _record(f, dati):
    f.write(struct.pack(">i", len(dati)))
    f.write(dati)
    f.write(struct.pack(">i", len(dati)))


def scrivi_campo(f, hdate, campo, unita, descrizione, livello, slab, lat0, lon0, dlat, dlon):
    """slab: array (ny, nx) da sud a nord, da ovest a est; lat0/lon0: angolo sud-ovest."""
    ny, nx = slab.shape
    _record(f, struct.pack(">i", 5))
    _record(f, struct.pack(">24sf32s9s25s46sfiii",
                           hdate.ljust(24).encode(), 0.0, b"ECMWF open data".ljust(32), campo.ljust(9).encode(),
                           unita.ljust(25).encode(), descrizione.ljust(46).encode(), float(livello), nx, ny, 0))
    _record(f, struct.pack(">8sfffff", b"SWCORNER", lat0, lon0, dlat, dlon, RAGGIO_TERRA_KM))
    _record(f, struct.pack(">i", 1))   # venti relativi alla terra (griglia lat/lon)
    _record(f, np.ascontiguousarray(slab, dtype=">f4").tobytes())


def leggi_archivio(percorso):
    """Restituisce {passo: {(nome, tipo, livello): campo}}, la griglia e la data della corsa."""
    per_passo = {}
    griglia = None
    corsa = None
    with open(percorso, "rb") as fi:
        while True:
            g = ec.codes_grib_new_from_file(fi)
            if g is None:
                break
            try:
                nome = ec.codes_get(g, "shortName")
                tipo = ec.codes_get(g, "typeOfLevel")
                livello = ec.codes_get(g, "level")
                passo = int(ec.codes_get(g, "endStep"))
                ni, nj = ec.codes_get(g, "Ni"), ec.codes_get(g, "Nj")
                v = ec.codes_get_values(g).reshape(nj, ni)
                la1 = ec.codes_get(g, "latitudeOfFirstGridPointInDegrees")
                la2 = ec.codes_get(g, "latitudeOfLastGridPointInDegrees")
                lo1 = ec.codes_get(g, "longitudeOfFirstGridPointInDegrees")
                d = ec.codes_get(g, "iDirectionIncrementInDegrees")
                if la1 > la2:          # da nord a sud: giro
                    v = v[::-1, :]
                if griglia is None:
                    griglia = (min(la1, la2), ((lo1 + 180) % 360) - 180, d, ni, nj)
                    data = str(ec.codes_get(g, "dataDate"))
                    ora = int(ec.codes_get(g, "dataTime")) // 100
                    corsa = dt.datetime.strptime(data, "%Y%m%d") + dt.timedelta(hours=ora)
                # i campi cumulati (passo "0-3") hanno endStep: non servono a WRF
                if ec.codes_get(g, "stepType") != "instant":
                    continue
                per_passo.setdefault(passo, {})[(nome, tipo, livello)] = v
            finally:
                ec.codes_release(g)
    return per_passo, griglia, corsa


def umidita_relativa(t_k, td_k):
    a, b = 17.625, 243.04
    t, td = t_k - 273.15, td_k - 273.15
    return np.clip(100.0 * np.exp(a * td / (b + td) - a * t / (b + t)), 0.0, 100.0)


def suolo(campi):
    """Strati del suolo con i nomi nuovi (sot, vsw) o vecchi (stl1…, swvl1…, st)."""
    temp, umid = {}, {}
    for (nome, tipo, livello), v in campi.items():
        if nome == "sot" or (nome.startswith("stl") and nome[3:].isdigit()) or nome == "st":
            strato = livello if nome in ("sot", "st") else int(nome[3:])
            temp[max(1, int(strato))] = v
        elif nome == "vsw" or (nome.startswith("swvl") and nome[4:].isdigit()):
            strato = livello if nome == "vsw" else int(nome[4:])
            umid[max(1, int(strato))] = v
    return temp, umid


def main():
    archivio, cartella = sys.argv[1], sys.argv[2]
    per_passo, (lat0, lon0, d, ni, nj), corsa = leggi_archivio(archivio)
    passi = sorted(per_passo) if len(sys.argv) < 4 else [int(x) for x in sys.argv[3].split(",")]
    os.makedirs(cartella, exist_ok=True)
    fissi = per_passo.get(0, {})
    z_sup = next((v for (n, t, l), v in fissi.items() if n == "z" and t == "surface"), None)
    if z_sup is None:
        sys.exit("manca la z di superficie al passo 0")
    for passo in passi:
        c = per_passo[passo]
        quando = corsa + dt.timedelta(hours=passo)
        hdate = quando.strftime("%Y-%m-%d_%H:%M:%S")
        percorso = os.path.join(cartella, f"ECMWF:{quando:%Y-%m-%d_%H}")
        geo = (lat0, lon0, d, d)
        mancano = []
        with open(percorso, "wb") as f:
            def w(campo, unita, desc, livello, v):
                scrivi_campo(f, hdate, campo, unita, desc, livello, v, *geo)
            # livelli di pressione
            livelli = sorted({l for (n, t, l) in c if t == "isobaricInhPa" and n == "t"}, reverse=True)
            for p in livelli:
                pa = p * 100.0
                w("TT", "K", "Temperature", pa, c[("t", "isobaricInhPa", p)])
                w("RH", "%", "Relative Humidity", pa, np.clip(c[("r", "isobaricInhPa", p)], 0, 100))
                w("UU", "m s-1", "U", pa, c[("u", "isobaricInhPa", p)])
                w("VV", "m s-1", "V", pa, c[("v", "isobaricInhPa", p)])
                w("GHT", "m", "Height", pa, c[("gh", "isobaricInhPa", p)])
            # superficie
            def prendi(nome, tipo=None):
                for (n, t, l), v in c.items():
                    if n == nome and (tipo is None or t == tipo):
                        return v
                mancano.append(nome)
                return None
            t2, td2 = prendi("2t"), prendi("2d")
            u10, v10 = prendi("10u"), prendi("10v")
            sp, msl = prendi("sp"), prendi("msl")
            skt, lsm = prendi("skt"), prendi("lsm")
            # neve: equivalente in acqua (sd, m) o, nello 0,25° del 2025, solo lo spessore (sde, m; densità 250 kg/m³)
            sd = next((v for (n, t, l), v in c.items() if n == "sd"), None)
            if sd is None:
                sde = next((v for (n, t, l), v in c.items() if n == "sde"), None)
                sd = sde * 0.25 if sde is not None else np.zeros_like(skt)
            if mancano:
                raise RuntimeError(f"passo {passo}: mancano {mancano}")
            w("TT", "K", "Temperature at 2 m", SUPERFICIE, t2)
            w("RH", "%", "Relative Humidity at 2 m", SUPERFICIE, umidita_relativa(t2, td2))
            w("UU", "m s-1", "U at 10 m", SUPERFICIE, u10)
            w("VV", "m s-1", "V at 10 m", SUPERFICIE, v10)
            w("PSFC", "Pa", "Surface Pressure", SUPERFICIE, sp)
            w("PMSL", "Pa", "Sea-level Pressure", LIVELLO_MARE, msl)
            w("SOILHGT", "m", "Terrain field of source analysis", SUPERFICIE, z_sup / 9.80665)
            terra = (lsm >= 0.5).astype(np.float32)
            w("LANDSEA", "proprtn", "Land/Sea flag (1=land, 0 or 2=sea)", SUPERFICIE, terra)
            w("SKINTEMP", "K", "Skin temperature", SUPERFICIE, skt)
            w("SST", "K", "Sea-Surface Temperature (skin)", SUPERFICIE, skt)
            w("SEAICE", "proprtn", "Ice flag", SUPERFICIE, np.zeros_like(skt))
            w("SNOW", "kg m-2", "Water equivalent snow depth", SUPERFICIE, sd * 1000.0)
            temp, umid = suolo(c)
            if sorted(temp) != [1, 2, 3, 4] or sorted(umid) != [1, 2, 3, 4]:
                raise RuntimeError(f"passo {passo}: suolo incompleto (T {sorted(temp)}, umidità {sorted(umid)})")
            for k, nome in STRATI.items():
                w(f"ST{nome}", "K", f"T of {nome[:3]}-{nome[3:]} cm ground layer", SUPERFICIE, temp[k])
            for k, nome in STRATI.items():
                w(f"SM{nome}", "m3 m-3", f"Soil Moist {nome[:3]}-{nome[3:]} cm layer", SUPERFICIE, umid[k])
        print(f"{percorso}: {len(livelli)} livelli, {os.path.getsize(percorso) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
