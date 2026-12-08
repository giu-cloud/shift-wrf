# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 11785 | 3.928 | 3.924 | 15.00 |
| d02 | 9000 | 8265 | 0.918 | 0.918 | 15.00 |

- Scrittura dei file: 31 s in tutto.
- Tempo di WRF misurato dal flusso: 11937 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.1 minuti di runner.**
- **Costante: 1.37 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-11-04_09:00:18 → 2026-11-05_00:00:00.
