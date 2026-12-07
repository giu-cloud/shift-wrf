# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 7035 | 11.725 | 11.711 | 9.00 |
| d02 | 1800 | 6574 | 3.652 | 3.646 | 9.00 |
| d03 | 5400 | 4598 | 0.851 | 0.850 | 9.00 |

- Scrittura dei file: 47 s in tutto.
- Tempo di WRF misurato dal flusso: 7135 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.0 minuti di runner.**
- **Costante: 1.31 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-10-03_09:00:54 → 2025-10-03_18:00:00.
