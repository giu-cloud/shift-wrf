# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 8168 | 13.613 | 13.603 | 9.00 |
| d02 | 1800 | 7696 | 4.276 | 4.270 | 9.00 |
| d03 | 5400 | 5413 | 1.002 | 1.001 | 9.00 |

- Scrittura dei file: 53 s in tutto.
- Tempo di WRF misurato dal flusso: 8318 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 15.1 minuti di runner.**
- **Costante: 1.53 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-10-03_09:00:54 → 2025-10-03_18:00:00.
