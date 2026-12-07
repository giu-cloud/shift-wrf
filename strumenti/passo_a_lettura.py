"""Lettura del passo A (piano senza Fable, sezione 6; F26): guardia del mare aperto e rapporti di scia, senza radar.

    python strumenti/passo_a_lettura.py CARTELLA_GRIB PREFISSO USCITA

CARTELLA_GRIB contiene phoenician_<PREFISSO>_<scena>_<versione>_<dominio>.grb2 (release "passo-a"). Versioni lette:
normale e inviluppo (file a 1 km), 333m (file a 333 m, portato sulla griglia del 1 km normale).

Scritto il 7/12/2026 alle 18:30 UTC, prima di guardare i numeri:

1. Guardia del mare aperto. Oltre 30 km da terra, errore vettoriale medio del vento a 10 m contro l'analisi di ECMWF
   0,25° (passo 0 della corsa di quell'ora), meno l'errore della previsione di ECMWF da cui parte la scena (stessa ora).
   Due ore: corsa + 12 (3 ore di WRF, fine dell'avvio) e corsa + 18 (9 ore di WRF, fine del pezzo). **Decide corsa + 18**
   (il pezzo più vecchio, la scelta prudente); corsa + 12 si scrive accanto. Le analisi delle 06 e delle 18 vengono
   dalla corsa a taglio corto (scda) di ECMWF: è un giudice un po' più debole, lo si scrive. Esiti della sezione 6:
   entro +0,2 tiene; tra +0,2 e +0,5 esito 2; oltre +0,5 esito 3. Sulla versione normale; le altre accanto.
2. Rapporti di scia (misura B di strumenti/confronto_radar.py), dal modello solo: per ogni ora da corsa + 12 a + 18,
   riquadro fisso per le tre versioni, con la direzione dal vento della versione normale nell'anello 5-20 km
   dall'isola; rapporto = vento medio nel riquadro / vento medio tra 1,5 e 25 km dalle isole; accanto il fondo della
   scia (10° percentile). Media sulle ore, poi sulle scene. Regola di F26: se tra normale e inviluppo la differenza
   media (Salina, Lipari-Vulcano) è sotto 0,03, B1 darà con ogni probabilità "pari" per l'inviluppo.
"""
import datetime as dt
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import deriva_pezzi as dp  # noqa: E402
import confronto_radar as cr  # noqa: E402

SCENE = ["20250112_00", "20250301_12", "20250313_00", "20250524_00", "20251226_00", "20260508_00"]
VERSIONI = {"normale": "normale_1km", "inviluppo": "inviluppo_1km", "nudging": "nudging_1km", "333m": "333m_333m"}
GUARDIA = ("normale", "inviluppo", "nudging")


def scene_dai_file(cartella, prefisso):
    """Le scene sono quelle che hanno un file normale a 1 km (dal 7/12 sera: anche per B1)."""
    import re
    out = sorted({m.group(1) for f in os.listdir(cartella)
                  if (m := re.match(rf"phoenician_{prefisso}_(\d{{8}}_\d{{2}})_normale_1km\.grb2$", f))})
    return out or SCENE


def analisi(T):
    """Analisi ECMWF all'ora T: oper per 00/12, scda per 06/18."""
    if T.hour in (0, 12):
        return dp.vento_ecmwf(T, 0)
    d, hh = T.strftime("%Y%m%d"), T.strftime("%H")
    vecchio = dp.GOOGLE
    base = f"{dp.GOOGLE}/{d}/{hh}z/ifs/0p25/scda/{d}{hh}0000-0h-scda-fc"
    import eccodes as ec
    voci = [json.loads(x) for x in dp.prendi(base + ".index").decode().splitlines() if x.strip()]
    campi = {}
    for v in voci:
        if v.get("param") in ("10u", "10v") and v.get("levtype") == "sfc":
            buf = dp.prendi(base + ".grib2", int(v["_offset"]), int(v["_length"]))
            h = ec.codes_new_from_message(buf)
            ni, nj = ec.codes_get(h, "Ni"), ec.codes_get(h, "Nj")
            lat = ec.codes_get_array(h, "distinctLatitudes")
            lon = ec.codes_get_array(h, "distinctLongitudes")
            campi[v["param"]] = ec.codes_get_values(h).reshape(nj, ni)
            ec.codes_release(h)
    assert vecchio
    lon = np.where(lon > 180, lon - 360, lon)
    return lat, lon, campi["10u"], campi["10v"]


