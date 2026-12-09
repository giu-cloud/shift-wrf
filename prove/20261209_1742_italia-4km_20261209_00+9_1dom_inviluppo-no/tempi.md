# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 150 | 1212 | 8.080 | 7.887 | 1.00 |

- Scrittura dei file: 15 s in tutto.
- Tempo di WRF misurato dal flusso: 1376 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 19.7 minuti di runner.**
- **Costante: 1.55 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-09_09:00:24 → 2026-12-09_10:00:00.
