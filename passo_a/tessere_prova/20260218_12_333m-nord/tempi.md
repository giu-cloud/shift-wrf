# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 11593 | 19.321 | 19.492 | 9.00 |
| d02 | 1800 | 11305 | 6.280 | 6.297 | 9.00 |
| d03 | 5400 | 9817 | 1.818 | 1.820 | 9.00 |
| d04 | 14400 | 5481 | 0.381 | 0.380 | 6.00 |

- Scrittura dei file: 55 s in tutto.
- Tempo di WRF misurato dal flusso: 11685 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 21.7 minuti di runner.**
- **Costante: 0.73 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-02-18_21:00:54 → 2026-02-19_06:00:00.
- d04 parte alle 2026-02-19_00:00:01: prima 10.0 minuti di runner per ora, dopo 27.2.
