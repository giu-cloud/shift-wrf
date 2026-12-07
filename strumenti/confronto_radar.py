"""Confronto di un campo di vento con il radar dei Sentinel-1 sulle Eolie: misure A, B, C, E (F25, 7/12/2026).

Metodo: `modello_meteo/verifica_futuro_fable_07_12.md`, sezioni 4 e 5, con le aggiunte A1 e F38-F41.

Il passaggio del radar (vento a 10 m su maglia di 0,012°) è il riferimento: ogni campo da giudicare si porta sulle sue
celle (interpolazione bilineare nello spazio, lineare nel tempo tra le due uscite più vicine; se un'uscita dista meno di
10 minuti si usa quella). Celle valide del radar: vento presente e rejection_flag 0.

Zone (distanza dalla terra calcolata con global_land_mask su una griglia a 0,01° allargata di 0,6°):
- "isole": celle tra 1,5 e 25 km dalle isole Eolie e ad almeno 1,5 km da ogni terra;
- "largo": celle oltre 30 km da ogni terra.

Misure:
A  il disegno: vento diviso per la media della scena (sulle celle "isole"), lisciato a circa 3 km (finestra 3 × 3 celle,
   che tiene conto dei buchi), correlazione di Pearson tra campo e radar sulle celle "isole".
B  la scia di ogni isola: direzione di fondo = vento ECMWF del prodotto radar nell'anello tra 5 e 20 km dall'isola
   (dal 7/12: prima era quella media al largo, che sbagliava il verso quando il vento gira sull'area); riquadro da 2 a 15 km sottovento al bordo dell'isola, largo quanto l'isola più 1 km per
   lato; rapporto = vento medio nel riquadro / vento medio della scena. Si calcola per il campo e per il radar, se il
   riquadro ha almeno il 60% delle celle valide. Accanto, "il fondo della scia" (F53.3, 7/12): il 10° percentile del
   vento nel riquadro diviso lo stesso vento della scena; vede una scia stretta e netta che la media diluisce.
C  la forza: errore medio e quadratico (campo − radar) sulle celle "isole" e "largo". Non giudica il disegno.
E  l'errore di orario: A ricalcolata con il campo spostato di −2, −1, +1, +2 ore dove l'uscita c'è; si scrivono lo
   spostamento migliore e quanto migliora. Il punteggio che conta resta quello senza spostamento.

Uso come libreria (confronta) o da riga di comando per le scene passate:

    python confronto_radar.py scene ELENCO.json RADAR_DIR GRIB_DIR PREFISSO VERSIONI USCITA [--ecmwf]

ELENCO.json: lista di {"ora": "AAAA-MM-GG HH:MM", "corsa": "AAAA-MM-GG HHz ..."} (come liste_sviluppo); RADAR_DIR con
i file del radar (costa_eolie_*.npz di costa-sar o radar_eolie_*.npz della copia giornaliera); GRIB_DIR con
phoenician_<PREFISSO>_<corsa>_<versione>_1km.grb2. --ecmwf aggiunge ECMWF 0,25° della stessa corsa (copia Google);
--icon aggiunge ICON-2I dalle previsioni storiche di Open-Meteo (dal 13/4/2025; vedi icon2i_forza).
Ogni campo è confrontato anche il vento ECMWF del prodotto radar ("ECMWF del prodotto"), che serve da controllo.

    python confronto_radar.py prova RADAR_DIR USCITA
        il caso noto: il radar contro se stesso (A = 1, C = 0, B uguale), il radar spostato di 3 celle (A scende) e
        il vento ECMWF del prodotto contro il radar (C vicino a zero al largo, come nell'atlante del 24/11).
"""
import datetime as dt
import glob
import json
import os
import sys

import numpy as np
from scipy import ndimage

EPOCA = dt.datetime(1970, 1, 1)
ISOLE = {  # centro approssimativo; Lipari e Vulcano insieme
    "Alicudi": (38.54, 14.35), "Filicudi": (38.57, 14.57), "Salina": (38.56, 14.84),
    "Lipari-Vulcano": (38.44, 14.95), "Panarea": (38.64, 15.07), "Stromboli": (38.79, 15.21),
}
ZONA_EOLIE = (38.33, 39.0, 14.2, 15.35)  # sud, nord, ovest, est: terra qui dentro = isole Eolie