def guardia(cartella, prefisso):
    righe, maschera = [], None
    for scena in SCENE:
        corsa = dt.datetime.strptime(scena, "%Y%m%d_%H")
        for ore in (12, 18):
            T = corsa + dt.timedelta(hours=ore)
            r = {"scena": scena, "ore": ore}
            campi = {}
            for v in GUARDIA:
                f = os.path.join(cartella, f"phoenician_{prefisso}_{scena}_{v}_1km.grb2")
                try:
                    campi[v] = dp.leggi_pezzo(f, T)
                except Exception as e:  # noqa: BLE001
                    if os.path.exists(f):
                        r[f"nota_{v}"] = str(e)
            if "normale" not in campi:
                righe.append(r)
                continue
            lat, lon = campi["normale"][0], campi["normale"][1]
            if maschera is None:
                maschera = dp.largo(lat, lon)
            try:
                an = analisi(T)
                fc = dp.vento_ecmwf(corsa, ore)
            except Exception as e:  # noqa: BLE001  (un file di ECMWF che manca nella copia Google: la scena esce, scritto)
                r["nota_normale"] = f"ECMWF non trovato: {e}"
                righe.append(r)
                continue
            ua, va = (dp.interpola(an[0], an[1], an[k], lat, lon) for k in (2, 3))
            uf, vf = (dp.interpola(fc[0], fc[1], fc[k], lat, lon) for k in (2, 3))
            m = maschera
            r["punti"] = int(m.sum())
            r["vento_analisi"] = float(np.hypot(ua, va)[m].mean())
            r["ECMWF"] = float(np.hypot(uf - ua, vf - va)[m].mean())
            for v, (_, _, u, vv) in campi.items():
                r[v] = float(np.hypot(u - ua, vv - va)[m].mean())
                r[f"{v}_meno_ECMWF"] = r[v] - r["ECMWF"]
            righe.append(r)
            print(json.dumps(r), flush=True)
    return righe


def scie(cartella, prefisso):
    out = {}
    for scena in SCENE:
        corsa = dt.datetime.strptime(scena, "%Y%m%d_%H")
        ist = {}
        for v, suff in VERSIONI.items():
            f = os.path.join(cartella, f"phoenician_{prefisso}_{scena}_{suff}.grb2")
            if os.path.exists(f):
                ist[v] = cr.istanti_grib(f)
        if "normale" not in ist:
            continue
        per_ora = []
        griglia = None
        for ore in range(12, 19):
            T = corsa + dt.timedelta(hours=ore)
            if T not in ist["normale"]:
                continue
            glat, glon, un, vn = ist["normale"][T]
            # griglia di lavoro: quella del 1 km normale, ritagliata sulle Eolie (latitudini crescenti)
            if griglia is None:
                s, n, w, e = 38.0, 39.2, 13.9, 15.7
                jl = np.where((glat >= s) & (glat <= n))[0]
                il = np.where((glon >= w) & (glon <= e))[0]
                lat, lon = glat[jl], glon[il]
                ordine = np.argsort(lat)
                lat = lat[ordine]
                d_terra, d_isole, terra, _ = cr.distanze(lat, lon)
                zona = (d_isole <= 25) & (d_terra >= 1.5) & ~terra
                isole = cr.isole_pixel(lat, lon, terra)
                griglia = (jl, il, ordine, lat, lon, zona, isole, terra)
            jl, il, ordine, lat, lon, zona, isole, terra = griglia

            def ritaglia(campo, glat_, glon_):
                return cr.bilineare(glat_, glon_, campo, lat, lon)
            u0, v0 = ritaglia(un, glat, glon), ritaglia(vn, glat, glon)
            riquadri = cr.riquadri_scia(lat, lon, isole, u0, v0)
            r_ora = {}
            for v, I in ist.items():
                if T not in I:
                    continue
                gl, go, u, vv = I[T]
                f = np.hypot(ritaglia(u, gl, go), ritaglia(vv, gl, go))
                f[terra] = np.nan
                zi = zona & np.isfinite(f)
                if zi.sum() < 100:
                    media = float(np.nanmean(f[zona & np.isfinite(np.hypot(u0, v0))]))  # 333 m piccolo: media del normale
                else:
                    media = float(np.nanmean(f[zi]))
                r_ora[v] = cr.misura_b(f, f, riquadri, media, media)
            per_ora.append(r_ora)
        # media sulle ore
        sc = {}
        for v in ist:
            for isola in cr.ISOLE:
                vals = [(o[v][isola]["campo"], o[v][isola]["fondo_campo"]) for o in per_ora if v in o and isola in o[v]]
                if vals:
                    sc.setdefault(v, {})[isola] = {"rapporto": float(np.mean([a for a, _ in vals])),
                                                   "fondo": float(np.mean([b for _, b in vals])), "ore": len(vals)}
        out[scena] = sc
        print(scena, json.dumps(sc), flush=True)
    return out


