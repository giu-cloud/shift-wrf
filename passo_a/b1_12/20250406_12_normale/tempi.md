# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 8765 | 14.609 | 14.619 | 9.00 |
| d02 | 1800 | 8243 | 4.579 | 4.577 | 9.00 |
| d03 | 5400 | 5674 | 1.051 | 1.050 | 9.00 |

- Scrittura dei file: 65 s in tutto.
- Tempo di WRF misurato dal flusso: 8939 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.2 minuti di runner.**
- **Costante: 1.64 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-04-06_21:00:54 → 2025-04-07_06:00:00.