# ------------------------------------------------------------------ radar

def secondi_da(x, nome):
    """measurement_time: in costa-sar ore dal 1970 (float32), nella copia giornaliera secondi (ora_pixel)."""
    return x * 3600.0 if nome == "measurement_time" else x


def passaggio(radar_dir, quando, tolleranza_min=40):
    """Il passaggio più vicino a 'quando' (datetime UTC) tra tutti i file del radar della cartella."""
    migliore = None
    for f in sorted(glob.glob(os.path.join(radar_dir, "*.npz"))):
        z = np.load(f)
        giorni = z["giorno"] if "giorno" in z else z["time"]
        for i, g in enumerate(giorni):
            if abs((EPOCA + dt.timedelta(seconds=int(g))).date() - quando.date()) > dt.timedelta(days=1):
                continue
            ws = z["wind_speed"][i]
            ok = np.isfinite(ws)
            if "rejection_flag" in z:
                ok &= (z["rejection_flag"][i] == 0)
            if ok.sum() < 20:
                continue
            if "ora_pixel" in z:
                t = z["ora_pixel"][i][ok]
            else:
                t = z["measurement_time"][i][ok].astype("float64") * 3600.0
            ora = EPOCA + dt.timedelta(seconds=float(np.nanmedian(t)))
            d = abs((ora - quando).total_seconds()) / 60
            if d <= tolleranza_min and (migliore is None or d < migliore[0]):
                migliore = (d, {
                    "file": os.path.basename(f), "ora": ora, "lat": z["lat"].astype("float64"),
                    "lon": z["lon"].astype("float64"), "ws": np.where(ok, ws, np.nan),
                    "mu": z["eastward_model_wind"][i], "mv": z["northward_model_wind"][i],
                })
    if migliore is None:
        raise LookupError(f"nessun passaggio del radar entro {tolleranza_min} minuti da {quando}")
    return migliore[1]


# ------------------------------------------------------------------ zone

def distanze(lat, lon):
    """Distanza (km) da ogni terra e dalle isole Eolie, sulle celle (lat, lon) 1D del radar; terra del radar."""
    from global_land_mask import globe
    m = 0.6
    glat = np.arange(lat.min() - m, lat.max() + m + 1e-9, 0.01)
    glon = np.arange(lon.min() - m, lon.max() + m + 1e-9, 0.01)
    GL, GO = np.meshgrid(glat, glon, indexing="ij")
    terra = globe.is_land(GL, GO)
    s, n, w, e = ZONA_EOLIE
    isole = terra & (GL >= s) & (GL <= n) & (GO >= w) & (GO <= e)
    dy, dx = 1.112, 1.112 * np.cos(np.radians(lat.mean()))
    d_terra = ndimage.distance_transform_edt(~terra, sampling=(dy, dx))
    d_isole = ndimage.distance_transform_edt(~isole, sampling=(dy, dx))
    jj = np.clip(np.round((lat - glat[0]) / 0.01).astype(int), 0, len(glat) - 1)
    ii = np.clip(np.round((lon - glon[0]) / 0.01).astype(int), 0, len(glon) - 1)
    J, I = np.meshgrid(jj, ii, indexing="ij")
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    return d_terra[J, I], d_isole[J, I], globe.is_land(LA, LO), (glat, glon, isole)


def isole_pixel(lat, lon, terra_radar):
    """Per ogni isola, la maschera delle sue celle di terra sulla griglia del radar."""
    lab, n = ndimage.label(terra_radar)
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    uscita = {}
    for nome, (la, lo) in ISOLE.items():
        vicine = ((LA - la) * 111.2) ** 2 + ((LO - lo) * 111.2 * np.cos(np.radians(la))) ** 2 < (11 if nome == "Lipari-Vulcano" else 5) ** 2
        etichette = set(np.unique(lab[vicine & terra_radar])) - {0}
        if etichette:
            uscita[nome] = np.isin(lab, list(etichette))
    return uscita


