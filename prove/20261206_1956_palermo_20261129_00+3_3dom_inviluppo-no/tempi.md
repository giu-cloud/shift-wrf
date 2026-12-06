# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1800 | 8213 | 4.563 | 4.574 | 9.00 |
| d02 | 5400 | 6804 | 1.260 | 1.261 | 9.00 |
| d03 | 14400 | 3527 | 0.245 | 0.245 | 6.00 |

- Scrittura dei file: 41 s in tutto.
- Tempo di WRF misurato dal flusso: 8303 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 15.2 minuti di runner.**
- **Costante: 0.82 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-11-29_03:00:18 → 2026-11-29_12:00:00.
- d03 parte alle 2026-11-29_06:00:01: prima 7.4 minuti di runner per ora, dopo 19.1.
