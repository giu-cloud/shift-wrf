# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1000 | 5660 | 5.660 | 5.681 | 5.00 |
| d02 | 3000 | 4697 | 1.566 | 1.568 | 5.00 |
| d03 | 4800 | 2594 | 0.540 | 0.539 | 2.00 |

- Scrittura dei file: 27 s in tutto.
- Tempo di WRF misurato dal flusso: 5761 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.9 minuti di runner.**
- **Costante: 0.63 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_12:00:18 → 2026-12-13_17:00:00.
- d03 parte alle 2026-12-13_15:00:01: prima 9.1 minuti di runner per ora, dopo 33.5.
