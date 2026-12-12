"""La previsione piena da guardare sul telefono (decisione di Giano, 9/12/2026: radar_confronto_giano_09_12.md; F90.7).

    python strumenti/mappe_previsione.py AREA CORSA CARTELLA_GRIB USCITA

AREA: eolie (Phoenician 1 km) oppure tirreno-sud (Phoenician 3 km, finestra da Marettimo a Stromboli).
Per ogni ora della corsa (dove due pezzi si toccano vale il pezzo dopo): un'immagine trasparente in proiezione di
Mercatore (per Leaflet) con la forza in nodi e le frecce, per Phoenician e per ECMWF 0,1° della stessa corsa (ogni 3 ore,
le ore in mezzo interpolate); più una griglia piccola di valori (nodi e direzione) per leggere un punto toccandolo.
Scrive USCITA/<area>/indice.json, USCITA/<area>/<modello>/<AAAAMMGGHH>.png e .json.
"""
import datetime as dt
import glob
import json
import os
import re
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402

NODI = 1.943844
VMAX = 40.0  # nodi, scala fissa per tutte le ore e tutti i modelli
FINESTRE = {
    "eolie": {"riq": (38.06, 39.03, 14.16, 15.54), "ris": "1km", "nome": "Phoenician 1 km", "px_km": 8.0, "freccia_km": 5.0},
    # dal 10/12 il 3 km di ogni giorno è quello che gira insieme al 1 km del golfo (area di calcolo tirreno-sud-palermo)
    "tirreno-sud": {"riq": (36.6, 39.05, 11.75, 15.75), "ris": "3km", "nome": "Phoenician 3 km", "px_km": 3.0, "freccia_km": 9.0,
                    "dati": "tirreno-sud-palermo", "pezzi": 5},
    # 9/12/2026: il 1 km sul golfo di Palermo, innestato nel 3 km largo (area di calcolo tirreno-sud-palermo)
    "golfo-palermo": {"riq": (37.97, 38.44, 12.99, 13.70), "ris": "1km", "nome": "Phoenician 1 km", "px_km": 8.0, "freccia_km": 3.0,
                      "dati": "tirreno-sud-palermo", "pezzi": 5},
    # Kothon a 333 m sul golfo (area di calcolo palermo, terzo dominio), per la regata del 13/12
    "kothon-palermo": {"riq": (38.045, 38.228, 13.295, 13.585), "ris": "333m", "nome": "Kothon 333 m", "px_km": 24.0, "freccia_km": 1.0,
                       "dati": "palermo", "pezzi": 2},
    # Kothon più largo (Giano 9/12 20:27: "con un po' di intorno"): da Isola delle Femmine a Capo Zafferano, fino a 38,31 N
    # 10/12 sera (Giano): più largo a ovest e a sud, per le montagne; l'area di calcolo passa a palermo-ampio
    "kothon-golfo": {"riq": (37.925, 38.32, 13.025, 13.62), "ris": "333m", "nome": "Kothon 333 m", "px_km": 24.0, "freccia_km": 1.0,
                     "dati": "palermo-largo", "pezzi": 4},
}
# per il flusso: area dei file, maglia, pezzi minimi di una corsa intera
for _k, _v in FINESTRE.items():
    _v.setdefault("dati", _k)
    _v.setdefault("pezzi", 6 if _k == "eolie" else 4)


def merc(lat):
    return np.degrees(np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)))


def inv_merc(y):
    return np.degrees(2 * np.arctan(np.exp(np.radians(y))) - np.pi / 2)


def griglia(riq, px_km):
    s, n, w, e = riq
    nx = int((e - w) * 111.2 * np.cos(np.radians((s + n) / 2)) * px_km)
    ys, yn = merc(s), merc(n)
    ny = int(nx * (yn - ys) / (e - w))
    lon = np.linspace(w, e, nx)
    lat = inv_merc(np.linspace(yn, ys, ny))  # dall'alto in basso, come un'immagine
    return lat, lon


def uv(istanti, t, lat, lon):
    tempi = sorted(istanti)
    prima = [x for x in tempi if x <= t]
    dopo = [x for x in tempi if x >= t]
    if not prima or not dopo:
        return None
    t0, t1 = prima[-1], dopo[0]
    p = 0.0 if t1 == t0 else (t - t0).total_seconds() / (t1 - t0).total_seconds()
    out = []
    for c in (2, 3):
        a = cr.bilineare(istanti[t0][0], istanti[t0][1], istanti[t0][c], lat, lon)
        b = cr.bilineare(istanti[t1][0], istanti[t1][1], istanti[t1][c], lat, lon)
        out.append(a + p * (b - a))
    return out


