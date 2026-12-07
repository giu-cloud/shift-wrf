# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 8629 | 14.381 | 14.388 | 9.00 |
| d02 | 1800 | 8114 | 4.508 | 4.506 | 9.00 |
| d03 | 5400 | 5580 | 1.033 | 1.033 | 9.00 |

- Scrittura dei file: 65 s in tutto.
- Tempo di WRF misurato dal flusso: 8764 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.0 minuti di runner.**
- **Costante: 1.61 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-04-06_21:00:54 → 2025-04-07_06:00:00.
