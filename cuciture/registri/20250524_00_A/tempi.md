# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 5621 | 9.368 | 9.368 | 9.00 |
| d02 | 1800 | 5291 | 2.940 | 2.937 | 9.00 |
| d03 | 5400 | 3669 | 0.679 | 0.679 | 9.00 |

- Scrittura dei file: 40 s in tutto.
- Tempo di WRF misurato dal flusso: 5706 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 10.4 minuti di runner.**
- **Costante: 1.05 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-05-24_06:00:54 → 2025-05-24_15:00:00.
