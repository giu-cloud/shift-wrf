# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1800 | 6761 | 3.756 | 3.753 | 9.00 |
| d02 | 5400 | 4365 | 0.808 | 0.808 | 9.00 |

- Scrittura dei file: 51 s in tutto.
- Tempo di WRF misurato dal flusso: 6935 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.5 minuti di runner.**
- **Costante: 1.73 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-11-29_03:00:18 → 2026-11-29_12:00:00.
