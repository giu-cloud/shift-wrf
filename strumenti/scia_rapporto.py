"""Il rapporto di scia su tutte le isole, il rumore del radar dalle isole finte, le soglie tarate alla cieca
(F64, `modello_meteo/eventi_pochi_fable_08_12.md` sezione 4, 8/12/2026).

    python strumenti/scia_rapporto.py ELENCO.json RADAR_DIR GRIB_DIR PREFISSO1KM USCITA [--ecmwf] [--prefissok P]

1. RAPPORTO DI SCIA: per ogni isola e scena con fondo del radar ≥ 4 m/s, vento medio nel riquadro sottovento (quello del
   conto corretto) diviso il vento medio dei due fianchi; su radar e su ogni campo, se ognuno dei tre riquadri ha almeno
   il 60 % di celle valide. Numero: errore medio assoluto del rapporto del campo contro quello del radar.
2. ISOLE FINTE: isole di 2 km di raggio messe in mare aperto (centro ad almeno 15 km da ogni terra), stessi riquadri e
   stessa direzione (vento del prodotto nell'anello 5-20 km); fino a 5 per scena, a 20 km l'una dall'altra. Sul radar
   il rapporto dovrebbe essere 1: la sua deviazione standard è il RUMORE. Due campi che differiscono meno sono pari.
3. SOGLIE ALLA CIECA: gradini (0,70; 1,20), (0,75; 1,15), (0,80; 1,10). Per ogni gradino: eventi di ECMWF (prodotto e
   corsa) sulle isole e i canali veri, ed eventi del radar sulle isole finte (ombre); passa se tutti e due ≤ 2. Vale il
   gradino più largo che passa (scelta meccanica, fatta prima di contare i modelli fini). Se nessuno passa, restano
   le soglie di oggi (0,70; 1,20).
4. Con le soglie scelte: il conto degli eventi dei modelli (seconda riga).
5. KOTHON contro il chilometro (sezione 4.3): sulle coppie isola-scena dove tutti e due hanno il rapporto e
   differiscono più del rumore, quante volte Kothon è più vicino al radar. Passa con almeno due terzi di almeno 20 coppie.
"""
import datetime as dt
import glob
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import confronto_radar as cr  # noqa: E402
import eventi_ombre as eo  # noqa: E402

GRADINI = [(0.70, 1.20), (0.75, 1.15), (0.80, 1.10)]


def medie(f, b):
    out = []
    for k in ("scia", "sx", "dx"):
        m = b[k]
        n = int(m.sum())
        if n < 5:
            return None
        v = f[m & np.isfinite(f)]
        if len(v) / n < 0.6:
            return None
        out.append(v)
    return out


def rapporto(f, b):
    x = medie(f, b)
    if x is None:
        return None
    fianchi = (np.mean(x[1]) + np.mean(x[2])) / 2
    return {"rapporto": float(np.mean(x[0]) / fianchi), "fondo_scia": float(np.percentile(x[0], 10) / fianchi)}


