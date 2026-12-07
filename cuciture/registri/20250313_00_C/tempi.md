# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 867 | 8010 | 9.239 | 9.243 | 13.01 |
| d02 | 2601 | 7545 | 2.901 | 2.900 | 13.01 |
| d03 | 7803 | 5228 | 0.670 | 0.670 | 13.01 |

- Scrittura dei file: 59 s in tutto.
- Tempo di WRF misurato dal flusso: 8096 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 10.3 minuti di runner.**
- **Costante: 1.04 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-13_03:00:54 → 2025-03-13_16:00:18.
