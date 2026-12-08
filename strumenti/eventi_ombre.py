"""Il conto delle ombre e delle accelerazioni, CORRETTO (F59.2, `modello_meteo/kothon_eolie_fable_08_12.md` sez. 2,
8/12/2026). Uguale per il radar e per ogni campo, sulla griglia del radar.

    python strumenti/eventi_ombre.py ELENCO.json RADAR_DIR GRIB_DIR USCITA [--solo-radar] [--ecmwf] [--giudice]
           [--prefisso1km P] [--prefissok P]

Prima versione (F58.2, 8/12 mattina): fondo = media su 25 km, più i lati delle isole. Difetto: ECMWF a 0,25°, senza
isole, "prendeva" 5 eventi e ne "inventava" 7-12 (i gradienti larghi contati come ombre). Questa versione misura ogni
evento contro il mare ACCANTO:
- OMBRA: riquadro di scia della misura B (da 2 a 15 km sottovento, largo l'isola più 1 km per lato, direzione dal
  vento ECMWF del prodotto nell'anello 5-20 km); due fianchi, stessa distanza sottovento e stessa larghezza, subito a
  destra e a sinistra. Rapporto = 10° percentile della scia / media dei due fianchi. Ombra se sotto 0,7 e i due fianchi
  non differiscono tra loro di più del 30 %. LUNGHEZZA: a passi di 1 km sottovento, la fascia centrale (±1,5 km) contro
  le stesse fasce dei fianchi; fin dove il rapporto resta sotto 0,8 (oltre 30 km: 31).
- ACCELERAZIONE IN UN CANALE: le celle tra le due terre (somma delle distanze ≤ distanza tra loro + 3 km); due
  riquadri in mare libero sulla linea del vento, uno sopravvento e uno sottovento al canale (dischi di 3 km, a 8-20 km
  dal centro del canale, il primo con l'80 % delle celle in mare libero). Rapporto = media del canale / media dei due.
  Accelerazione se sopra 1,2.
- I lati delle isole non si contano più (F59 parla solo di ombre e canali).
- Vento di fondo (media tra 1,5 e 25 km dalle Eolie) del radar almeno 4 m/s; il radar copre almeno il 60 % di ogni
  riquadro usato; lo stesso per il campo.
Con --giudice si conta solo ECMWF (del prodotto e, con --ecmwf, della corsa): la prova del giudice (al massimo 2
eventi sulle 12 scene; se no, fermi).
"""
import datetime as dt
import json
import os
import sys

import numpy as np
from scipy import ndimage

sys.path.insert(0, os.path.dirname(__file__))
import confronto_radar as cr  # noqa: E402

CANALI = [("Salina", "Lipari-Vulcano"), ("Filicudi", "Salina"), ("Panarea", "Stromboli"), ("Lipari-Vulcano", "Sicilia"),
          ("Lipari-Vulcano", "Panarea")]
OMBRA, RIPRESA, ACCEL, COPERTURA, FONDO_MIN, FIANCHI = 0.7, 0.8, 1.2, 0.6, 4.0, 0.3


def asse(LA, LO, la0, lo0, mu, mv, cx, cy):
    x, y = (LO - lo0) * cx, (LA - la0) * cy
    r = np.hypot(x, y)
    anello = (r >= 5) & (r <= 20) & np.isfinite(mu)
    eu, ev = float(np.nanmean(mu[anello])), float(np.nanmean(mv[anello]))
    k = np.hypot(eu, ev)
    ex, ey = eu / k, ev / k
    return x, y, x * ex + y * ey, -x * ey + y * ex, ex, ey


