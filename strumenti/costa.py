"""La costa e l'uso del suolo dei domini fini da ESA WorldCover (F18, P0 del programma di precisione).

    python costa.py WORLDCOVER.npz geo_em.d02.nc [geo_em.d03.nc ...] > costa.md

Per ogni file di geogrid con maglia fino a 1,5 km, e solo nelle celle coperte da WorldCover:
- LANDUSEF: le frazioni delle 21 categorie MODIS contate sui pixel di 1" di WorldCover;
- LANDMASK: terra se l'acqua è meno di metà cella; LU_INDEX: la categoria di terra più frequente, o 17 (acqua);
- celle diventate terra: suolo, verde, albedo, LAI, temperatura profonda e pendenza dalla cella di terra
  più vicina; celle diventate mare: suolo "acqua" (categoria 14).
Il rilievo non si tocca. Va chiamato tra geogrid e metgrid (metgrid usa LANDMASK per il mare e il suolo).

Prova (Fable, F18): nessuna cella segnata terra con il centro in mare vero a più di mezza maglia dalla
costa vera. Si conta prima e dopo; si conta anche il contrario (celle segnate mare con il centro in terra
vera a più di mezza maglia dal mare vero).
Dati: ESA WorldCover 2021 v200 (CC BY 4.0).
"""

import sys

import numpy as np
from netCDF4 import Dataset
from scipy import ndimage

ACQUA_MODIS, ACQUA_SUOLO = 17, 14
WC2MODIS = {10: 5, 20: 6, 30: 10, 40: 12, 50: 13, 60: 16, 70: 15, 80: 17, 90: 11, 95: 11, 100: 16}
COPIA = ["SOILCTOP", "SOILCBOT", "SCT_DOM", "SCB_DOM", "GREENFRAC", "ALBEDO12M", "LAI12M", "SNOALB",
         "SOILTEMP", "SLOPECAT", "IMPERV", "CANFRA"]


def griglia(geo):
    lat = np.array(geo["XLAT_M"][0], dtype=float)
    lon = np.array(geo["XLONG_M"][0], dtype=float)
    return lat, lon


def conta(wc, lat, lon):
    """Conti per cella e per categoria MODIS dai pixel di WorldCover (Mercatore: righe e colonne separabili)."""
    ny, nx = lat.shape
    classe, s0, w0, p = wc["classe"], float(wc["sud"]), float(wc["ovest"]), float(wc["passo"])
    lut = np.zeros(256, dtype=np.int64)
    for k, v in WC2MODIS.items():
        lut[k] = v - 1
    lat_c = s0 + (np.arange(classe.shape[0]) + 0.5) * p
    lon_c = w0 + (np.arange(classe.shape[1]) + 0.5) * p
    # indice di cella più vicino: lungo le colonne la longitudine è lineare, lungo le righe si interpola.
    # Gli assi si allungano di una cella per lato, così la cornice del dominio riceve la cella intera
    # (prima riceveva solo la metà interna e restava fuori dalle celle coperte).
    def esteso(v):
        return np.concatenate([[2 * v[0] - v[1]], v, [2 * v[-1] - v[-2]]])
    fj = np.interp(lat_c, esteso(lat[:, 0]), np.arange(-1, ny + 1), left=-1, right=ny)
    fi = np.interp(lon_c, esteso(lon[0, :]), np.arange(-1, nx + 1), left=-1, right=nx)
    jj = np.round(fj).astype(np.int64); ii = np.round(fi).astype(np.int64)
    rok = (jj >= 0) & (jj < ny); cok = (ii >= 0) & (ii < nx)
    conti = np.zeros(ny * nx * 21, dtype=np.int64)
    righe = np.where(rok)[0]
    colonne = np.where(cok)[0]
    for a in range(0, righe.size, 400):
        r = righe[a:a + 400]
        cella = (jj[r][:, None] * nx + ii[colonne][None, :])
        cat = lut[classe[np.ix_(r, colonne)]]
        conti += np.bincount((cella * 21 + cat).ravel(), minlength=ny * nx * 21)
    return conti.reshape(ny, nx, 21)


def verifica(geo_mask, lat, lon, wc, dx):
    """Celle segnate terra con il centro in mare vero oltre mezza maglia dalla costa, e il contrario."""
    classe, s0, w0, p = wc["classe"], float(wc["sud"]), float(wc["ovest"]), float(wc["passo"])
    terra_vera = classe != 80
    lat0 = np.radians(s0 + classe.shape[0] * p / 2)
    passi_m = (p * 111195.0, p * 111195.0 * np.cos(lat0))
    dist_da_terra = ndimage.distance_transform_edt(~terra_vera, sampling=passi_m)   # per i pixel di mare
    dist_da_mare = ndimage.distance_transform_edt(terra_vera, sampling=passi_m)     # per i pixel di terra
    r = np.round((lat - s0) / p - 0.5).astype(int); c = np.round((lon - w0) / p - 0.5).astype(int)
    dentro = (r >= 0) & (r < classe.shape[0]) & (c >= 0) & (c < classe.shape[1])
    rr, cc = np.clip(r, 0, classe.shape[0] - 1), np.clip(c, 0, classe.shape[1] - 1)
    falsa_terra = dentro & (geo_mask > 0.5) & (dist_da_terra[rr, cc] > dx / 2)
    falso_mare = dentro & (geo_mask < 0.5) & (dist_da_mare[rr, cc] > dx / 2)
    return int(falsa_terra.sum()), int(falso_mare.sum()), int(dentro.sum())


