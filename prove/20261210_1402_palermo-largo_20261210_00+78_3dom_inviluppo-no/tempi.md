# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 2200 | 15560 | 7.073 | 7.094 | 11.00 |
| d02 | 6600 | 13847 | 2.098 | 2.100 | 11.00 |
| d03 | 19200 | 9285 | 0.484 | 0.483 | 8.00 |

- Scrittura dei file: 60 s in tutto.
- Tempo di WRF misurato dal flusso: 15646 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 23.6 minuti di runner.**
- **Costante: 0.79 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_06:00:18 → 2026-12-13_17:00:00.
- d03 parte alle 2026-12-13_09:00:01: prima 7.0 minuti di runner per ora, dopo 29.8.
