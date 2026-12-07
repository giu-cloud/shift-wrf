# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 467 | 5243 | 11.227 | 11.218 | 7.00 |
| d02 | 1401 | 4913 | 3.507 | 3.500 | 7.00 |
| d03 | 4203 | 3372 | 0.802 | 0.801 | 7.00 |

- Scrittura dei file: 38 s in tutto.
- Tempo di WRF misurato dal flusso: 5343 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.5 minuti di runner.**
- **Costante: 1.26 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-13_09:00:54 → 2025-03-13_16:00:18.
