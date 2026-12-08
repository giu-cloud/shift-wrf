# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 14315 | 23.858 | 24.053 | 9.00 |
| d02 | 1800 | 13844 | 7.691 | 7.708 | 9.00 |
| d03 | 5400 | 11651 | 2.158 | 2.159 | 9.00 |
| d04 | 14400 | 5881 | 0.408 | 0.408 | 6.00 |

- Scrittura dei file: 67 s in tutto.
- Tempo di WRF misurato dal flusso: 14467 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 26.7 minuti di runner.**
- **Costante: 1.04 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-13_09:00:54 → 2026-05-13_18:00:00.
- d04 parte alle 2026-05-13_12:00:01: prima 13.2 minuti di runner per ora, dopo 33.1.
