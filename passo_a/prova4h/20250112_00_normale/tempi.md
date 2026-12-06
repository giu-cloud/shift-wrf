# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 267 | 3836 | 14.368 | 14.383 | 4.00 |
| d02 | 801 | 3603 | 4.498 | 4.489 | 4.00 |
| d03 | 2403 | 2492 | 1.037 | 1.035 | 4.00 |

- Scrittura dei file: 27 s in tutto.
- Tempo di WRF misurato dal flusso: 3988 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.0 minuti di runner.**
- **Costante: 1.61 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_09:00:54 → 2025-01-12_13:00:18.