# La scala di Windy (Giano 12/12: "la scala a cui sono abituati tutti"); in Windy è in m/s, qui in nodi
_WINDY_MS = [(0, (98, 113, 183)), (1, (57, 97, 159)), (3, (74, 148, 169)), (5, (77, 141, 123)), (7, (83, 165, 83)),
             (9, (53, 159, 53)), (11, (167, 157, 81)), (13, (159, 127, 58)), (15, (161, 108, 92)), (17, (129, 58, 78)),
             (19, (175, 80, 136)), (21, (117, 74, 147)), (24, (109, 97, 163)), (27, (68, 105, 141)), (29, (92, 144, 152)),
             (36, (125, 68, 165))]
SCALA_SHIFT = [(ms * 1.943844, col) for ms, col in _WINDY_MS]  # nome rimasto: la usano anche le altre funzioni
ALFA_MARE, ALFA_TERRA = 205, 40  # 12/12: più pieno, i colori di Windy si leggono veri  # come Shift sul mare (0,55-0,6); sulla terra appena un velo, il rilievo si vede


def terra_fine(lat, lon):
    """Quanto di ogni pixel è terra (0-1), da WorldCover e dal rilievo Copernicus a 30 m, così il velo sul mare segue
    la costa vera (file in DATI_COSTA: copdem.npz,worldcover.npz). Senza i file, la maschera grossa di global_land_mask."""
    file = os.environ.get("DATI_COSTA", "")
    if file:
        try:
            from scipy.ndimage import gaussian_filter, map_coordinates
            dem_p, wc_p = file.split(",")
            d, w = np.load(dem_p), np.load(wc_p)
            s0, o0, p = float(d["sud"]), float(d["ovest"]), float(d["passo"])
            r0, r1 = max(int((lat.min() - 0.05 - s0) / p), 0), int((lat.max() + 0.05 - s0) / p)
            c0, c1 = max(int((lon.min() - 0.05 - o0) / p), 0), int((lon.max() + 0.05 - o0) / p)
            q = d["quota"][r0:r1, c0:c1]
            cl = w["classe"][r0:r1, c0:c1]
            acqua = (((cl == 80) | (cl == 0)) & (q <= 1)).astype(np.float32)
            passo_px = (lon[-1] - lon[0]) / (len(lon) - 1) / p
            fa = gaussian_filter(acqua, max(0.5, passo_px / 2.0))
            RR, CC = np.meshgrid((lat - (s0 + r0 * p)) / p - 0.5, (lon - (o0 + c0 * p)) / p - 0.5, indexing="ij")
            return 1.0 - np.clip(map_coordinates(fa, [RR, CC], order=1, mode="nearest"), 0, 1)
        except Exception as e:  # noqa: BLE001
            print("costa fine non riuscita:", e, flush=True)
    from global_land_mask import globe
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    return globe.is_land(LA, LO).astype(np.float32)


