# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 12981 | 21.635 | 21.817 | 9.00 |
| d02 | 1800 | 12557 | 6.976 | 6.991 | 9.00 |
| d03 | 5400 | 10582 | 1.960 | 1.961 | 9.00 |
| d04 | 14400 | 5397 | 0.375 | 0.375 | 6.00 |

- Scrittura dei file: 60 s in tutto.
- Tempo di WRF misurato dal flusso: 13080 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 24.2 minuti di runner.**
- **Costante: 0.94 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-08_09:00:54 → 2026-05-08_18:00:00.
- d04 parte alle 2026-05-08_12:00:01: prima 11.9 minuti di runner per ora, dopo 30.1.
