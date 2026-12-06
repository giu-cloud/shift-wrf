# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 10 | 60 | 5.962 | 5.962 | 0.05 |
| d02 | 30 | 38 | 1.253 | 0.948 | 0.05 |

- Scrittura dei file: 2 s in tutto.
- Tempo di WRF misurato dal flusso: 210 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 19.9 minuti di runner.**
- **Costante: 2.00 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-05_12:00:18 → 2026-12-05_12:03:00.
