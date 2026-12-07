# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 8134 | 13.557 | 13.569 | 9.00 |
| d02 | 1800 | 7649 | 4.249 | 4.248 | 9.00 |
| d03 | 5400 | 5322 | 0.986 | 0.985 | 9.00 |

- Scrittura dei file: 54 s in tutto.
- Tempo di WRF misurato dal flusso: 8286 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 15.1 minuti di runner.**
- **Costante: 1.52 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-12-26_06:00:54 → 2025-12-26_15:00:00.
