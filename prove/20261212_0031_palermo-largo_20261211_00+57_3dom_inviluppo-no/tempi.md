# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 14088 | 10.063 | 10.100 | 7.00 |
| d02 | 4200 | 12193 | 2.903 | 2.907 | 7.00 |
| d03 | 9600 | 7580 | 0.790 | 0.789 | 4.00 |

- Scrittura dei file: 57 s in tutto.
- Tempo di WRF misurato dal flusso: 14263 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 33.7 minuti di runner.**
- **Costante: 1.12 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_09:00:18 → 2026-12-13_16:00:00.
- d03 parte alle 2026-12-13_12:00:01: prima 12.8 minuti di runner per ora, dopo 49.1.
