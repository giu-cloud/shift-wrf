# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 19006 | 31.677 | 31.939 | 9.00 |
| d02 | 1800 | 18412 | 10.229 | 10.252 | 9.00 |
| d03 | 5400 | 15598 | 2.889 | 2.891 | 9.00 |
| d04 | 14400 | 7985 | 0.554 | 0.554 | 6.00 |

- Scrittura dei file: 86 s in tutto.
- Tempo di WRF misurato dal flusso: 19180 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 35.5 minuti di runner.**
- **Costante: 1.38 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-05-24_09:00:54 → 2025-05-24_18:00:00.
- d04 parte alle 2025-05-24_12:00:01: prima 17.8 minuti di runner per ora, dopo 43.9.
