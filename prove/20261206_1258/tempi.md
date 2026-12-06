# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 200 | 545 | 2.723 | 2.680 | 1.00 |
| d02 | 600 | 378 | 0.630 | 0.623 | 1.00 |

- Scrittura dei file: 3 s in tutto.
- Tempo di WRF misurato dal flusso: 633 s (comprese le tabelle di Thompson e l'avvio).
- **Calcolo per ora di previsione (a regime): 15.2 minuti di runner.**
- **Costante: 1.53 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-05_12:00:18 → 2026-12-05_13:00:00.
