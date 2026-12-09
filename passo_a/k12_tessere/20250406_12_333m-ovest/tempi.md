# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 20905 | 34.842 | 35.233 | 9.00 |
| d02 | 1800 | 20481 | 11.378 | 11.419 | 9.00 |
| d03 | 5400 | 18336 | 3.396 | 3.400 | 9.00 |
| d04 | 14400 | 11618 | 0.807 | 0.807 | 6.00 |

- Scrittura dei file: 77 s in tutto.
- Tempo di WRF misurato dal flusso: 21056 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 39.1 minuti di runner.**
- **Costante: 1.02 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-04-06_21:00:54 → 2025-04-07_06:00:00.
- d04 parte alle 2025-04-07_00:00:01: prima 12.9 minuti di runner per ora, dopo 51.6.
