"""Sonda: ci sono i dati del vento del mareografo ISPRA di Ginostra (2024 - febbraio 2025)? (F18)

    python sonda_ginostra.py > ginostra.md

Prova tre strade e scrive che cosa trova: il portale www.mareografico.it (pagina e script, per trovare
l'interfaccia dei dati), il punto SPARQL di dati.isprambiente.it (Linked ISPRA, rete RMN, colonne WS e WD),
e il server del JRC (TAD, dispositivo ISPRA-02).
"""
import json
import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "giu-cloud-shift-wrf-sonda"}


def prendi(url, dati=None, accetta=None, timeout=60):
    h = dict(UA)
    if accetta:
        h["Accept"] = accetta
    req = urllib.request.Request(url, data=dati, headers=h)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def main():
    out = ["# Sonda Ginostra", ""]
    # 1. portale
    for url in ("https://www.mareografico.it/", "https://www.mareografico.it/it/stazioni.html"):
        try:
            st, b = prendi(url)
            t = b.decode("utf-8", "replace")
            out.append(f"- {url}: {st}, {len(b)} byte; 'Ginostra' {t.lower().count('ginostra')} volte")
            for m in sorted(set(re.findall(r'(?:src|href)="([^"]+\.js[^"]*)"', t)))[:10]:
                out.append(f"  - script: {m}")
            for m in sorted(set(re.findall(r'["\'](/?(?:api|data|dati|ws|rest)[^"\']{0,80})["\']', t)))[:20]:
                out.append(f"  - possibile interfaccia: {m}")
        except Exception as e:
            out.append(f"- {url}: errore {e}")
    # 2. SPARQL
    q = """SELECT DISTINCT ?s ?p ?o WHERE { ?s ?p ?o . FILTER(isLiteral(?o) && CONTAINS(LCASE(STR(?o)), "ginostra")) } LIMIT 40"""
    for ep in ("https://dati.isprambiente.it/sparql", "http://dati.isprambiente.it/sparql"):
        try:
            url = ep + "?" + urllib.parse.urlencode({"query": q, "format": "application/sparql-results+json"})
            st, b = prendi(url, accetta="application/sparql-results+json", timeout=120)
            res = json.loads(b)["results"]["bindings"]
            out.append(f"- SPARQL {ep}: {st}, {len(res)} risultati")
            for r in res[:40]:
                out.append(f"  - {r['s']['value']} | {r['p']['value']} | {r['o']['value'][:100]}")
            break
        except Exception as e:
            out.append(f"- SPARQL {ep}: errore {e}")
    # 3. JRC TAD
    try:
        st, b = prendi("https://webcritech.jrc.ec.europa.eu/TAD_server/Device/37")
        t = b.decode("utf-8", "replace")
        m = re.findall(r"(Wind[^<]{0,60})", t)
        out.append(f"- JRC TAD ISPRA-02: {st}; righe con 'Wind': {m[:5]}")
    except Exception as e:
        out.append(f"- JRC TAD: errore {e}")
    print("\n".join(out))


if __name__ == "__main__":
    main()