def isole_finte(lat, lon, rad, quante=5, bordo_km=0.0):
    d_terra, _, terra, _ = cr.distanze(lat, lon)
    from scipy import ndimage
    dy, dx = abs(lat[1] - lat[0]) * 111.2, abs(lon[1] - lon[0]) * 111.2 * np.cos(np.radians(lat.mean()))
    # F66.7: distanza dal bordo del radar (celle di mare senza dato, e il bordo del riquadro)
    buco = ~np.isfinite(rad["ws"]) & (d_terra >= 1.5)
    buco[0, :] = buco[-1, :] = buco[:, 0] = buco[:, -1] = True
    d_bordo = ndimage.distance_transform_edt(~buco, sampling=(dy, dx))
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    cy, cx = 111.2, 111.2 * np.cos(np.radians(lat.mean()))
    mare = d_terra >= 1.5
    out, scelti = {}, []
    cand = [(j, i) for j in range(0, len(lat), 4) for i in range(0, len(lon), 4) if d_terra[j, i] >= 15 and d_bordo[j, i] >= bordo_km]
    cand.sort(key=lambda p: -d_terra[p])
    for j, i in cand:
        la0, lo0 = lat[j], lon[i]
        if any(np.hypot((la0 - a) * cy, (lo0 - b) * cx) < 20 for a, b in scelti):
            continue
        x, y, s, nn, ex, ey = eo.asse(LA, LO, la0, lo0, rad["mu"], rad["mv"], cx, cy)
        isola = np.hypot(x, y) <= 2
        smax, nmin, nmax = s[isola].max(), nn[isola].min() - 1, nn[isola].max() + 1
        w = nmax - nmin
        lungo = (s >= smax + 2) & (s <= smax + 15)
        b = {"scia": lungo & (nn >= nmin) & (nn <= nmax) & mare, "sx": lungo & (nn > nmax) & (nn <= nmax + w) & mare,
             "dx": lungo & (nn < nmin) & (nn >= nmin - w) & mare}
        if medie(rad["ws"], b) is None:
            continue
        scelti.append((la0, lo0))
        out[f"finta {len(scelti)}"] = b
        if len(scelti) >= quante:
            break
    return out


def stretto(f, rad, lat, lon, nome_isola):
    """F66.9: riquadro sottovento largo quanto l'isola, girato entro ±30° verso il minimo del radar; fianchi uguali."""
    return None


def riquadri_stretti(lat, lon, rad):
    d_terra, _, terra, _ = cr.distanze(lat, lon)
    isole = cr.isole_pixel(lat, lon, terra)
    LA, LO = np.meshgrid(lat, lon, indexing="ij")
    cy, cx = 111.2, 111.2 * np.cos(np.radians(lat.mean()))
    mare = d_terra >= 1.5
    out = {}
    for nome, m in isole.items():
        x, y, s0, nn0, ex, ey = eo.asse(LA, LO, LA[m].mean(), LO[m].mean(), rad["mu"], rad["mv"], cx, cy)
        a0 = np.arctan2(ey, ex)
        migliore = None
        for dg in range(-30, 31, 5):
            a = a0 + np.radians(dg)
            ux, uy = np.cos(a), np.sin(a)
            s, nn = x * ux + y * uy, -x * uy + y * ux
            smax, nmin, nmax = s[m].max(), nn[m].min(), nn[m].max()
            w = nmax - nmin
            lungo = (s >= smax + 2) & (s <= smax + 15)
            b = {"scia": lungo & (nn >= nmin) & (nn <= nmax) & mare, "sx": lungo & (nn > nmax) & (nn <= nmax + w) & mare,
                 "dx": lungo & (nn < nmin) & (nn >= nmin - w) & mare}
            r = rapporto(rad["ws"], b)
            if r and (migliore is None or r["rapporto"] < migliore[0]):
                migliore = (r["rapporto"], dg, b)
        if migliore:
            out[nome] = migliore
    return out


