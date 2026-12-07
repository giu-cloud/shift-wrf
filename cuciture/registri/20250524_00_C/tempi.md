# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 867 | 15151 | 17.475 | 17.487 | 13.01 |
| d02 | 2601 | 14176 | 5.450 | 5.449 | 13.01 |
| d03 | 7803 | 9633 | 1.235 | 1.234 | 13.01 |

- Scrittura dei file: 100 s in tutto.
- Tempo di WRF misurato dal flusso: 15303 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 19.4 minuti di runner.**
- **Costante: 1.96 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-05-24_03:00:54 → 2025-05-24_16:00:18.