def riquadri(lat, lon, rad):
    d_terra, d_isole, terra, _ = cr.distanze(lat, lon)
    isole = cr.isole_pixel(lat, lon, terra)
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    cy, cx = 111.2, 111.2 * np.cos(np.radians(lat.mean()))
    dy, dx = abs(lat[1] - lat[0]) * cy, abs(lon[1] - lon[0]) * cx
    mare = d_terra >= 1.5
    out = {}
    for nome, m in isole.items():
        x, y, s, nn, ex, ey = asse(LA, LO, LA[m].mean(), LO[m].mean(), rad["mu"], rad["mv"], cx, cy)
        smax, nmin, nmax = s[m].max(), nn[m].min() - 1, nn[m].max() + 1
        w = nmax - nmin
        lungo = (s >= smax + 2) & (s <= smax + 15)
        out[f"ombra {nome}"] = ("ombra", {
            "scia": lungo & (nn >= nmin) & (nn <= nmax) & mare,
            "sx": lungo & (nn > nmax) & (nn <= nmax + w) & mare,
            "dx": lungo & (nn < nmin) & (nn >= nmin - w) & mare,
            "s": s, "nn": nn, "smax": smax, "nc": (nmin + nmax) / 2, "w": w, "mare": mare})
    dist = {n: ndimage.distance_transform_edt(~m, sampling=(dy, dx)) for n, m in isole.items()}
    sicilia = terra & (LA < 38.33)
    terre = dict(isole)
    if sicilia.any():
        dist["Sicilia"] = ndimage.distance_transform_edt(~sicilia, sampling=(dy, dx))
        terre["Sicilia"] = sicilia
    for a, b in CANALI:
        if a not in terre or b not in terre:
            continue
        gap = float(np.min(dist[b][terre[a]]))
        tra = (dist[a] + dist[b] <= gap + 3) & mare
        if b == "Sicilia":
            tra &= LA < 38.42
        if tra.sum() < 5:
            continue
        la0, lo0 = LA[tra].mean(), LO[tra].mean()
        x, y, s, nn, ex, ey = asse(LA, LO, la0, lo0, rad["mu"], rad["mv"], cx, cy)
        fuori = {}
        for verso, segno in (("su", -1), ("giu", 1)):
            for d in range(8, 21, 2):
                disco = np.hypot(x - segno * d * ex, y - segno * d * ey) <= 3
                if disco.sum() > 0 and (disco & mare).sum() / disco.sum() >= 0.8 and not (disco & tra).any():
                    fuori[verso] = disco & mare
                    break
        if len(fuori) == 2:
            out[f"canale {a}/{b}"] = ("canale", {"canale": tra, "su": fuori["su"], "giu": fuori["giu"]})
    zona = (d_isole >= 1.5) & (d_isole <= 25) & mare
    return out, zona


def media_coperta(f, m):
    n = int(m.sum())
    if n < 5:
        return None
    v = f[m & np.isfinite(f)]
    return float(np.mean(v)) if len(v) / n >= COPERTURA else None


def lunghezza(f, b):
    s, nn, smax, nc, w, mare = b["s"], b["nn"], b["smax"], b["nc"], b["w"], b["mare"]
    ok = mare & np.isfinite(f)
    for k in range(2, 31):
        fascia = ok & (s >= smax + k - 1) & (s < smax + k)
        c = fascia & (np.abs(nn - nc) <= 1.5)
        lati = fascia & (np.abs(nn - nc) > w / 2) & (np.abs(nn - nc) <= w / 2 + w)
        if c.sum() == 0 or lati.sum() == 0:
            return None
        if np.mean(f[c]) / np.mean(f[lati]) >= RIPRESA:
            return float(k)
    return 31.0


def eventi(f, box):
    out = {}
    for nome, (tipo, b) in box.items():
        r = {"tipo": tipo}
        if tipo == "ombra":
            n = int(b["scia"].sum())
            v = f[b["scia"] & np.isfinite(f)]
            sx, dx = media_coperta(f, b["sx"]), media_coperta(f, b["dx"])
            if n >= 5 and len(v) / n >= COPERTURA and sx and dx:
                fianchi = (sx + dx) / 2
                r["fianchi_diversi"] = abs(sx - dx) / fianchi
                r["valore"] = float(np.percentile(v, 10) / fianchi)
                r["evento"] = bool(r["valore"] < OMBRA and r["fianchi_diversi"] <= FIANCHI)
                if r["evento"]:
                    r["lunghezza_km"] = lunghezza(f, b)
        else:
            c, su, giu = media_coperta(f, b["canale"]), media_coperta(f, b["su"]), media_coperta(f, b["giu"])
            if c and su and giu:
                r["valore"] = c / ((su + giu) / 2)
                r["evento"] = bool(r["valore"] > ACCEL)
        out[nome] = r
    return out


def conto(valide, nomi):
    righe = []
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
        righe.append(f"| {nome} | {g} | {er} | {p_} | {m_} | {i_} | {dis} | "
                     f"{p_ / er if er else float('nan'):.2f} | {i_ / dis if dis else float('nan'):.2f} | "
                     f"{np.median(dl) if dl else float('nan'):+.1f} ({len(dl)}) |")
    return righe