def main():
    a = sys.argv
    elenco, radar_dir, grib_dir, p1, uscita = a[1:6]
    con_ecmwf = "--ecmwf" in a
    bordo = float(a[a.index("--bordo") + 1]) if "--bordo" in a else 0.0
    pk = a[a.index("--prefissok") + 1] if "--prefissok" in a else "k12"
    tessere = a[a.index("--tessere") + 1].split(",") if "--tessere" in a else []
    os.makedirs(uscita, exist_ok=True)
    scene = []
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
        box, zona = eo.riquadri(lat, lon, rad)
        ok = zona & np.isfinite(rad["ws"])
        fondo = float(np.mean(rad["ws"][ok])) if ok.sum() > 50 else float("nan")
        campi = {"radar": rad["ws"], "ECMWF del prodotto": np.hypot(rad["mu"], rad["mv"])}
        for nome, file in (("Phoenician 1 km", f"phoenician_{p1}_{nc}_normale_1km.grb2"),
                           ("Phoenician 3 km", f"phoenician_{p1}_{nc}_normale_3km.grb2"),
                           ("Kothon 333 m", f"phoenician_{pk}_{nc}_333m_333m.grb2"),
                           ("ICON-2I", f"icon-2i_{corsa:%Y%m%d%H}.grb2")):
            p = os.path.join(grib_dir, file)
            if os.path.exists(p):
                g = cr.forza_al_tempo(cr.istanti_grib(p), t, lat, lon)
                if g is not None:
                    campi[nome] = g
        # F75.6: Kothon dalle tessere (più il riquadro vecchio di k12, se c'è): i pezzi si uniscono, la media dove si toccano
        if tessere:
            pezzi = [os.path.join(grib_dir, f"phoenician_k12_{nc}_333m_333m.grb2")]
            for et in tessere:
                pezzi += sorted(glob.glob(os.path.join(grib_dir, f"phoenician_{et}_{nc}_333m-*_333m.grb2")))
            campi_k = []
            for p in pezzi:
                if os.path.exists(p):
                    g = cr.forza_al_tempo(cr.istanti_grib(p), t, lat, lon)
                    if g is not None:
                        campi_k.append(g)
            if campi_k:
                with np.errstate(all="ignore"):
                    campi["Kothon 333 m"] = np.nanmean(np.stack(campi_k), axis=0)
                print(nc, "Kothon da", len(campi_k), "pezzi", flush=True)
        if con_ecmwf:
            ore = (t - corsa).total_seconds() / 3600
            p0 = int(ore // 3 * 3)
            try:
                ris = "0p25" if corsa < dt.datetime(2026, 10, 21) else "0p1"
                campi["ECMWF della corsa"] = cr.forza_al_tempo(cr.ecmwf_istanti(corsa, [p0, p0 + 3], ris), t, lat, lon)
            except Exception as e:  # noqa: BLE001
                print(f"ECMWF {nc}: {e}")
        finte = isole_finte(lat, lon, rad, bordo_km=bordo)
        sc_out = {"scena": t.strftime("%Y-%m-%d %H:%M"), "fondo": fondo, "rapporti": {}, "finte": {}, "box": box, "campi": campi,
                  "stretti": {}}
        for nome, (rmin, dg, b) in riquadri_stretti(lat, lon, rad).items():
            sc_out["stretti"][nome] = {"gradi": dg, **{k: rapporto(f, b) for k, f in campi.items()}}
        for nome, (tipo, b) in box.items():
            if tipo != "ombra":
                continue
            sc_out["rapporti"][nome] = {k: rapporto(f, b) for k, f in campi.items()}
        for nome, b in finte.items():
            sc_out["finte"][nome] = rapporto(rad["ws"], b)
            sc_out["finte"][nome]["box"] = b
        scene.append(sc_out)
        print(t, f"fondo {fondo:.1f}", len(finte), "isole finte", flush=True)
    valide = [s for s in scene if s["fondo"] >= 4.0]
    # 2. rumore
    finti = [v["rapporto"] for s in valide for v in s["finte"].values()]
    rumore = float(np.std(finti)) if len(finti) > 2 else float("nan")
    # 3. soglie alla cieca
    gradini = []
    for so, sa in GRADINI:
        eo.OMBRA, eo.ACCEL = so, sa
        n_ec = 0
        for s in valide:
            for k in ("ECMWF del prodotto", "ECMWF della corsa"):
                if k in s["campi"]:
                    n_ec += sum(1 for r in eo.eventi(s["campi"][k], s["box"]).values() if r.get("evento"))
        n_finte = sum(1 for s in valide for v in s["finte"].values() if v["fondo_scia"] < so)
        gradini.append({"ombra": so, "accel": sa, "eventi_ecmwf": n_ec, "eventi_finte_radar": n_finte,
                        "passa": n_ec <= 2 and n_finte <= 2})
    passati = [g for g in gradini if g["passa"]]
    scelto = passati[-1] if passati else gradini[0]
    eo.OMBRA, eo.ACCEL = scelto["ombra"], scelto["accel"]
    # 1. errore del rapporto
    nomi = sorted({k for s in valide for r in s["rapporti"].values() for k in r if k != "radar"})
    errori = {}
    for k in nomi:
        d = [abs(r[k]["rapporto"] - r["radar"]["rapporto"]) for s in valide for r in s["rapporti"].values()
             if r.get("radar") and r.get(k)]
        errori[k] = (float(np.mean(d)) if d else float("nan"), len(d))
    # 4. eventi con le soglie scelte
    righe_eventi = []
    for s in valide:
        s["eventi"] = {k: eo.eventi(f, s["box"]) for k, f in s["campi"].items()}
    righe_eventi = eo.conto(valide, [k for k in nomi])
    # F66.8: la riga sulle stesse coppie per tutti (quelle dove c'è ICON-2I)
    stesse = {}
    for k in nomi:
        d = [abs(r[k]["rapporto"] - r["radar"]["rapporto"]) for s in valide for r in s["rapporti"].values()
             if r.get("radar") and r.get(k) and r.get("ICON-2I")]
        stesse[k] = (float(np.mean(d)) if d else float("nan"), len(d))
    # F66.9: il riquadro stretto verso il minimo del radar
    st = {}
    for k in ["radar"] + nomi:
        d = [abs(r[k]["rapporto"] - (1.0 if k == "radar" else r["radar"]["rapporto"])) for s in valide
             for r in s["stretti"].values() if r.get("radar") and r.get(k)]
        st[k] = (float(np.mean(d)) if d else float("nan"), len(d))
    larga = [abs(r["radar"]["rapporto"] - 1) for s in valide for r in s["rapporti"].values() if r.get("radar")]
    # 5. Kothon contro il chilometro
    kp = kv = 0
    for s in valide:
        for r in s["rapporti"].values():
            R, K, U = r.get("radar"), r.get("Kothon 333 m"), r.get("Phoenician 1 km")
            if R and K and U and abs(K["rapporto"] - U["rapporto"]) > rumore:
                kp += 1
                kv += abs(K["rapporto"] - R["rapporto"]) < abs(U["rapporto"] - R["rapporto"])
    coppie_k = []
    for s in valide:
        for isola, r in s["rapporti"].items():
            R, K, U = r.get("radar"), r.get("Kothon 333 m"), r.get("Phoenician 1 km")
            if R and K and U:
                coppie_k.append({"scena": s["scena"], "isola": isola, "radar": round(R["rapporto"], 3), "kothon": round(K["rapporto"], 3),
                                 "km": round(U["rapporto"], 3), "contata": abs(K["rapporto"] - U["rapporto"]) > rumore,
                                 "kothon_piu_vicino": abs(K["rapporto"] - R["rapporto"]) < abs(U["rapporto"] - R["rapporto"])})
    json.dump({"rumore": rumore, "coppie": coppie_k}, open(os.path.join(uscita, "kothon_coppie.json"), "w"), indent=1, ensure_ascii=False)
    if kp < 20:
        esito_k = f"in mezzo (meno di 20 coppie contate: {kp})"
    elif kv / kp >= 2 / 3:
        esito_k = "passa"
    elif kv / kp <= 0.5:
        esito_k = "non passa"
    else:
        esito_k = "in mezzo"
    md = ["# Rapporto di scia, rumore del radar, soglie alla cieca (F64)", "",
          f"Scene con fondo ≥ 4 m/s: {len(valide)} su {len(scene)}. Isole finte valide: {len(finti)}.", "",
          f"**Rumore del radar** (deviazione standard del rapporto sulle isole finte): **{rumore:.3f}**"
          + (f" (media {np.mean(finti):.3f})" if finti else ""), "",
          "## Soglie alla cieca", "", "| ombra | accelerazione | eventi ECMWF | eventi radar sulle isole finte | passa |",
          "|---|---|---|---|---|"]
    md += [f"| {g['ombra']:.2f} | {g['accel']:.2f} | {g['eventi_ecmwf']} | {g['eventi_finte_radar']} | {'sì' if g['passa'] else 'no'} |"
           for g in gradini]
    md += ["", f"**Scelte:** {scelto['ombra']:.2f} e {scelto['accel']:.2f}" + ("" if passati else " (nessun gradino passa: restano quelle di oggi)"), "",
           "## Rapporto di scia: errore contro il radar (media dei valori assoluti, coppie isola-scena)", "",
           "| campo | errore | coppie |", "|---|---|---|"]
    md += [f"| {k} | {e:.3f} | {n} |" for k, (e, n) in errori.items()]
    md += ["", f"Due campi che differiscono meno del rumore ({rumore:.3f}) sono pari.", "",
           "**Sulle stesse coppie per tutti** (quelle dove c'è ICON-2I, F66.8):", "", "| campo | errore | coppie |", "|---|---|---|"]
    md += [f"| {k} | {e:.3f} | {n} |" for k, (e, n) in stesse.items()]
    md += ["", "**Il riquadro stretto verso il minimo del radar** (F66.9): largo quanto l'isola, girato entro ±30° dove il radar "
           "ha il vento più basso; fianchi uguali.", "",
           f"- Il radar si scosta da 1: riquadro di sempre {np.mean(larga) if larga else float('nan'):.3f} ({len(larga)} coppie); "
           f"riquadro stretto {st['radar'][0]:.3f} ({st['radar'][1]} coppie).", "",
           "| campo | errore contro il radar, riquadro stretto | coppie |", "|---|---|---|"]
    md += [f"| {k} | {e:.3f} | {n} |" for k, (e, n) in st.items() if k != "radar"]
    md += ["",
           "## Eventi con le soglie scelte (seconda riga)", "",
           "| campo | riquadri guardati | eventi radar | presi | mancati | inventati | disegnati | presi / radar | inventati / disegnati | lunghezze |",
           "|---|---|---|---|---|---|---|---|---|---|"] + righe_eventi
    md += ["", f"## Kothon contro il chilometro (sezione 4.3)", "",
           f"Coppie in cui differiscono più del rumore: {kp}; Kothon più vicino al radar: {kv}. **Esito: {esito_k}.**", "",
           "## Per scena", ""]
    for s in scene:
        md.append(f"- {s['scena']} (fondo {s['fondo']:.1f} m/s): " + "; ".join(
            f"{n.replace('ombra ', '')}: " + ", ".join(f"{k.split()[0] if k != 'radar' else 'radar'}"
                                                         f"{(' ' + k.split()[-2] + k.split()[-1]) if k.startswith('Phoenician') or k.startswith('Kothon') else ''}"
                                                         f" {v['rapporto']:.2f}" for k, v in r.items() if v)
            for n, r in s["rapporti"].items()))
    testo = "\n".join(md) + "\n"
    open(os.path.join(uscita, "scia.md"), "w").write(testo)
    pulito = [{"scena": s["scena"], "fondo": s["fondo"], "rapporti": s["rapporti"],
               "finte": {k: {"rapporto": v["rapporto"], "fondo_scia": v["fondo_scia"]} for k, v in s["finte"].items()}}
              for s in scene]
    json.dump({"rumore": rumore, "gradini": gradini, "scelto": scelto, "errori": errori, "kothon": [kp, kv, esito_k],
               "scene": pulito}, open(os.path.join(uscita, "scia.json"), "w"), indent=1, default=float)
    print(testo)


if __name__ == "__main__":
    main()
