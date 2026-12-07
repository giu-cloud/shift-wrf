# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9565 | 15.941 | 15.939 | 9.00 |
| d02 | 1800 | 8976 | 4.986 | 4.980 | 9.00 |
| d03 | 5400 | 6185 | 1.145 | 1.144 | 9.00 |

- Scrittura dei file: 67 s in tutto.
- Tempo di WRF misurato dal flusso: 9738 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 17.7 minuti di runner.**
- **Costante: 1.79 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-05-24_09:00:54 → 2025-05-24_18:00:00.
