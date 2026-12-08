# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 14924 | 24.873 | 25.064 | 9.00 |
| d02 | 1800 | 14435 | 8.020 | 8.035 | 9.00 |
| d03 | 5400 | 12199 | 2.259 | 2.260 | 9.00 |
| d04 | 14400 | 5993 | 0.416 | 0.416 | 6.00 |

- Scrittura dei file: 69 s in tutto.
- Tempo di WRF misurato dal flusso: 15035 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 27.8 minuti di runner.**
- **Costante: 1.08 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-10-03_09:00:54 → 2025-10-03_18:00:00.
- d04 parte alle 2025-10-03_12:00:01: prima 14.5 minuti di runner per ora, dopo 34.2.
