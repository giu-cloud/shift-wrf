"""Sonda sui dati aperti ECMWF: che cosa c'è, quanto pesa, quanto si scarica.

Scrive un rapporto in Markdown (primo argomento) e i dettagli in JSON (secondo).
Solo libreria standard, più eccodes e numpy per la prova di decodifica.
"""

import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import sys
import tempfile
import time
import urllib.request
import xml.etree.ElementTree as ET

BASE = "https://data.ecmwf.int/forecasts"
AWS = "https://ecmwf-forecasts.s3.eu-central-1.amazonaws.com"
UA = {"User-Agent": "giu-cloud-shift-wrf-sonda"}
RIQUADRO = (34.0, 42.5, 8.0, 19.5)  # sud, nord, ovest, est (prova)

righe = []
dati = {}


def scrivi(s=""):
    print(s, flush=True)
    righe.append(s)


def prendi(url, inizio=None, fine=None, timeout=120):
    req = urllib.request.Request(url, headers=UA)
    if inizio is not None:
        req.add_header("Range", f"bytes={inizio}-{fine}")
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def testa(url):
    req = urllib.request.Request(url, headers=UA, method="HEAD")
    with urllib.request.urlopen(req, timeout=60) as r:
        return int(r.headers.get("Content-Length", -1))


def collegamenti(url):
    html = prendi(url).decode("utf-8", "replace")
    nomi = []
    for h in re.findall(r'href="([^"]+)"', html):
        n = h.rstrip("/").split("/")[-1]
        if n and n not in nomi and not n.startswith("?"):
            nomi.append(n)
    return nomi


def leggi_indice(url):
    voci = []
    for riga in prendi(url).decode().splitlines():
        riga = riga.strip()
        if riga:
            voci.append(json.loads(riga))
    return voci


def riassumi_indice(voci):
    gruppi = {}
    for v in voci:
        chiave = (v.get("levtype", "?"), v.get("param", "?"))
        g = gruppi.setdefault(chiave, {"livelli": set(), "byte": 0, "n": 0})
        if "levelist" in v:
            g["livelli"].add(str(v["levelist"]))
        g["byte"] += int(v["_length"])
        g["n"] += 1
    return gruppi


def mb(x):
    return f"{x / 1e6:,.1f} MB".replace(",", ".")


