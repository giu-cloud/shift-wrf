# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1000 | 6316 | 6.316 | 6.339 | 5.00 |
| d02 | 3000 | 5242 | 1.747 | 1.750 | 5.00 |
| d03 | 4800 | 2872 | 0.598 | 0.597 | 2.00 |

- Scrittura dei file: 31 s in tutto.
- Tempo di WRF misurato dal flusso: 6429 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 21.1 minuti di runner.**
- **Costante: 0.71 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_12:00:18 → 2026-12-13_17:00:00.
- d03 parte alle 2026-12-13_15:00:01: prima 10.0 minuti di runner per ora, dopo 37.6.
