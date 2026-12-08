# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 18652 | 31.087 | 31.343 | 9.00 |
| d02 | 1800 | 18070 | 10.039 | 10.061 | 9.00 |
| d03 | 5400 | 15327 | 2.838 | 2.840 | 9.00 |
| d04 | 14400 | 7904 | 0.549 | 0.549 | 6.00 |

- Scrittura dei file: 85 s in tutto.
- Tempo di WRF misurato dal flusso: 18826 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 34.8 minuti di runner.**
- **Costante: 1.35 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-07_09:00:54 → 2026-05-07_18:00:00.
- d04 parte alle 2026-05-07_12:00:01: prima 17.3 minuti di runner per ora, dopo 43.2.
