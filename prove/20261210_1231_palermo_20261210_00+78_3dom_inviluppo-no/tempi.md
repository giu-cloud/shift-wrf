# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 2200 | 10249 | 4.659 | 4.669 | 11.00 |
| d02 | 6600 | 8533 | 1.293 | 1.294 | 11.00 |
| d03 | 19200 | 4605 | 0.240 | 0.240 | 8.00 |

- Scrittura dei file: 50 s in tutto.
- Tempo di WRF misurato dal flusso: 10339 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 15.6 minuti di runner.**
- **Costante: 0.84 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_06:00:18 → 2026-12-13_17:00:00.
- d03 parte alle 2026-12-13_09:00:01: prima 7.3 minuti di runner per ora, dopo 18.6.