# ------------------------------------------------------------------ misure

def liscia(x):
    ok = np.isfinite(x)
    num = ndimage.uniform_filter(np.where(ok, x, 0.0), 3, mode="constant")
    den = ndimage.uniform_filter(ok.astype(float), 3, mode="constant")
    y = num / np.where(den > 0, den, np.nan)
    return np.where(ok, y, np.nan)


def misura_a(campo, radar, zona):
    ok = zona & np.isfinite(campo) & np.isfinite(radar)
    if ok.sum() < 100:
        return None
    c = liscia(campo / np.nanmean(campo[ok]))
    r = liscia(radar / np.nanmean(radar[ok]))
    ok &= np.isfinite(c) & np.isfinite(r)
    return float(np.corrcoef(c[ok], r[ok])[0, 1])


def riquadri_scia(lat, lon, isole, du, dv):
    """Per ogni isola il riquadro di scia (maschera). du, dv: il vento di fondo, verso cui soffia. Se sono campi 2D,
    la direzione è quella media nell'anello tra 5 e 20 km dal centro di ogni isola (correzione del 7/12, prima di
    leggere B1: con una direzione sola presa al largo, il 10/12 i riquadri andavano verso sud-est e le scie verso est)."""
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    uscita = {}
    for nome, m in isole.items():
        la0, lo0 = LA[m].mean(), LO[m].mean()
        x = (LO - lo0) * 111.2 * np.cos(np.radians(la0))
        y = (LA - la0) * 111.2
        if np.ndim(du) == 2:
            r = np.hypot(x, y)
            anello = (r >= 5) & (r <= 20) & np.isfinite(du) & np.isfinite(dv)
            eu, ev = float(np.nanmean(du[anello])), float(np.nanmean(dv[anello]))
        else:
            eu, ev = du, dv
        k = np.hypot(eu, ev)
        ex, ey = eu / k, ev / k  # sottovento
        s = x * ex + y * ey         # lungo il vento
        nn = -x * ey + y * ex       # di traverso
        smax, nmin, nmax = s[m].max(), nn[m].min(), nn[m].max()
        uscita[nome] = (s >= smax + 2) & (s <= smax + 15) & (nn >= nmin - 1) & (nn <= nmax + 1)
    return uscita


def misura_b(campo, radar, riquadri, media_campo, media_radar):
    righe = {}
    for nome, q in riquadri.items():
        valide = q & np.isfinite(radar)
        if q.sum() == 0 or valide.sum() < 0.6 * q.sum():
            continue
        righe[nome] = {"radar": float(np.nanmean(radar[valide]) / media_radar),
                       "campo": float(np.nanmean(campo[valide]) / media_campo), "celle": int(valide.sum()),
                       # "il fondo della scia" (F53.3): il decimo più basso delle celle del riquadro / vento della scena
                       "fondo_radar": float(np.nanpercentile(radar[valide], 10) / media_radar),
                       "fondo_campo": float(np.nanpercentile(campo[valide], 10) / media_campo)}
    return righe


def misura_c(campo, radar, zona):
    ok = zona & np.isfinite(campo) & np.isfinite(radar)
    if ok.sum() < 50:
        return None
    d = campo[ok] - radar[ok]
    return {"medio": float(d.mean()), "quadratico": float(np.sqrt((d ** 2).mean())), "celle": int(ok.sum())}


