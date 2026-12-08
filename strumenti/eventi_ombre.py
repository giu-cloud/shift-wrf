"""Il conto delle ombre e delle accelerazioni (F58.2, 8/12/2026): il giudice per evento, scritto prima dei numeri.

    python strumenti/eventi_ombre.py ELENCO.json RADAR_DIR GRIB_DIR USCITA [--solo-radar] [--ecmwf]

Regole (Fable, F58.2), uguali per il radar e per ogni campo, sulla griglia del radar:
- vento di fondo: la media del campo tra 1,5 e 25 km dalle Eolie (come la misura B); un evento si guarda solo se il
  vento di fondo del radar è almeno 4 m/s e il radar copre almeno il 60 % del riquadro;
- OMBRA dietro un'isola: nel riquadro di scia della misura B (da 2 a 15 km sottovento, largo l'isola più 1 km per
  lato, direzione dal vento ECMWF del prodotto nell'anello 5-20 km), il 10° percentile diviso il vento di fondo
  sotto 0,7. LUNGHEZZA: lungo l'asse sottovento (fascia di ±1,5 km dal centro dell'isola, a passi di 1 km dal bordo),
  la distanza dal bordo dell'isola alla prima fascia con media ≥ 0,8 del fondo (oltre 30 km: "oltre 30");
- ACCELERAZIONE: il 90° percentile diviso il vento di fondo sopra 1,2, in due tipi di riquadro:
  * canali: Salina/Lipari-Vulcano, Filicudi/Salina, Panarea/Stromboli, Lipari-Vulcano/Sicilia (le celle tra le due
    terre: somma delle distanze dalle due non oltre la distanza tra loro più 3 km). Il canale Lipari-Vulcano (meno di
    1 km) il radar non lo vede: escluso, scritto;
  * lati delle isole: le celle tra 1,5 e 5 km dall'isola, accanto (lungo il vento dentro l'isola) e fuori dalla sua
    larghezza di traverso, a sinistra e a destra;
- sempre ad almeno 1,5 km da ogni terra (sotto, il radar non si usa).
Per ogni campo: presi (evento nel radar e nel campo), mancati (nel radar sì, nel campo no), inventati (nel campo sì,
nel radar no), solo dove anche il campo copre almeno il 60 % del riquadro. Per le ombre prese, la differenza di
lunghezza. Con --solo-radar si contano solo gli eventi del radar (il controllo di F58.2 prima dei modelli).
"""
import datetime as dt
import json
import os
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(__file__))
import confronto_radar as cr  # noqa: E402

CANALI = [("Salina", "Lipari-Vulcano"), ("Filicudi", "Salina"), ("Panarea", "Stromboli"), ("Lipari-Vulcano", "Sicilia")]
OMBRA, RIPRESA, ACCEL, COPERTURA, FONDO_MIN = 0.7, 0.8, 1.2, 0.6, 4.0


