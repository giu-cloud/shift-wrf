# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 2200 | 15460 | 7.027 | 7.042 | 11.00 |
| d02 | 6600 | 12793 | 1.938 | 1.940 | 11.00 |
| d03 | 19200 | 6843 | 0.356 | 0.356 | 8.00 |

- Scrittura dei file: 77 s in tutto.
- Tempo di WRF misurato dal flusso: 15595 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 23.5 minuti di runner.**
- **Costante: 1.26 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_00:00:18 → 2026-12-13_11:00:00.
- d03 parte alle 2026-12-13_03:00:01: prima 9.9 minuti di runner per ora, dopo 28.5.
