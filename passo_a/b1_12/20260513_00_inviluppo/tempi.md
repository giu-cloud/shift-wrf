# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 7283 | 12.139 | 12.135 | 9.00 |
| d02 | 1800 | 6816 | 3.787 | 3.782 | 9.00 |
| d03 | 5400 | 4632 | 0.858 | 0.857 | 9.00 |

- Scrittura dei file: 52 s in tutto.
- Tempo di WRF misurato dal flusso: 7434 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.5 minuti di runner.**
- **Costante: 1.36 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-13_09:00:54 → 2026-05-13_18:00:00.
