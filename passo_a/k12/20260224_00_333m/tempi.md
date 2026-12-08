# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 10393 | 17.322 | 17.461 | 9.00 |
| d02 | 1800 | 10081 | 5.601 | 5.613 | 9.00 |
| d03 | 5400 | 8551 | 1.584 | 1.585 | 9.00 |
| d04 | 14400 | 4324 | 0.300 | 0.300 | 6.00 |

- Scrittura dei file: 51 s in tutto.
- Tempo di WRF misurato dal flusso: 10479 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 19.4 minuti di runner.**
- **Costante: 0.75 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-02-24_09:00:54 → 2026-02-24_18:00:00.
- d04 parte alle 2026-02-24_12:00:01: prima 10.3 minuti di runner per ora, dopo 23.7.
