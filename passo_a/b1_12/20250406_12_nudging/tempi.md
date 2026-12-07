# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9711 | 16.185 | 16.194 | 9.00 |
| d02 | 1800 | 9054 | 5.030 | 5.027 | 9.00 |
| d03 | 5400 | 6138 | 1.137 | 1.136 | 9.00 |

- Scrittura dei file: 68 s in tutto.
- Tempo di WRF misurato dal flusso: 9865 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.0 minuti di runner.**
- **Costante: 1.82 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-04-06_21:00:54 → 2025-04-07_06:00:00.
