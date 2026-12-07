# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 6609 | 11.016 | 11.024 | 9.00 |
| d02 | 1800 | 6222 | 3.457 | 3.454 | 9.00 |
| d03 | 5400 | 4405 | 0.816 | 0.815 | 9.00 |

- Scrittura dei file: 46 s in tutto.
- Tempo di WRF misurato dal flusso: 6699 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.2 minuti di runner.**
- **Costante: 1.24 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-01-20_09:00:54 → 2026-01-20_18:00:00.
