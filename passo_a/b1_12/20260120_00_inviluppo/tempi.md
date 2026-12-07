# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 10742 | 17.903 | 17.916 | 9.00 |
| d02 | 1800 | 10124 | 5.624 | 5.620 | 9.00 |
| d03 | 5400 | 7085 | 1.312 | 1.311 | 9.00 |

- Scrittura dei file: 73 s in tutto.
- Tempo di WRF misurato dal flusso: 10916 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 19.9 minuti di runner.**
- **Costante: 2.01 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-01-20_09:00:54 → 2026-01-20_18:00:00.
