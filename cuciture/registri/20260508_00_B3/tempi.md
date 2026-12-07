# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 267 | 3418 | 12.803 | 12.798 | 4.00 |
| d02 | 801 | 3212 | 4.010 | 3.998 | 4.00 |
| d03 | 2403 | 2210 | 0.920 | 0.917 | 4.00 |

- Scrittura dei file: 25 s in tutto.
- Tempo di WRF misurato dal flusso: 3570 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 14.2 minuti di runner.**
- **Costante: 1.44 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-08_12:00:54 → 2026-05-08_16:00:18.