def main():
    cartella, prefisso, uscita = sys.argv[1], sys.argv[2], sys.argv[3]
    os.makedirs(uscita, exist_ok=True)
    global SCENE
    SCENE = scene_dai_file(cartella, prefisso)
    g = guardia(cartella, prefisso)
    s = scie(cartella, prefisso)
    json.dump({"guardia": g, "scie": s}, open(os.path.join(uscita, "passo_a.json"), "w"), indent=1)
    md = [f"# Passo A ({prefisso}): guardia del mare aperto e rapporti di scia", "",
          "## Guardia del mare aperto", "",
          "Oltre 30 km da terra. Errore vettoriale medio (m/s) contro l'analisi di ECMWF 0,25°; \"− ECMWF\" = errore di "
          "Phoenician meno quello della previsione di ECMWF della stessa ora.", "",
          "| Scena | Ora | Vento (analisi) | ECMWF | normale | inviluppo | nudging | normale − ECMWF | inviluppo − ECMWF | nudging − ECMWF |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in g:
        if "ECMWF" not in r:
            md.append(f"| {r['scena']} | +{r['ore']} | manca: {r.get('nota_normale', '')} |||||| ")
            continue
        nan = float("nan")
        md.append(f"| {r['scena']} | +{r['ore']} | {r['vento_analisi']:.2f} | {r['ECMWF']:.2f} | {r['normale']:.2f} | "
                  f"{r.get('inviluppo', nan):.2f} | {r.get('nudging', nan):.2f} | {r['normale_meno_ECMWF']:+.2f} | "
                  f"{r.get('inviluppo_meno_ECMWF', nan):+.2f} | {r.get('nudging_meno_ECMWF', nan):+.2f} |")
    esiti = {}
    for ore in (12, 18):
        x = [r["normale_meno_ECMWF"] for r in g if r["ore"] == ore and "normale_meno_ECMWF" in r]
        y = [r["inviluppo_meno_ECMWF"] for r in g if r["ore"] == ore and "inviluppo_meno_ECMWF" in r]
        z = [r["nudging_meno_ECMWF"] for r in g if r["ore"] == ore and "nudging_meno_ECMWF" in r]
        if x:
            mx = float(np.mean(x))
            esiti[ore] = mx
            md.append(f"| **media** | +{ore} | | | | | | **{mx:+.2f}** ({len(x)} scene) | "
                      f"{float(np.mean(y)) if y else float('nan'):+.2f} | {float(np.mean(z)) if z else float('nan'):+.2f} |")
            if z:
                md.append(f"| media senza la scena peggiore (normale) | +{ore} | | | | | | "
                          f"{float(np.mean(sorted(x)[:-1])) if len(x) > 1 else float('nan'):+.2f} | | |")
    if 18 in esiti:
        x = esiti[18]
        es = "1 (tiene)" if x <= 0.2 else ("2 (avanti, scritto in testa; il nudging è già in B1)" if x <= 0.5
                                         else "3 (fermi: errore nella catena)")
        md += ["", f"- **Esito, a corsa + 18 (decide): {es}** — {x:+.2f} m/s."]
    if 12 in esiti:
        md.append(f"- A corsa + 12, accanto: {esiti[12]:+.2f} m/s.")
    md += ["", "## Rapporti di scia (misura B, solo modello)", "",
           "Media sulle ore da corsa + 12 a + 18. Rapporto / fondo della scia (10° percentile). Riquadro fisso per le "
           "tre versioni, direzione dal vento della versione normale.", ""]
    isole = ["Salina", "Lipari-Vulcano", "Alicudi", "Filicudi", "Panarea", "Stromboli"]
    md += ["| Scena | Versione | " + " | ".join(isole) + " |", "|---|---|" + "---|" * len(isole)]
    for scena, sc in s.items():
        for v in VERSIONI:
            if v in sc:
                md.append(f"| {scena} | {v} | " + " | ".join(
                    f"{sc[v][i]['rapporto']:.2f} / {sc[v][i]['fondo']:.2f}" if i in sc[v] else "—" for i in isole) + " |")
    diffs = []
    for sc in s.values():
        for i in ("Salina", "Lipari-Vulcano"):
            if "normale" in sc and "inviluppo" in sc and i in sc["normale"] and i in sc["inviluppo"]:
                diffs.append(abs(sc["normale"][i]["rapporto"] - sc["inviluppo"][i]["rapporto"]))
    if diffs:
        d = float(np.mean(diffs))
        md += ["", f"- Differenza media |normale − inviluppo| (Salina, Lipari-Vulcano, {len(diffs)} coppie): **{d:.3f}**. "
               + ("Sotto 0,03: B1 darà con ogni probabilità \"pari\" per l'inviluppo (F26); si fa lo stesso." if d < 0.03
                  else "Da 0,03 in su: le versioni sono diverse abbastanza da poterle distinguere.")]
    testo = "\n".join(md) + "\n"
    open(os.path.join(uscita, "passo_a.md"), "w").write(testo)
    print(testo)


if __name__ == "__main__":
    main()
