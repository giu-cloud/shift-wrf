# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1800 | 10039 | 5.577 | 5.591 | 9.00 |
| d02 | 5400 | 8307 | 1.538 | 1.540 | 9.00 |
| d03 | 14400 | 4353 | 0.302 | 0.302 | 6.00 |

- Scrittura dei file: 47 s in tutto.
- Tempo di WRF misurato dal flusso: 10140 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.6 minuti di runner.**
- **Costante: 1.00 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-11-29_03:00:18 → 2026-11-29_12:00:00.
- d03 parte alle 2026-11-29_06:00:01: prima 8.8 minuti di runner per ora, dopo 23.5.
