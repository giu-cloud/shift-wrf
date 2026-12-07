# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 10798 | 17.997 | 18.009 | 9.00 |
| d02 | 1800 | 10175 | 5.653 | 5.649 | 9.00 |
| d03 | 5400 | 7135 | 1.321 | 1.320 | 9.00 |

- Scrittura dei file: 73 s in tutto.
- Tempo di WRF misurato dal flusso: 10972 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 20.0 minuti di runner.**
- **Costante: 2.02 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-01-20_09:00:54 → 2026-01-20_18:00:00.
