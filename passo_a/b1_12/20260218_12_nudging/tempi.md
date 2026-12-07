# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 8530 | 14.217 | 14.204 | 9.00 |
| d02 | 1800 | 7975 | 4.430 | 4.426 | 9.00 |
| d03 | 5400 | 5482 | 1.015 | 1.015 | 9.00 |

- Scrittura dei file: 64 s in tutto.
- Tempo di WRF misurato dal flusso: 8704 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 15.8 minuti di runner.**
- **Costante: 1.59 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-02-18_21:00:54 → 2026-02-19_06:00:00.
