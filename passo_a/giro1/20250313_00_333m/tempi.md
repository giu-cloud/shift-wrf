# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 14984 | 24.973 | 25.175 | 9.00 |
| d02 | 1800 | 14526 | 8.070 | 8.088 | 9.00 |
| d03 | 5400 | 12323 | 2.282 | 2.284 | 9.00 |
| d04 | 14400 | 6297 | 0.437 | 0.437 | 6.00 |

- Scrittura dei file: 66 s in tutto.
- Tempo di WRF misurato dal flusso: 15134 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 28.0 minuti di runner.**
- **Costante: 1.08 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-13_09:00:54 → 2025-03-13_18:00:00.
- d04 parte alle 2025-03-13_12:00:01: prima 14.2 minuti di runner per ora, dopo 34.5.
