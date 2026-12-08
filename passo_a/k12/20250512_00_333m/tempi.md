# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9994 | 16.657 | 16.783 | 9.00 |
| d02 | 1800 | 9678 | 5.377 | 5.387 | 9.00 |
| d03 | 5400 | 8134 | 1.506 | 1.507 | 9.00 |
| d04 | 14400 | 4014 | 0.279 | 0.279 | 6.00 |

- Scrittura dei file: 49 s in tutto.
- Tempo di WRF misurato dal flusso: 10080 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.6 minuti di runner.**
- **Costante: 0.72 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-05-12_09:00:54 → 2025-05-12_18:00:00.
- d04 parte alle 2025-05-12_12:00:01: prima 10.1 minuti di runner per ora, dopo 22.7.
