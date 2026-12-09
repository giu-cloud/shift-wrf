# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 17466 | 29.109 | 29.421 | 9.00 |
| d02 | 1800 | 17030 | 9.461 | 9.491 | 9.00 |
| d03 | 5400 | 15049 | 2.787 | 2.789 | 9.00 |
| d04 | 14400 | 9345 | 0.649 | 0.649 | 6.00 |

- Scrittura dei file: 69 s in tutto.
- Tempo di WRF misurato dal flusso: 17565 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 32.7 minuti di runner.**
- **Costante: 0.85 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-13_09:00:54 → 2026-05-13_18:00:00.
- d04 parte alle 2026-05-13_12:00:01: prima 12.0 minuti di runner per ora, dopo 42.5.
