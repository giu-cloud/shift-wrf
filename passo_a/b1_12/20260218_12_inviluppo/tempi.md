# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 6400 | 10.667 | 10.659 | 9.00 |
| d02 | 1800 | 6031 | 3.351 | 3.348 | 9.00 |
| d03 | 5400 | 4166 | 0.771 | 0.771 | 9.00 |

- Scrittura dei file: 45 s in tutto.
- Tempo di WRF misurato dal flusso: 6496 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 11.8 minuti di runner.**
- **Costante: 1.20 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-02-18_21:00:54 → 2026-02-19_06:00:00.
