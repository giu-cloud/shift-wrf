# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 8437 | 14.061 | 14.065 | 9.00 |
| d02 | 1800 | 7921 | 4.400 | 4.398 | 9.00 |
| d03 | 5400 | 5370 | 0.994 | 0.994 | 9.00 |

- Scrittura dei file: 63 s in tutto.
- Tempo di WRF misurato dal flusso: 8568 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 15.6 minuti di runner.**
- **Costante: 1.58 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-11-20_21:00:54 → 2025-11-21_06:00:00.