def confronta(rad, campi, spostati=None):
    """rad: passaggio(); campi: {nome: forza sul grigliato del radar (2D)}; spostati: {nome: {ore: forza}} per E."""
    lat, lon, ws = rad["lat"], rad["lon"], rad["ws"]
    d_terra, d_isole, terra_radar, _ = distanze(lat, lon)
    zona_isole = (d_isole <= 25) & (d_terra >= 1.5) & ~terra_radar
    zona_largo = (d_terra > 30) & ~terra_radar
    mare = ~terra_radar & np.isfinite(ws)
    # direzione di fondo: ECMWF del prodotto al largo (o su tutto il mare)
    fondo = zona_largo & np.isfinite(rad["mu"]) if (zona_largo & np.isfinite(rad["mu"])).sum() >= 200 else mare & np.isfinite(rad["mu"])
    du, dv = float(np.nanmean(rad["mu"][fondo])), float(np.nanmean(rad["mv"][fondo]))
    isole = isole_pixel(lat, lon, terra_radar)
    riquadri = riquadri_scia(lat, lon, isole, rad["mu"], rad["mv"])
    zi = zona_isole & np.isfinite(ws)
    media_radar = float(np.nanmean(ws[zi])) if zi.sum() else float("nan")
    uscita = {"ora_radar": rad["ora"].strftime("%Y-%m-%d %H:%M:%S"), "file_radar": rad["file"],
              "celle_isole": int(zi.sum()), "celle_largo": int((zona_largo & np.isfinite(ws)).sum()),
              "vento_radar_isole": media_radar,
              "direzione_fondo_verso": float(np.degrees(np.arctan2(du, dv)) % 360), "campi": {}}
    for nome, f in campi.items():
        media_campo = float(np.nanmean(f[zi & np.isfinite(f)])) if (zi & np.isfinite(f)).sum() else float("nan")
        r = {"A": misura_a(f, ws, zona_isole), "B": misura_b(f, ws, riquadri, media_campo, media_radar),
             "C_isole": misura_c(f, ws, zona_isole), "C_largo": misura_c(f, ws, zona_largo)}
        if spostati and nome in spostati:
            e = {h: misura_a(g, ws, zona_isole) for h, g in spostati[nome].items()}
            e = {h: a for h, a in e.items() if a is not None}
            if e and r["A"] is not None:
                h = max(e, key=e.get)
                if e[h] <= r["A"]:
                    h = 0  # nessuno spostamento fa meglio
                r["E"] = {"spostamenti": e, "migliore_ore": h, "guadagno": (e[h] - r["A"]) if h else 0.0}
        uscita["campi"][nome] = r
    return uscita


# ------------------------------------------------------------------ campi da confrontare

def bilineare(glat, glon, campo, lat, lon):
    """campo su griglia regolare (glat, glon 1D, in qualunque verso) → celle (lat 1D, lon 1D) del radar."""
    if glat[0] > glat[-1]:
        glat, campo = glat[::-1], campo[::-1]
    if glon[0] > glon[-1]:
        glon, campo = glon[::-1], campo[:, ::-1]
    fj = np.interp(lat, glat, np.arange(len(glat)), left=np.nan, right=np.nan)
    fi = np.interp(lon, glon, np.arange(len(glon)), left=np.nan, right=np.nan)
    FJ, FI = np.meshgrid(fj, fi, indexing="ij")
    fuori = ~np.isfinite(FJ) | ~np.isfinite(FI)
    FJ, FI = np.nan_to_num(FJ), np.nan_to_num(FI)
    j0, i0 = np.floor(FJ).astype(int), np.floor(FI).astype(int)
    j1, i1 = np.minimum(j0 + 1, len(glat) - 1), np.minimum(i0 + 1, len(glon) - 1)
    b, a = FJ - j0, FI - i0
    v = (1 - a) * (1 - b) * campo[j0, i0] + a * (1 - b) * campo[j0, i1] + (1 - a) * b * campo[j1, i0] + a * b * campo[j1, i1]
    return np.where(fuori, np.nan, v)


def istanti_grib(percorso):
    """{datetime: (glat, glon, u, v)} di un GRIB di Phoenician (vento a 10 m)."""
    import eccodes as ec
    tutti = {}
    with open(percorso, "rb") as f:
        while True:
            h = ec.codes_grib_new_from_file(f)
            if h is None:
                break
            cat, num = ec.codes_get(h, "parameterCategory"), ec.codes_get(h, "parameterNumber")
            if (cat, num) in ((2, 2), (2, 3)):
                rif = dt.datetime.strptime(f"{ec.codes_get(h, 'dataDate')}{ec.codes_get(h, 'dataTime'):04d}", "%Y%m%d%H%M")
                t = rif + dt.timedelta(minutes=ec.codes_get(h, "forecastTime"))
                ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj")
                glat = ec.codes_get_array(h, "distinctLatitudes")
                glon = ec.codes_get_array(h, "distinctLongitudes")
                if ec.codes_get(h, "jScansPositively") == 0:
                    glat = np.sort(glat)[::-1]
                val = ec.codes_get_values(h).reshape(nj, ni)
                e = tutti.setdefault(t, [glat, glon, None, None])
                e[2 if num == 2 else 3] = val
            ec.codes_release(h)
    return {t: tuple(v) for t, v in tutti.items() if v[2] is not None and v[3] is not None}


