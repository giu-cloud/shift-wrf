# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 12283 | 20.472 | 20.649 | 9.00 |
| d02 | 1800 | 11938 | 6.632 | 6.649 | 9.00 |
| d03 | 5400 | 10193 | 1.888 | 1.889 | 9.00 |
| d04 | 14400 | 5274 | 0.366 | 0.366 | 6.00 |

- Scrittura dei file: 56 s in tutto.
- Tempo di WRF misurato dal flusso: 12371 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 22.9 minuti di runner.**
- **Costante: 0.89 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-01-20_09:00:54 → 2026-01-20_18:00:00.
- d04 parte alle 2026-01-20_12:00:01: prima 11.9 minuti di runner per ora, dopo 28.2.
