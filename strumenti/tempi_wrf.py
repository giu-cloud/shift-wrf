"""Velocità vera di WRF dal registro rsl.error.0000 (passo 4).

    python tempi_wrf.py rsl.error.0000 SECONDI_TOTALI_WRF > tempi.md

Somma i "Timing for main" per dominio e i tempi di scrittura; ne ricava i minuti di
runner per ora di previsione e la costante in microsecondi per punto e per passo.
"""

import re
import sys

PUNTI = {1: 111 * 101 * 50, 2: 133 * 121 * 50, 3: 91 * 91 * 50}
PASSO = {1: 18.0, 2: 6.0, 3: 1.5}


def main():
    testo = open(sys.argv[1], errors="replace").read()
    totale = float(sys.argv[2]) if len(sys.argv) > 2 else float("nan")
    main_re = re.compile(r"Timing for main: time (\S+) on domain\s+(\d+):\s+([\d.]+) elapsed")
    scrittura = sum(float(x) for x in re.findall(r"Timing for Writing .*?:\s+([\d.]+) elapsed", testo))
    per_dom = {}
    tempi = {}
    for t, d, s in main_re.findall(testo):
        d = int(d)
        per_dom.setdefault(d, []).append(float(s))
        tempi.setdefault(d, []).append(t)
    if not per_dom:
        print("Nessuna riga \"Timing for main\": WRF non ha fatto passi.")
        return
    righe = ["# Velocità di WRF sul runner", "",
             "| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |",
             "|---|---|---|---|---|---|"]
    # Il tempo di un passo di d01 comprende i passi dei domini annidati: il totale è d01.
    passi_punti_ora = 0.0
    for d in sorted(per_dom):
        v = per_dom[d]
        dopo = v[10:] if len(v) > 20 else v
        ore = len(v) * PASSO[d] / 3600
        media = sum(dopo) / len(dopo)
        righe.append(f"| d0{d} | {len(v)} | {sum(v):.0f} | {sum(v) / len(v):.3f} | {media:.3f} | {ore:.2f} |")
        passi_punti_ora += PUNTI[d] * 3600 / PASSO[d]
    v1 = per_dom[1][10:] if len(per_dom[1]) > 20 else per_dom[1]
    secondi_ora = sum(v1) / len(v1) * 3600 / PASSO[1]
    righe += ["", f"- Scrittura dei file: {scrittura:.0f} s in tutto.",
              f"- Tempo di WRF misurato dal flusso: {totale:.0f} s (comprese le tabelle di Thompson e l'avvio).",
              "- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.",
              f"- **Calcolo per ora di previsione (a regime): {secondi_ora / 60:.1f} minuti di runner.**",
              f"- **Costante: {1e6 * secondi_ora / passi_punti_ora:.2f} µs per punto e per passo** "
              f"(stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).",
              f"- Primo e ultimo passo di d01: {tempi[1][0]} → {tempi[1][-1]}."]
    print("\n".join(righe))


if __name__ == "__main__":
    main()
