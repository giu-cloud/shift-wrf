# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 2200 | 20459 | 9.300 | 9.327 | 11.00 |
| d02 | 6600 | 18186 | 2.755 | 2.758 | 11.00 |
| d03 | 19200 | 12140 | 0.632 | 0.632 | 8.00 |

- Scrittura dei file: 77 s in tutto.
- Tempo di WRF misurato dal flusso: 20611 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 31.1 minuti di runner.**
- **Costante: 1.04 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_00:00:18 → 2026-12-13_11:00:00.
- d03 parte alle 2026-12-13_03:00:01: prima 8.8 minuti di runner per ora, dopo 39.3.
