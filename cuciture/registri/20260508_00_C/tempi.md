# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 867 | 12844 | 14.814 | 14.819 | 13.01 |
| d02 | 2601 | 12008 | 4.617 | 4.615 | 13.01 |
| d03 | 7803 | 8087 | 1.036 | 1.036 | 13.01 |

- Scrittura dei file: 95 s in tutto.
- Tempo di WRF misurato dal flusso: 13017 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.5 minuti di runner.**
- **Costante: 1.66 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-08_03:00:54 → 2026-05-08_16:00:18.