def main():
    a = sys.argv
    elenco, radar_dir, grib_dir, uscita = a[1:5]
    solo_radar, con_ecmwf, giudice = "--solo-radar" in a, "--ecmwf" in a, "--giudice" in a
    p1 = a[a.index("--prefisso1km") + 1] if "--prefisso1km" in a else "b1_12"
    pk = a[a.index("--prefissok") + 1] if "--prefissok" in a else "k12"
    os.makedirs(uscita, exist_ok=True)
    tutte = []
    for sc in json.load(open(elenco)):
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
            if not giudice:
                for nome, file in (("Phoenician 1 km", f"phoenician_{p1}_{nc}_normale_1km.grb2"),
                                   ("Phoenician 3 km", f"phoenician_{p1}_{nc}_normale_3km.grb2"),
                                   ("Kothon 333 m", f"phoenician_{pk}_{nc}_333m_333m.grb2")):
                    p = os.path.join(grib_dir, file)
                    if os.path.exists(p):
                        g = cr.forza_al_tempo(cr.istanti_grib(p), t, lat, lon)
                        if g is not None:
                            campi[nome] = g
            if con_ecmwf:
                ore = (t - corsa).total_seconds() / 3600
                p0 = int(ore // 3 * 3)
                try:
                    ris = "0p25" if corsa < dt.datetime(2026, 10, 21) else "0p1"
                    campi["ECMWF della corsa"] = cr.forza_al_tempo(cr.ecmwf_istanti(corsa, [p0, p0 + 3], ris), t, lat, lon)
                except Exception as e:  # noqa: BLE001
                    print(f"ECMWF {nc}: {e}")
        ok = zona & np.isfinite(rad["ws"])
        fondo = float(np.mean(rad["ws"][ok])) if ok.sum() > 50 else float("nan")
        ev = {k: eventi(v, box) for k, v in campi.items()}
        tutte.append({"scena": t.strftime("%Y-%m-%d %H:%M"), "corsa": nc, "fondo_radar": fondo, "eventi": ev})
        print(t, f"fondo {fondo:.1f}", {k: [n for n, r in e.items() if r.get("evento")] for k, e in ev.items()}, flush=True)
    json.dump(tutte, open(os.path.join(uscita, "eventi.json"), "w"), indent=1, default=float)
    valide = [s for s in tutte if s["fondo_radar"] >= FONDO_MIN]
    md = ["# Il conto delle ombre e delle accelerazioni, corretto (F59.2)", "",
          f"Scene con vento di fondo del radar ≥ 4 m/s: {len(valide)} su {len(tutte)}."]
    for nome in ["radar"] + sorted({k for s in valide for k in s["eventi"] if k != "radar"}):
        n = sum(1 for s in valide for r in s["eventi"].get(nome, {}).values() if r.get("evento"))
        md.append(f"- **Eventi di {nome}** (da soli, non confrontati): {n}")
    if giudice:
        ec = sum(1 for s in valide for k in ("ECMWF del prodotto", "ECMWF della corsa")
                 for r in s["eventi"].get(k, {}).values() if r.get("evento"))
        md.append(f"\n**Prova del giudice:** eventi di ECMWF in tutto {ec} → " + ("passa (al massimo 2)." if ec <= 2 else
                                                                                   "NON passa: fermi, i casi a Fable."))
    elif not solo_radar:
        md += ["", "| campo | riquadri guardati | eventi radar | presi | mancati | inventati | disegnati | presi / radar | "
               "inventati / disegnati | ombre prese: lunghezza campo − radar (km, mediana) |",
               "|---|---|---|---|---|---|---|---|---|---|"]
        md += conto(valide, sorted({k for s in valide for k in s["eventi"] if k != "radar"}))
    md += ["", "## Per scena", ""]
    for s in tutte:
        md.append(f"- {s['scena']} (fondo {s['fondo_radar']:.1f} m/s): " + "; ".join(
            f"{k}: " + (", ".join(f"{n} {r['valore']:.2f}" + (f" ({r['lunghezza_km']:.0f} km)" if r.get('lunghezza_km') else "")
                                  for n, r in e.items() if r.get("evento")) or "nessuno")
            for k, e in s["eventi"].items()))
    testo = "\n".join(md) + "\n"
    open(os.path.join(uscita, "eventi.md"), "w").write(testo)
    print(testo)


if __name__ == "__main__":
    main()
