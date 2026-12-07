# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 467 | 6349 | 13.596 | 13.598 | 7.00 |
| d02 | 1401 | 5974 | 4.264 | 4.258 | 7.00 |
| d03 | 4203 | 4170 | 0.992 | 0.991 | 7.00 |

- Scrittura dei file: 43 s in tutto.
- Tempo di WRF misurato dal flusso: 6500 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 15.1 minuti di runner.**
- **Costante: 1.53 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-12-26_09:00:54 → 2025-12-26_16:00:18.
