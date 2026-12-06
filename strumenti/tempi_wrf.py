"""Velocità vera di WRF dal registro rsl.error.0000 (passo 4).

    python tempi_wrf.py rsl.error.0000 SECONDI_TOTALI_WRF [namelist.input] > tempi.md

Con namelist.input, punti e passi dei domini si leggono da lì (altrimenti quelli delle Eolie a 3 domini).
Se un dominio annidato parte più tardi, il passo di d01 si misura anche prima e dopo la sua partenza.

Somma i "Timing for main" per dominio e i tempi di scrittura; ne ricava i minuti di
runner per ora di previsione e la costante in microsecondi per punto e per passo.
"""

import re
import sys

PUNTI = {1: 111 * 101 * 50, 2: 133 * 121 * 50, 3: 91 * 91 * 50}
PASSO = {1: 18.0, 2: 6.0, 3: 1.5}


def da_namelist(percorso):
    """Punti e passi di ogni dominio da namelist.input."""
    testo = open(percorso).read()

    def lista(chiave):
        m = re.search(rf"^\s*{chiave}\s*=\s*(.*)$", testo, re.M)
        return [float(x) for x in m.group(1).split(",") if x.strip()]
    we, sn, nz = lista("e_we"), lista("e_sn"), lista("e_vert")
    dt0, rapp = lista("time_step")[0], lista("parent_time_step_ratio")
    punti, passo = {}, {}
    for k in range(len(we)):
        punti[k + 1] = int((we[k] - 1) * (sn[k] - 1) * (nz[k] - 1))
        passo[k + 1] = dt0 if k == 0 else passo[k] / rapp[k]
    return punti, passo


def main():
    testo = open(sys.argv[1], errors="replace").read()
    totale = float(sys.argv[2]) if len(sys.argv) > 2 else float("nan")
    global PUNTI, PASSO
    if len(sys.argv) > 3:
        PUNTI, PASSO = da_namelist(sys.argv[3])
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
    # domini che partono dopo d01: passo di d01 prima e dopo
    for d in sorted(per_dom):
        if d > 1 and tempi[d][0] > tempi[1][0]:
            prima = [x for x, t in zip(per_dom[1], tempi[1]) if t < tempi[d][0]]
            dopo = [x for x, t in zip(per_dom[1], tempi[1]) if t >= tempi[d][0]]
            if prima and dopo:
                a = sum(prima[10:] or prima) / len(prima[10:] or prima) * 3600 / PASSO[1] / 60
                b = sum(dopo) / len(dopo) * 3600 / PASSO[1] / 60
                righe.append(f"- d0{d} parte alle {tempi[d][0]}: prima {a:.1f} minuti di runner per ora, "
                             f"dopo {b:.1f}.")
    print("\n".join(righe))


if __name__ == "__main__":
    main()
