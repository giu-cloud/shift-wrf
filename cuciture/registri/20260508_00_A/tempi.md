# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 7401 | 12.334 | 12.334 | 9.00 |
| d02 | 1800 | 6930 | 3.850 | 3.845 | 9.00 |
| d03 | 5400 | 4710 | 0.872 | 0.871 | 9.00 |

- Scrittura dei file: 52 s in tutto.
- Tempo di WRF misurato dal flusso: 7551 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.7 minuti di runner.**
- **Costante: 1.38 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-08_06:00:54 → 2026-05-08_15:00:00.