def riquadri(lat, lon, rad):
    """Tutti i riquadri degli eventi per questa scena: {nome: (tipo, maschera, info)}."""
    d_terra, d_isole, terra, _ = cr.distanze(lat, lon)
    isole = cr.isole_pixel(lat, lon, terra)
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    cy = 111.2
    cx = 111.2 * np.cos(np.radians(lat.mean()))
    dy, dx = abs(lat[1] - lat[0]) * cy, abs(lon[1] - lon[0]) * cx
    mare = d_terra >= 1.5
    out = {}
    scie = cr.riquadri_scia(lat, lon, isole, rad["mu"], rad["mv"])
    dist = {n: ndimage.distance_transform_edt(~m, sampling=(dy, dx)) for n, m in isole.items()}
    sicilia = terra & (LA < 38.33)
    if sicilia.any():
        dist["Sicilia"] = ndimage.distance_transform_edt(~sicilia, sampling=(dy, dx))
        isole_e_sicilia = dict(isole, Sicilia=sicilia)
    else:
        isole_e_sicilia = dict(isole)
    for nome, m in isole.items():
        la0, lo0 = LA[m].mean(), LO[m].mean()
        x, y = (LO - lo0) * cx, (LA - la0) * cy
        r = np.hypot(x, y)
        anello = (r >= 5) & (r <= 20) & np.isfinite(rad["mu"])
        eu, ev = float(np.nanmean(rad["mu"][anello])), float(np.nanmean(rad["mv"][anello]))
        k = np.hypot(eu, ev)
        ex, ey = eu / k, ev / k
        s, nn = x * ex + y * ey, -x * ey + y * ex
        smin, smax, nmin, nmax = s[m].min(), s[m].max(), nn[m].min(), nn[m].max()
        nc = (nmin + nmax) / 2
        if nome in scie:
            out[f"ombra {nome}"] = ("ombra", scie[nome] & mare,
                                    {"s": s, "nn": nn, "smax": smax, "nc": nc, "mare": mare})
        accanto = (dist[nome] >= 1.5) & (dist[nome] <= 5) & (s >= smin) & (s <= smax) & mare
        out[f"lato sinistro {nome}"] = ("accel", accanto & (nn > nmax), {})
        out[f"lato destro {nome}"] = ("accel", accanto & (nn < nmin), {})
    for a, b in CANALI:
        if a not in isole_e_sicilia or b not in isole_e_sicilia:
            continue
        gap = float(np.min(dist[b][isole_e_sicilia[a]]))
        tra = (dist[a] + dist[b] <= gap + 3) & mare
        if a == "Lipari-Vulcano" and b == "Sicilia":
            tra &= LA < 38.42
        out[f"canale {a}/{b}"] = ("accel", tra, {})
    zona = (d_isole >= 1.5) & (d_isole <= 25) & mare
    return out, zona


def lunghezza(f, fondo, info):
    s, nn, smax, nc, mare = info["s"], info["nn"], info["smax"], info["nc"], info["mare"]
    fascia = (np.abs(nn - nc) <= 1.5) & mare & np.isfinite(f)
    for k in range(2, 31):
        sel = fascia & (s >= smax + k - 1) & (s < smax + k)
        if sel.sum() == 0:
            return None  # senza dati: lunghezza non nota
        if np.mean(f[sel]) >= RIPRESA * fondo:
            return float(k)
    return 31.0  # oltre 30


def eventi(f, box, zona):
    """Per un campo (2D sulla griglia del radar): {nome: dict} con valore, evento sì/no, copertura."""
    ok = zona & np.isfinite(f)
    fondo = float(np.mean(f[ok])) if ok.sum() > 50 else np.nan
    out = {}
    for nome, (tipo, m, info) in box.items():
        n = int(m.sum())
        if n < 5:
            continue
        v = f[m & np.isfinite(f)]
        cop = len(v) / n
        r = {"tipo": tipo, "copertura": cop, "fondo": fondo, "celle": n}
        if cop >= COPERTURA and np.isfinite(fondo) and fondo > 0:
            if tipo == "ombra":
                r["valore"] = float(np.percentile(v, 10) / fondo)
                r["evento"] = r["valore"] < OMBRA
                if r["evento"]:
                    r["lunghezza_km"] = lunghezza(f, fondo, info)
            else:
                r["valore"] = float(np.percentile(v, 90) / fondo)
                r["evento"] = r["valore"] > ACCEL
        out[nome] = r
    return out