def forza_al_tempo(istanti, quando, lat, lon):
    """Forza del vento all'ora 'quando' sulle celle del radar: l'uscita più vicina se entro 10 minuti, altrimenti
    interpolazione lineare delle componenti tra le due uscite che la circondano. None se 'quando' è fuori."""
    tempi = sorted(istanti)
    vicina = min(tempi, key=lambda t: abs((t - quando).total_seconds()))
    def forza(t):
        glat, glon, u, v = istanti[t]
        return bilineare(glat, glon, u, lat, lon), bilineare(glat, glon, v, lat, lon)
    if abs((vicina - quando).total_seconds()) <= 600:
        u, v = forza(vicina)
        return np.hypot(u, v)
    prima = [t for t in tempi if t <= quando]
    dopo = [t for t in tempi if t >= quando]
    if not prima or not dopo:
        return None
    t0, t1 = prima[-1], dopo[0]
    p = (quando - t0).total_seconds() / (t1 - t0).total_seconds()
    u0, v0 = forza(t0)
    u1, v1 = forza(t1)
    return np.hypot(u0 + p * (u1 - u0), v0 + p * (v1 - v0))


def ecmwf_istanti(corsa, passi, ris="0p25"):
    """{datetime: (glat, glon, u, v)} di ECMWF dalla copia Google, per i passi chiesti."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from deriva_pezzi import vento_ecmwf
    uscita = {}
    for p in passi:
        lat, lon, u, v = vento_ecmwf(corsa, p) if ris == "0p25" else vento_ecmwf_0p1(corsa, p)
        uscita[corsa + dt.timedelta(hours=p)] = (lat, lon, u, v)
    return uscita


def vento_ecmwf_0p1(corsa, passo):
    import eccodes as ec
    from deriva_pezzi import prendi, GOOGLE
    d, hh = corsa.strftime("%Y%m%d"), corsa.strftime("%H")
    base = f"{GOOGLE}/{d}/{hh}z/ifs/0p1/oper/{d}{hh}0000-{passo}h-oper-fc-sfc"
    voci = [json.loads(x) for x in prendi(base + ".index").decode().splitlines() if x.strip()]
    campi = {}
    for v in voci:
        if v.get("param") in ("10u", "10v"):
            h = ec.codes_new_from_message(prendi(base + ".grib2", int(v["_offset"]), int(v["_length"])))
            ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj")
            lat, lon = ec.codes_get_array(h, "distinctLatitudes"), ec.codes_get_array(h, "distinctLongitudes")
            campi[v["param"]] = ec.codes_get_values(h).reshape(nj, ni)
            ec.codes_release(h)
    lon = np.where(lon > 180, lon - 360, lon)
    return lat, lon, campi["10u"], campi["10v"]


def icon2i_forza(quando, lat, lon, passo=0.035):
    """ICON-2I dalle previsioni storiche di Open-Meteo (piano, aggiunta A3.1): vento a 10 m su una griglia di punti a
    `passo` gradi sul riquadro del radar, all'ora più vicina se entro 10 minuti, altrimenti lineare tra le due ore;
    poi bilineare sulle celle del radar. Attenzione, scritta nei risultati: Open-Meteo cuce le corse più recenti, quindi
    ICON-2I qui è avvantaggiato da dati più freschi della corsa che sarebbe uscita alle 15. Circa 750 punti a scena."""
    import time
    import urllib.request
    glat = np.arange(np.floor(lat.min() / passo) * passo, lat.max() + passo, passo)
    glon = np.arange(np.floor(lon.min() / passo) * passo, lon.max() + passo, passo)
    punti = [(a, b) for a in glat for b in glon]
    giorno = quando.strftime("%Y-%m-%d")
    giorno2 = (quando + dt.timedelta(hours=1)).strftime("%Y-%m-%d")
    serie = {}
    for k in range(0, len(punti), 100):
        blocco = punti[k:k + 100]
        url = ("https://historical-forecast-api.open-meteo.com/v1/forecast?latitude="
               + ",".join(f"{a:.4f}" for a, _ in blocco) + "&longitude=" + ",".join(f"{b:.4f}" for _, b in blocco)
               + f"&hourly=wind_speed_10m&models=italia_meteo_arpae_icon_2i&start_date={giorno}&end_date={giorno2}"
               + "&wind_speed_unit=ms&timezone=GMT")
        for t in range(6):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "phoenician-shift-wrf"}), timeout=120) as r:
                    dati = json.load(r)
                break
            except Exception as e:
                if t == 5:
                    raise
                print(f"Open-Meteo, riprovo: {e}", flush=True)
                time.sleep(20 * (t + 1))
        if isinstance(dati, dict):
            dati = [dati]
        for (a, b), d in zip(blocco, dati):
            serie[(a, b)] = (d["hourly"]["time"], d["hourly"]["wind_speed_10m"])
        time.sleep(1)
    tempi = [dt.datetime.strptime(x, "%Y-%m-%dT%H:%M") for x in next(iter(serie.values()))[0]]
    def campo(t):
        i = tempi.index(t)
        return np.array([[np.nan if serie[(a, b)][1][i] is None else serie[(a, b)][1][i] for b in glon] for a in glat], dtype=float)
    ora = quando.replace(minute=0, second=0, microsecond=0)
    if abs((quando - ora).total_seconds()) <= 600:
        g = campo(ora)
    elif abs((quando - ora - dt.timedelta(hours=1)).total_seconds()) <= 600:
        g = campo(ora + dt.timedelta(hours=1))
    else:
        p = (quando - ora).total_seconds() / 3600
        g = (1 - p) * campo(ora) + p * campo(ora + dt.timedelta(hours=1))  # sulla forza: le ore vicine hanno la stessa direzione
    return bilineare(glat, glon, g, lat, lon)


# ------------------------------------------------------------------ tabelle

def riga_md(scena, nome, r):
    a = "–" if r["A"] is None else f"{r['A']:.2f}"
    ci = r["C_isole"]
    cl = r["C_largo"]
    e = r.get("E")
    return (f"| {scena} | {nome} | {a} | " + ("–" if ci is None else f"{ci['medio']:+.2f} / {ci['quadratico']:.2f}") + " | "
            + ("–" if cl is None else f"{cl['medio']:+.2f} / {cl['quadratico']:.2f}") + " | "
            + ("–" if not e else f"{e['migliore_ore']:+d} h, +{e['guadagno']:.2f}") + " | "
            + "; ".join(f"{k} {v['campo']:.2f}/{v['radar']:.2f} (fondo {v['fondo_campo']:.2f}/{v['fondo_radar']:.2f})"
                        for k, v in r["B"].items()) + " |")


INTESTAZIONE = ["| Scena | Campo | A (disegno) | C isole: medio / quadratico | C largo | E (orario) | B: scia campo/radar (fondo della scia campo/radar) |",
                "|---|---|---|---|---|---|---|"]


# ------------------------------------------------------------------ comandi

def prova(radar_dir, uscita):
    """Il caso noto, senza modelli: il radar contro se stesso, spostato, e contro ECMWF del prodotto."""
    os.makedirs(uscita, exist_ok=True)
    righe = ["# Prova dello strumento su casi noti", ""] + INTESTAZIONE
    risultati = []
    for f in sorted(glob.glob(os.path.join(radar_dir, "*.npz"))):
        z = np.load(f)
        giorni = z["giorno"] if "giorno" in z else z["time"]
        for i, g in enumerate(giorni):
            ws = z["wind_speed"][i]
            if np.isfinite(ws).sum() < 3000:
                continue
            if "ora_pixel" in z:
                t = np.nanmedian(z["ora_pixel"][i])
            else:
                t = np.nanmedian(z["measurement_time"][i].astype("float64")) * 3600.0
            quando = EPOCA + dt.timedelta(seconds=float(t))
            rad = passaggio(radar_dir, quando)
            ws = rad["ws"]
            spost = np.roll(ws, 3, axis=1)
            prod = np.hypot(rad["mu"], rad["mv"])
            r = confronta(rad, {"radar stesso": ws.copy(), "radar spostato 3 celle": spost, "ECMWF del prodotto": prod})
            scena = rad["ora"].strftime("%Y-%m-%d %H:%M")
            risultati.append({"scena": scena, **r})
            for nome, x in r["campi"].items():
                righe.append(riga_md(scena, nome, x))
    json.dump(risultati, open(os.path.join(uscita, "prova.json"), "w"), indent=1, default=str)
    open(os.path.join(uscita, "prova.md"), "w").write("\n".join(righe) + "\n")
    print("\n".join(righe))


def scene(elenco, radar_dir, grib_dir, prefisso, versioni, uscita, con_ecmwf=False, con_icon=False):
    os.makedirs(uscita, exist_ok=True)
    lista = json.load(open(elenco))
    if isinstance(lista, dict):
        lista = lista.get("dodici") or lista.get("quaranta") or lista
    righe = ["# Confronto con il radar", ""] + INTESTAZIONE
    risultati = []
    for s in lista:
        quando = dt.datetime.strptime(s["ora"], "%Y-%m-%d %H:%M")
        c = s["corsa"].split()
        corsa = dt.datetime.strptime(c[0] + c[1][:2], "%Y-%m-%d%H")
        nome_corsa = corsa.strftime("%Y%m%d_%H")
        try:
            rad = passaggio(radar_dir, quando)
        except LookupError as e:
            print(e)
            continue
        lat, lon, t = rad["lat"], rad["lon"], rad["ora"]
        campi, spostati = {"ECMWF del prodotto": np.hypot(rad["mu"], rad["mv"])}, {}
        for v in versioni:
            p = os.path.join(grib_dir, f"phoenician_{prefisso}_{nome_corsa}_{v}_1km.grb2")
            if not os.path.exists(p):
                print(f"manca {p}")
                continue
            ist = istanti_grib(p)
            f = forza_al_tempo(ist, t, lat, lon)
            if f is None:
                continue
            campi[f"Phoenician {v}"] = f
            spostati[f"Phoenician {v}"] = {h: g for h in (-2, -1, 1, 2)
                                           if (g := forza_al_tempo(ist, t + dt.timedelta(hours=h), lat, lon)) is not None}
        if con_ecmwf:
            ore = (t - corsa).total_seconds() / 3600
            p0 = int(ore // 3 * 3)
            try:
                ist = ecmwf_istanti(corsa, [p0, p0 + 3], "0p25" if corsa < dt.datetime(2026, 10, 21) else "0p1")
                campi["ECMWF corsa"] = forza_al_tempo(ist, t, lat, lon)
            except Exception as e:
                print(f"ECMWF {nome_corsa}: {e}")
        if con_icon and t >= dt.datetime(2025, 4, 13):
            try:
                campi["ICON-2I (Open-Meteo)"] = icon2i_forza(t, lat, lon)
            except Exception as e:
                print(f"ICON-2I {nome_corsa}: {e}")
        r = confronta(rad, campi, spostati)
        scena = t.strftime("%Y-%m-%d %H:%M")
        risultati.append({"scena": scena, "corsa": nome_corsa, **r})
        for nome, x in r["campi"].items():
            righe.append(riga_md(scena, nome, x))
        print(righe[-1], flush=True)
    json.dump(risultati, open(os.path.join(uscita, "confronto.json"), "w"), indent=1, default=str)
    open(os.path.join(uscita, "confronto.md"), "w").write("\n".join(righe) + "\n")
    print("\n".join(righe))


if __name__ == "__main__":
    if sys.argv[1] == "prova":
        prova(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "scene":
        scene(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6].split(","), sys.argv[7], "--ecmwf" in sys.argv,
              "--icon" in sys.argv)
    else:
        sys.exit(__doc__)