def main():
    wc = np.load(sys.argv[1])
    righe = ["# Costa e uso del suolo da WorldCover", "",
             "| File | Maglia | Celle coperte | Cambiate in terra | Cambiate in mare | Terra falsa prima → dopo | Mare falso prima → dopo |",
             "|---|---|---|---|---|---|---|"]
    for percorso in sys.argv[2:]:
        with Dataset(percorso, "r+") as geo:
            dx = float(geo.getncattr("DX"))
            if dx > 1500:
                righe.append(f"| {percorso.split('/')[-1]} | {dx:.0f} m | – | saltato (maglia larga) | | | |")
                continue
            lat, lon = griglia(geo)
            conti = conta(wc, lat, lon)
            n = conti.sum(axis=2)
            pieno = np.median(n[n > 0])
            # Soglia larga: a 333 m una cella riceve 10 o 11 righe e 13 o 14 colonne di pixel di 1",
            # quindi celle interne piene arrivano all'84% della mediana (con 0,9 restavano alla costa di WPS).
            # Una cella coperta per metà decide comunque giusto: se il centro è in mare oltre mezza maglia,
            # anche la metà coperta è acqua per almeno il 78%.
            coperte = n >= 0.5 * pieno
            if not coperte.all():
                # Blocco (Fable, F19): niente costa di WPS tenuta in silenzio. Se WorldCover non copre
                # tutto il dominio fine, la corsa si ferma: va rifatto worldcover_<area>.npz più largo.
                righe.append(f"| {percorso.split('/')[-1]} | {dx:.0f} m | {int(coperte.sum())} di {coperte.size} | "
                             f"FERMO: celle non coperte da WorldCover | | | |")
                print("\n".join(righe))
                jj, ii = np.where(~coperte)
                sys.exit(f"costa.py: {int((~coperte).sum())} celle di {percorso} non coperte da WorldCover "
                         f"(lat {lat[jj, ii].min():.3f}-{lat[jj, ii].max():.3f}, "
                         f"lon {lon[jj, ii].min():.3f}-{lon[jj, ii].max():.3f})")
            mask0 = np.array(geo["LANDMASK"][0])
            prima = verifica(mask0, lat, lon, wc, dx)

            frac = conti / np.maximum(n, 1)[..., None]
            acqua = frac[..., ACQUA_MODIS - 1]
            mask1 = np.where(coperte, (acqua < 0.5).astype(mask0.dtype), mask0)
            terra_frac = frac.copy(); terra_frac[..., ACQUA_MODIS - 1] = -1
            lu1 = np.where(mask1 > 0.5, terra_frac.argmax(axis=2) + 1, ACQUA_MODIS)
            lu0 = np.array(geo["LU_INDEX"][0])
            lu1 = np.where(coperte, lu1, lu0)
            luf = np.array(geo["LANDUSEF"][0])
            luf = np.where(coperte[None], np.moveaxis(frac, 2, 0), luf)

            a_terra = coperte & (mask0 < 0.5) & (mask1 > 0.5)
            a_mare = coperte & (mask0 > 0.5) & (mask1 < 0.5)
            # cella di terra (vecchia) più vicina, per i campi da copiare nelle celle diventate terra
            _, (ji, ii) = ndimage.distance_transform_edt(mask0 < 0.5, return_indices=True)
            for nome in COPIA:
                if nome not in geo.variables:
                    continue
                v = np.array(geo[nome][0])
                if v.ndim == 3:
                    v[:, a_terra] = v[:, ji[a_terra], ii[a_terra]]
                else:
                    v[a_terra] = v[ji[a_terra], ii[a_terra]]
                if nome in ("SOILCTOP", "SOILCBOT"):
                    v[:, a_mare] = 0.0
                    v[ACQUA_SUOLO - 1, a_mare] = 1.0
                elif nome in ("SCT_DOM", "SCB_DOM"):
                    v[a_mare] = ACQUA_SUOLO
                geo[nome][0] = v
            geo["LANDMASK"][0] = mask1
            geo["LU_INDEX"][0] = lu1
            geo["LANDUSEF"][0] = luf
            dopo = verifica(mask1, lat, lon, wc, dx)
            righe.append(f"| {percorso.split('/')[-1]} | {dx:.0f} m | {int(coperte.sum())} di {coperte.size} | "
                         f"{int(a_terra.sum())} | {int(a_mare.sum())} | {prima[0]} → {dopo[0]} | {prima[1]} → {dopo[1]} |")
    righe += ["", "Terra falsa: celle segnate terra con il centro in mare vero a più di mezza maglia dalla costa "
              "(la prova di Fable chiede 0 dopo). Mare falso: il contrario."]
    print("\n".join(righe))


if __name__ == "__main__":
    main()
