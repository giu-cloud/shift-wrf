# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1800 | 19455 | 10.808 | 10.798 | 9.00 |
| d02 | 5400 | 17947 | 3.323 | 3.321 | 9.00 |
| d03 | 21600 | 12501 | 0.579 | 0.579 | 9.00 |

- Scrittura dei file: 43 s in tutto.
- Tempo di WRF misurato dal flusso: 19546 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 36.0 minuti di runner.**
- **Costante: 0.94 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-05_09:00:18 → 2026-12-05_18:00:00.
