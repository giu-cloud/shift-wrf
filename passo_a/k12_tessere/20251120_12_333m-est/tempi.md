# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 17066 | 28.444 | 28.744 | 9.00 |
| d02 | 1800 | 16683 | 9.269 | 9.299 | 9.00 |
| d03 | 5400 | 14773 | 2.736 | 2.739 | 9.00 |
| d04 | 14400 | 9072 | 0.630 | 0.630 | 6.00 |

- Scrittura dei file: 69 s in tutto.
- Tempo di WRF misurato dal flusso: 17167 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 31.9 minuti di runner.**
- **Costante: 0.86 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-11-20_21:00:54 → 2025-11-21_06:00:00.
- d04 parte alle 2025-11-21_00:00:01: prima 11.8 minuti di runner per ora, dopo 41.5.
