# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 5336 | 8.893 | 8.897 | 9.00 |
| d02 | 1800 | 5015 | 2.786 | 2.783 | 9.00 |
| d03 | 5400 | 3439 | 0.637 | 0.636 | 9.00 |

- Scrittura dei file: 40 s in tutto.
- Tempo di WRF misurato dal flusso: 5421 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 9.9 minuti di runner.**
- **Costante: 1.00 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-08_09:00:54 → 2026-05-08_18:00:00.
