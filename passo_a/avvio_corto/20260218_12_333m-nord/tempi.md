# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9864 | 16.439 | 16.537 | 9.00 |
| d02 | 1800 | 9507 | 5.281 | 5.290 | 9.00 |
| d03 | 5400 | 7721 | 1.430 | 1.431 | 9.00 |
| d04 | 7200 | 3150 | 0.437 | 0.437 | 3.00 |

- Scrittura dei file: 55 s in tutto.
- Tempo di WRF misurato dal flusso: 9963 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.4 minuti di runner.**
- **Costante: 0.62 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-02-18_21:00:54 → 2026-02-19_06:00:00.
- d04 parte alle 2026-02-19_03:00:01: prima 11.5 minuti di runner per ora, dopo 31.7.
