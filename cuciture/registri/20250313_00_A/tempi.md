# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 5333 | 8.888 | 8.880 | 9.00 |
| d02 | 1800 | 5018 | 2.788 | 2.784 | 9.00 |
| d03 | 5400 | 3460 | 0.641 | 0.640 | 9.00 |

- Scrittura dei file: 39 s in tutto.
- Tempo di WRF misurato dal flusso: 5418 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 9.9 minuti di runner.**
- **Costante: 1.00 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-13_06:00:54 → 2025-03-13_15:00:00.