def main():
    rapporto, dettagli = sys.argv[1], sys.argv[2]
    scrivi(f"# Sonda sui dati aperti ECMWF ({dt.datetime.utcnow():%Y-%m-%d %H:%M} UTC)")
    scrivi()

    # 1. Quanti giorni tiene il portale
    date = sorted(n for n in collegamenti(BASE + "/") if re.fullmatch(r"\d{8}", n))
    dati["date_portale"] = date
    scrivi("## 1. Giorni sul portale data.ecmwf.int")
    scrivi(f"- {len(date)} giorni: dal {date[0]} al {date[-1]}")
    scrivi()

    # 2. File dell'ultima corsa 00 completa a 0,1 e 0,25
    scrivi("## 2. File di una corsa (00z)")
    scelta = None
    for d in reversed(date):
        try:
            ris = collegamenti(f"{BASE}/{d}/00z/ifs/")
        except Exception:
            continue
        if "0p1" in ris:
            try:
                f01 = collegamenti(f"{BASE}/{d}/00z/ifs/0p1/oper/")
            except Exception:
                continue
            if any("-144h-" in f for f in f01):
                scelta = d
                break
    if scelta is None:
        scrivi("- nessuna corsa 00z completa a 0,1° trovata")
        scelta = date[-2]
    dati["corsa"] = scelta
    scrivi(f"- corsa scelta: {scelta} 00z")
    risoluzioni = collegamenti(f"{BASE}/{scelta}/00z/ifs/")
    scrivi(f"- risoluzioni IFS: {', '.join(risoluzioni)}")
    file_per_ris = {}
    for ris in ("0p1", "0p25"):
        try:
            nomi = collegamenti(f"{BASE}/{scelta}/00z/ifs/{ris}/oper/")
        except Exception as e:
            scrivi(f"- {ris}: errore {e}")
            continue
        file_per_ris[ris] = nomi
        esempi = [n for n in nomi if re.search(r"-(0|3|6)h-", n)]
        passi = sorted({int(m.group(1)) for n in nomi for m in [re.search(r"-(\d+)h-", n)] if m})
        scrivi(f"- {ris}: {len(nomi)} file; passi {passi[:6]} … {passi[-3:]} ({len(passi)} passi)")
        scrivi(f"  - esempi: {', '.join(esempi[:12])}")
    dati["file"] = file_per_ris
    scrivi()

    # 3. Indici: parametri, livelli e pesi
    scrivi("## 3. Contenuto dei file (dagli indici)")
    indici = {}
    for ris, nomi in file_per_ris.items():
        for passo in (0, 3, 54):
            for nome in nomi:
                if not nome.endswith(".index") or f"-{passo}h-" not in nome or "-fc" not in nome:
                    continue
                if "-oper-" not in nome:
                    continue
                url = f"{BASE}/{scelta}/00z/ifs/{ris}/oper/{nome}"
                try:
                    voci = leggi_indice(url)
                except Exception as e:
                    scrivi(f"- {nome}: errore {e}")
                    continue
                indici[f"{ris}/{nome}"] = voci
                tot = sum(int(v["_length"]) for v in voci)
                scrivi(f"### {ris} · {nome} · {len(voci)} campi · {mb(tot)}")
                if passo == 54:
                    continue
                gruppi = riassumi_indice(voci)
                scrivi("| tipo | parametro | livelli | campi | peso |")
                scrivi("|---|---|---|---|---|")
                for (lt, p), g in sorted(gruppi.items()):
                    liv = sorted(g["livelli"], key=lambda x: (len(x), x))
                    scrivi(f"| {lt} | {p} | {' '.join(liv) if liv else '-'} | {g['n']} | {mb(g['byte'])} |")
                scrivi()
    dati["indici"] = indici
    scrivi()

    # 4. Copia su AWS
    scrivi("## 4. Copia su AWS (ecmwf-forecasts)")
    try:
        xml = prendi(f"{AWS}/?list-type=2&delimiter=/")
        ns = {"s3": "http://s3.amazonaws.com/doc/2006-03-01/"}
        radice = ET.fromstring(xml)
        pref = [p.find("s3:Prefix", ns).text for p in radice.findall("s3:CommonPrefixes", ns)]
        date_aws = sorted(p.strip("/") for p in pref if re.fullmatch(r"\d{8}/", p))
        tronco = radice.find("s3:IsTruncated", ns).text
        scrivi(f"- cartelle di date: {len(date_aws)} (troncato: {tronco}); prima {date_aws[0]}, ultima {date_aws[-1]}")
        dati["date_aws_prime"] = date_aws[:5]
        dati["date_aws_ultime"] = date_aws[-5:]
        for d in (scelta, date_aws[-1]):
            xml = prendi(f"{AWS}/?list-type=2&delimiter=/&prefix={d}/00z/ifs/")
            r2 = ET.fromstring(xml)
            sub = [p.find("s3:Prefix", ns).text for p in r2.findall("s3:CommonPrefixes", ns)]
            scrivi(f"- {d}/00z/ifs/: {', '.join(sub) if sub else 'vuoto'}")
        # un giorno vecchio: c'è ancora lo 0p25?
        vecchio = (dt.date.today() - dt.timedelta(days=60)).strftime("%Y%m%d")
        xml = prendi(f"{AWS}/?list-type=2&delimiter=/&prefix={vecchio}/00z/ifs/")
        r3 = ET.fromstring(xml)
        sub = [p.find("s3:Prefix", ns).text for p in r3.findall("s3:CommonPrefixes", ns)]
        scrivi(f"- {vecchio} (60 giorni fa)/00z/ifs/: {', '.join(sub) if sub else 'vuoto'}")
        dal20ott = "20261021"
        xml = prendi(f"{AWS}/?list-type=2&delimiter=/&prefix={dal20ott}/00z/ifs/")
        r4 = ET.fromstring(xml)
        sub = [p.find("s3:Prefix", ns).text for p in r4.findall("s3:CommonPrefixes", ns)]
        scrivi(f"- {dal20ott}/00z/ifs/: {', '.join(sub) if sub else 'vuoto'}")
    except Exception as e:
        scrivi(f"- errore: {e}")
    scrivi()

    # 5. Velocità di scaricamento
    scrivi("## 5. Velocità di scaricamento (dal runner)")
    candidati = [k for k in indici if k.startswith("0p1/") and "-3h-" in k]
    if not candidati:
        candidati = [k for k in indici if "-3h-" in k]
    pesante = max(candidati, key=lambda k: sum(int(v["_length"]) for v in indici[k])) if candidati else None
    if pesante:
        ris, nome = pesante.split("/", 1)
        grib = nome.replace(".index", ".grib2")
        voci = sorted(indici[pesante], key=lambda v: int(v["_offset"]))
        for etichetta, base in (("portale", f"{BASE}/{scelta}/00z/ifs/{ris}/oper/{grib}"),
                                ("AWS", f"{AWS}/{scelta}/00z/ifs/{ris}/oper/{grib}")):
            # 40 campi, uno per richiesta, 8 alla volta
            prove = voci[:40]
            t0 = time.time()
            tot = 0
            try:
                with cf.ThreadPoolExecutor(8) as ex:
                    fut = [ex.submit(prendi, base, int(v["_offset"]), int(v["_offset"]) + int(v["_length"]) - 1) for v in prove]
                    for f in fut:
                        tot += len(f.result())
                dtm = time.time() - t0
                scrivi(f"- {etichetta}: {len(prove)} campi, {mb(tot)} in {dtm:.1f} s → {tot / dtm / 1e6:.1f} MB/s (8 richieste insieme)")
                dati[f"velocita_{etichetta}"] = tot / dtm / 1e6
            except Exception as e:
                scrivi(f"- {etichetta}: errore {e}")
    scrivi()

    # 6. Decodifica e ritaglio di campi veri
    scrivi("## 6. Decodifica e ritaglio di campi veri (riquadro 34-42,5 N, 8-19,5 E)")
    try:
        import eccodes as ec
        sys.path.insert(0, os.path.dirname(__file__))
        from ritaglio import ritaglia_messaggio
        for chiave in sorted(k for k in indici if "-0h-" in k or "-3h-" in k):
            ris, nome = chiave.split("/", 1)
            grib = nome.replace(".index", ".grib2")
            url = f"{BASE}/{scelta}/00z/ifs/{ris}/oper/{grib}"
            visti = set()
            scelte = []
            for v in indici[chiave]:
                k2 = (v.get("levtype"), v.get("param"))
                if k2 in visti:
                    continue
                visti.add(k2)
                scelte.append(v)
            tot_g = tot_r = 0
            n = 0
            esempi = []
            for v in scelte[:60]:
                buf = prendi(url, int(v["_offset"]), int(v["_offset"]) + int(v["_length"]) - 1)
                gid = ec.codes_new_from_message(buf)
                nuovo = ritaglia_messaggio(gid, *RIQUADRO)
                ritagliato = ec.codes_get_message(nuovo)
                tot_g += len(buf)
                tot_r += len(ritagliato)
                n += 1
                if len(esempi) < 4:
                    esempi.append(f"{v.get('param')}/{v.get('levtype')}: {ec.codes_get(gid, 'Ni')}×{ec.codes_get(gid, 'Nj')}, "
                                  f"{ec.codes_get(gid, 'packingType')}, {ec.codes_get(gid, 'bitsPerValue')} bit, "
                                  f"{len(buf) / 1e6:.2f} MB → {len(ritagliato) / 1e3:.1f} kB")
                ec.codes_release(nuovo)
                ec.codes_release(gid)
            if n:
                scrivi(f"- {chiave}: {n} campi diversi, globali {mb(tot_g)}, ritagliati {tot_r / 1e3:.0f} kB "
                       f"(rapporto {tot_g / max(tot_r, 1):.0f}:1)")
                for e in esempi:
                    scrivi(f"  - {e}")
    except Exception as e:
        scrivi(f"- errore: {e!r}")
    scrivi()

    with open(rapporto, "w") as f:
        f.write("\n".join(righe) + "\n")
    with open(dettagli, "w") as f:
        json.dump(dati, f, indent=1, default=str)


if __name__ == "__main__":
    main()
