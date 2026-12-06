# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 267 | 4973 | 18.626 | 18.630 | 4.00 |
| d02 | 801 | 4645 | 5.800 | 5.784 | 4.00 |
| d03 | 2403 | 3130 | 1.302 | 1.299 | 4.00 |

- Scrittura dei file: 35 s in tutto.
- Tempo di WRF misurato dal flusso: 5126 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 20.7 minuti di runner.**
- **Costante: 2.09 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_09:00:54 → 2025-01-12_13:00:18.
