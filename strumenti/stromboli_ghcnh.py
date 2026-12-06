"""Ultimo tentativo sui dati di Stromboli e Salina nell'archivio GHCNh di NOAA (richiesta F10)."""
import sys, urllib.request
GH = "https://www.ncei.noaa.gov/oa/global-historical-climatology-network/hourly"
righe = ["# Stromboli e Salina in GHCNh", "", "| Stazione | Anno | Righe | Con vento | Ore tipiche |", "|---|---|---|---|---|"]
for codice, nome in (("ITM00016416", "Isola Stromboli"), ("ITM00016415", "Isola Salina")):
    for anno in (2024, 2025, 2026):
        testo = None
        for url in (f"{GH}/access/by-year/{anno}/psv/GHCNh_{codice}_{anno}.psv",
                    f"{GH}/access/by-year/{anno}/GHCNh_{codice}_{anno}.psv"):
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "shift-wrf"}), timeout=120) as r:
                    testo = r.read().decode("latin-1")
                break
            except Exception:
                continue
        if not testo or "|" not in testo.splitlines()[0]:
            righe.append(f"| {nome} | {anno} | 0 | 0 | |")
            continue
        linee = testo.splitlines()
        testa = linee[0].split("|")
        iv = testa.index("wind_speed") if "wind_speed" in testa else None
        ih = testa.index("Hour") if "Hour" in testa else None
        con, ore = 0, {}
        for l in linee[1:]:
            c = l.split("|")
            if iv is not None and len(c) > iv and c[iv].strip() not in ("", "-9999"):
                con += 1
                if ih is not None:
                    ore[c[ih]] = ore.get(c[ih], 0) + 1
        tip = ", ".join(sorted(ore, key=lambda k: -ore[k])[:8])
        righe.append(f"| {nome} | {anno} | {len(linee) - 1} | {con} | {tip} |")
open(sys.argv[1], "w").write("\n".join(righe) + "\n")
print("\n".join(righe))
