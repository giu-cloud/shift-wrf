# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 7800 | 5.571 | 5.592 | 7.00 |
| d02 | 4200 | 6760 | 1.610 | 1.612 | 7.00 |
| d03 | 9600 | 4204 | 0.438 | 0.438 | 4.00 |

- Scrittura dei file: 34 s in tutto.
- Tempo di WRF misurato dal flusso: 7885 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.6 minuti di runner.**
- **Costante: 0.62 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_09:00:18 → 2026-12-13_16:00:00.
- d03 parte alle 2026-12-13_12:00:01: prima 7.2 minuti di runner per ora, dopo 27.1.
