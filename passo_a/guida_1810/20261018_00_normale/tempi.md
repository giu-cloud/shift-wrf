# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 8838 | 14.730 | 14.709 | 9.00 |
| d02 | 1800 | 8277 | 4.598 | 4.589 | 9.00 |
| d03 | 5400 | 5640 | 1.045 | 1.043 | 9.00 |

- Scrittura dei file: 62 s in tutto.
- Tempo di WRF misurato dal flusso: 8970 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.3 minuti di runner.**
- **Costante: 1.65 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-10-18_09:00:54 → 2026-10-18_18:00:00.