def main():
    elenco, radar_dir, grib_dir, uscita = sys.argv[1:5]
    solo_radar, con_ecmwf = "--solo-radar" in sys.argv, "--ecmwf" in sys.argv
    os.makedirs(uscita, exist_ok=True)
    lista = json.load(open(elenco))
    tutte = []
    for sc in lista:
        quando = dt.datetime.strptime(sc["ora"], "%Y-%m-%d %H:%M")
        c = sc["corsa"].split()
        corsa = dt.datetime.strptime(c[0] + c[1][:2], "%Y-%m-%d%H")
        nc = corsa.strftime("%Y%m%d_%H")
        try:
            rad = cr.passaggio(radar_dir, quando)
        except LookupError as e:
            print(e)
            continue
        lat, lon, t = rad["lat"], rad["lon"], rad["ora"]
        box, zona = riquadri(lat, lon, rad)
        campi = {"radar": rad["ws"]}
        if not solo_radar:
            campi["ECMWF del prodotto"] = np.hypot(rad["mu"], rad["mv"])
            for nome, file in (("Phoenician 1 km", f"phoenician_b1_12_{nc}_normale_1km.grb2"),
                               ("Kothon 333 m", f"phoenician_k12_{nc}_333m_333m.grb2")):
                p = os.path.join(grib_dir, file)
                if os.path.exists(p):
                    g = cr.forza_al_tempo(cr.istanti_grib(p), t, lat, lon)
                    if g is not None:
                        campi[nome] = g
            if con_ecmwf:
                ore = (t - corsa).total_seconds() / 3600
                p0 = int(ore // 3 * 3)
                try:
                    ist = cr.ecmwf_istanti(corsa, [p0, p0 + 3], "0p25" if corsa < dt.datetime(2026, 10, 21) else "0p1")
                    campi["ECMWF della corsa"] = cr.forza_al_tempo(ist, t, lat, lon)
                except Exception as e:  # noqa: BLE001
                    print(f"ECMWF {nc}: {e}")
        ev = {k: eventi(v, box, zona) for k, v in campi.items()}
        fondo_radar = next(iter(ev["radar"].values()))["fondo"] if ev["radar"] else np.nan
        tutte.append({"scena": t.strftime("%Y-%m-%d %H:%M"), "corsa": nc, "fondo_radar": fondo_radar, "eventi": ev})
        nr = sum(1 for r in ev["radar"].values() if r.get("evento")) if fondo_radar >= FONDO_MIN else 0
        print(t, f"fondo radar {fondo_radar:.1f} m/s", "eventi radar:", nr,
              [k for k, r in ev["radar"].items() if r.get("evento")] if fondo_radar >= FONDO_MIN else "(fondo sotto 4)",
              flush=True)
    json.dump(tutte, open(os.path.join(uscita, "eventi.json"), "w"), indent=1, default=float)
    # conto
    md = ["# Il conto delle ombre e delle accelerazioni (F58.2)", ""]
    valide = [s for s in tutte if s["fondo_radar"] >= FONDO_MIN]
    md.append(f"Scene con vento di fondo del radar ≥ 4 m/s: {len(valide)} su {len(tutte)}.")
    tot = {"ombra": 0, "accel": 0}
    for s in valide:
        for r in s["eventi"]["radar"].values():
            if r.get("evento"):
                tot[r["tipo"]] += 1
    md.append(f"**Eventi nel radar: {tot['ombra']} ombre, {tot['accel']} accelerazioni, {sum(tot.values())} in tutto.**")
    if not solo_radar:
        md += ["", "| campo | riquadri guardati | eventi radar | presi | mancati | inventati | disegnati | presi / radar | inventati / disegnati | ombre prese: lunghezza campo − radar (km, mediana) |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        nomi = sorted({k for s in valide for k in s["eventi"] if k != "radar"})
        for nome in nomi:
            g = p_ = m_ = i_ = 0
            dl = []
            for s in valide:
                R, F = s["eventi"]["radar"], s["eventi"].get(nome, {})
                for k, r in R.items():
                    f = F.get(k)
                    if "evento" not in r or not f or "evento" not in f:
                        continue
                    g += 1
                    if r["evento"] and f["evento"]:
                        p_ += 1
                        if r["tipo"] == "ombra" and r.get("lunghezza_km") and f.get("lunghezza_km"):
                            dl.append(f["lunghezza_km"] - r["lunghezza_km"])
                    elif r["evento"]:
                        m_ += 1
                    elif f["evento"]:
                        i_ += 1
            er, dis = p_ + m_, p_ + i_
            md.append(f"| {nome} | {g} | {er} | {p_} | {m_} | {i_} | {dis} | "
                      f"{p_ / er if er else float('nan'):.2f} | {i_ / dis if dis else float('nan'):.2f} | "
                      f"{np.median(dl) if dl else float('nan'):+.1f} ({len(dl)}) |")
    md += ["", "## Per scena (radar)", ""]
    for s in tutte:
        ev = [f"{k} {r['valore']:.2f}" + (f" ({r['lunghezza_km']:.0f} km)" if r.get('lunghezza_km') else "")
              for k, r in s["eventi"]["radar"].items() if r.get("evento")]
        md.append(f"- {s['scena']} (fondo {s['fondo_radar']:.1f} m/s): " + ("; ".join(ev) if ev else "nessuno"))
    testo = "\n".join(md) + "\n"
    open(os.path.join(uscita, "eventi.md"), "w").write(testo)
    print(testo)


if __name__ == "__main__":
    main()
