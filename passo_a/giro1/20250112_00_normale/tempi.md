# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 8543 | 14.239 | 14.248 | 9.00 |
| d02 | 1800 | 8041 | 4.467 | 4.464 | 9.00 |
| d03 | 5400 | 5570 | 1.031 | 1.030 | 9.00 |

- Scrittura dei file: 57 s in tutto.
- Tempo di WRF misurato dal flusso: 8695 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 15.8 minuti di runner.**
- **Costante: 1.60 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_09:00:54 → 2025-01-12_18:00:00.