def immagine(u, v, terra, lat, lon, freccia_px, percorso):
    from PIL import Image
    f = np.hypot(u, v) * NODI
    ok = np.isfinite(f)
    nodi = np.array([k for k, _ in SCALA_SHIFT], float)
    rgba = np.zeros(f.shape + (4,), np.uint8)
    for c in range(3):
        rgba[..., c] = np.interp(np.where(ok, f, 0), nodi, [col[c] for _, col in SCALA_SHIFT]).astype(np.uint8)
    rgba[..., 3] = np.where(ok, ALFA_MARE + (ALFA_TERRA - ALFA_MARE) * terra, 0).astype(np.uint8)
    # riga 0 dell'immagine = nord
    Image.fromarray(rgba[::-1] if lat[0] < lat[-1] else rgba, "RGBA").save(percorso, optimize=True)
    if not freccia_px:  # le frecce le disegna la pagina, più fitte quando si ingrandisce (Giano, 9/12)
        return
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    ny, nx = f.shape
    fig = plt.figure(figsize=(nx / 100, ny / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_axis_off()
    s = max(4, int(freccia_px))
    jj, ii = np.mgrid[s // 2:ny:s, s // 2:nx:s]
    uu, vv = u[jj, ii], v[jj, ii]
    ok = np.isfinite(uu)
    ln = np.hypot(uu, vv)
    with np.errstate(all="ignore"):
        dx, dy = uu / ln, -vv / ln  # verso dove soffia; l'asse y dell'immagine va in giù
    ax.quiver(ii[ok], jj[ok], dx[ok], dy[ok], color="black", alpha=0.7, scale=1 / (s * 0.7), scale_units="xy",
              width=0.0022 * 1000 / nx, headwidth=4, headlength=4.5, pivot="middle")
    ax.set_xlim(0, nx); ax.set_ylim(ny, 0)
    fig.savefig(percorso, transparent=True)
    plt.close(fig)
    im = Image.open(percorso).convert("RGBA")
    im.quantize(colors=128, method=Image.Quantize.FASTOCTREE).save(percorso, optimize=True)


def valori(u, v, lat, lon, passo, percorso, raffica=None):
    """Griglia rada per leggere un punto: nodi interi e direzione di provenienza in gradi (e la raffica, se c'è)."""
    s = passo
    la, lo = lat[::s], lon[::s]
    uu, vv = u[::s, ::s], v[::s, ::s]
    n = np.round(np.hypot(uu, vv) * NODI)
    d = np.round((np.degrees(np.arctan2(-uu, -vv)) + 360) % 360)
    intero = lambda a: [[None if not np.isfinite(x) else int(x) for x in r] for r in a]  # noqa: E731
    out = {"lat": [round(float(x), 4) for x in la], "lon": [round(float(x), 4) for x in lo], "nodi": intero(n), "da": intero(d)}
    if raffica is not None:
        out["raffica"] = intero(np.round(raffica[::s, ::s] * NODI))
    json.dump(out, open(percorso, "w"), separators=(",", ":"))


def raffiche_grib(percorso):
    """{datetime: (glat, glon, raffica, zeri)} dalla raffica a 10 m (0/2/22) di un GRIB di Phoenician, se c'è."""
    import eccodes as ecc
    tutti = {}
    with open(percorso, "rb") as f:
        while True:
            h = ecc.codes_grib_new_from_file(f)
            if h is None:
                break
            if (ecc.codes_get(h, "parameterCategory"), ecc.codes_get(h, "parameterNumber")) == (2, 22):
                rif = dt.datetime.strptime(f"{ecc.codes_get(h, 'dataDate')}{ecc.codes_get(h, 'dataTime'):04d}", "%Y%m%d%H%M")
                t = rif + dt.timedelta(minutes=ecc.codes_get(h, "forecastTime"))
                ni, nj = ecc.codes_get(h, "Ni"), ecc.codes_get(h, "Nj")
                glat, glon = ecc.codes_get_array(h, "distinctLatitudes"), ecc.codes_get_array(h, "distinctLongitudes")
                if ecc.codes_get(h, "jScansPositively") == 0:
                    glat = np.sort(glat)[::-1]
                g = ecc.codes_get_values(h).reshape(nj, ni)
                tutti[t] = (glat, glon, g, np.zeros_like(g))
            ecc.codes_release(h)
    return tutti


def raffica_ecmwf(corsa, passo):
    """Raffica a 10 m di ECMWF 0,1° (massima nelle ore prima del passo), se la copia Google la ha. None se no."""
    import eccodes as ecc
    from deriva_pezzi import prendi, GOOGLE
    d, hh = corsa.strftime("%Y%m%d"), corsa.strftime("%H")
    base = f"{GOOGLE}/{d}/{hh}z/ifs/0p1/oper/{d}{hh}0000-{passo}h-oper-fc-sfc"
    for v in (json.loads(x) for x in prendi(base + ".index").decode().splitlines() if x.strip()):
        if v.get("param") in ("10fg", "fg10", "i10fg", "10fg3", "10fg6"):
            h = ecc.codes_new_from_message(prendi(base + ".grib2", int(v["_offset"]), int(v["_length"])))
            ni, nj = ecc.codes_get(h, "Ni"), ecc.codes_get(h, "Nj")
            lat, lon = ecc.codes_get_array(h, "distinctLatitudes"), ecc.codes_get_array(h, "distinctLongitudes")
            g = ecc.codes_get_values(h).reshape(nj, ni)
            ecc.codes_release(h)
            lon = np.where(lon > 180, lon - 360, lon)
            return (lat, lon, g, np.zeros_like(g))
    return None


def pezzi_area(area, corsa, cartella, ris):
    """{inizio: file} dei pezzi di Phoenician della corsa."""
    out = {}
    for f in glob.glob(os.path.join(cartella, f"phoenician_{area}_{corsa}_h*_*_{ris}.grb2")):
        m = re.search(r"_h(\d+)_", os.path.basename(f))
        out[int(m.group(1))] = f
    return dict(sorted(out.items()))


def main():
    area, corsa, cartella, uscita = sys.argv[1:5]
    cfg = FINESTRE[area]
    lat, lon = griglia(cfg["riq"], cfg["px_km"])
    terra = terra_fine(lat, lon)
    freccia_px = 0  # frecce nella pagina
    passo_val = max(1, int(round(cfg["px_km"] * {"1km": 1.0, "3km": 3.0, "333m": 0.333}[cfg["ris"]])))
    c0 = dt.datetime.strptime(corsa, "%Y%m%d_%H")
    # Phoenician: dove due pezzi si toccano vale il pezzo dopo
    ore, raff = {}, {}
    pezzi = pezzi_area(cfg["dati"], corsa, cartella, cfg["ris"])
    for inizio, f in pezzi.items():
        ist = cr.istanti_grib(f)
        rg = raffiche_grib(f)
        for t in sorted(ist):
            ore[t] = ist  # il pezzo dopo sovrascrive
            if t in rg:
                raff[t] = rg
            else:
                raff.pop(t, None)
    tempi = sorted(ore)
    if not tempi:
        sys.exit("nessun pezzo")
    # ECMWF 0,1° della stessa corsa, ogni 3 ore
    p0 = int((tempi[0] - c0).total_seconds() // 3600 // 3 * 3)
    p1 = int(-(-(tempi[-1] - c0).total_seconds() // 3600 // 3) * 3)
    ec, ecr = {}, {}
    for p in range(p0, p1 + 1, 3):
        try:
            ec.update(cr.ecmwf_istanti(c0, [p], "0p1"))
        except Exception as e:  # noqa: BLE001
            print("ECMWF", p, e, flush=True)
        try:
            g = raffica_ecmwf(c0, p)
            if g is not None:
                ecr[c0 + dt.timedelta(hours=p)] = g
        except Exception as e:  # noqa: BLE001
            print("ECMWF raffica", p, e, flush=True)
    base = os.path.join(uscita, area)
    for m in ("phoenician", "ecmwf", "raffica", "ecmwf_raffica"):
        os.makedirs(os.path.join(base, m), exist_ok=True)
    fatte = []
    dentro = None  # dove i dati ci sono davvero (la pagina mette lì sopra questa finestra e sotto le altre)
    quarti = any(t.minute for t in tempi)  # Kothon esce ogni 15 minuti: un'immagine per ogni istante, con i minuti nel nome
    for t in tempi:
        nome = t.strftime("%Y%m%d%H%M" if quarti else "%Y%m%d%H")
        r = uv({t: ore[t][t]}, t, lat, lon)
        if r is None:
            continue
        if dentro is None:
            ok = np.isfinite(r[0])
            if ok.any():
                jj, ii = np.where(ok)
                la = [float(lat[jj.min()]), float(lat[jj.max()])]
                dentro = [[round(min(la), 4), round(float(lon[ii.min()]), 4)], [round(max(la), 4), round(float(lon[ii.max()]), 4)]]
        immagine(r[0], r[1], terra, lat, lon, freccia_px, os.path.join(base, "phoenician", nome + ".png"))
        g = uv({t: raff[t][t]}, t, lat, lon) if t in raff else None
        if g is not None:
            immagine(g[0], g[1], terra, lat, lon, freccia_px, os.path.join(base, "raffica", nome + ".png"))
        valori(r[0], r[1], lat, lon, passo_val, os.path.join(base, "phoenician", nome + ".json"), g[0] if g is not None else None)
        voce = {"ora": t.strftime("%Y-%m-%dT%H:%M:00Z"), "file": nome, "ecmwf": False, "ecmwf_interpolato": False,
                "raffica": g is not None, "ecmwf_raffica": False}
        if ec:
            re_ = uv(ec, t, lat, lon)
            if re_ is not None:
                immagine(re_[0], re_[1], terra, lat, lon, freccia_px, os.path.join(base, "ecmwf", nome + ".png"))
                # la raffica di ECMWF è la massima delle ore prima: per ogni istante si prende quella del passo dopo
                ge = None
                dopo = [x for x in sorted(ecr) if x >= t]
                if dopo and (dopo[0] - t).total_seconds() < 3 * 3600:
                    ge = uv({dopo[0]: ecr[dopo[0]]}, dopo[0], lat, lon)
                if ge is not None:
                    immagine(ge[0], ge[1], terra, lat, lon, freccia_px, os.path.join(base, "ecmwf_raffica", nome + ".png"))
                    voce["ecmwf_raffica"] = True
                valori(re_[0], re_[1], lat, lon, passo_val, os.path.join(base, "ecmwf", nome + ".json"), ge[0] if ge is not None else None)
                voce["ecmwf"] = True
                voce["ecmwf_interpolato"] = t not in ec
        fatte.append(voce)
        print(nome, flush=True)
    s, n, w, e = cfg["riq"]
    json.dump({"area": area, "nome": cfg["nome"], "corsa": c0.strftime("%Y-%m-%dT%H:00Z"), "corsa_id": corsa, "pezzi": len(pezzi),
               "confini": [[s, w], [n, e]], "dati": dentro or [[s, w], [n, e]], "nodi_max_scala": VMAX, "ore": fatte,
               "modelli": [{"chiave": "phoenician", "nome": cfg["nome"]}, {"chiave": "ecmwf", "nome": "ECMWF 0,1° (la stessa corsa)"}],
               "fatto": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ")},
              open(os.path.join(base, "indice.json"), "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
