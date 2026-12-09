# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 11951 | 3.984 | 3.981 | 15.00 |
| d02 | 9000 | 2339 | 0.260 | 0.260 | 15.00 |

- Scrittura dei file: 61 s in tutto.
- Tempo di WRF misurato dal flusso: 12107 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.3 minuti di runner.**
- **Costante: 1.37 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-05_21:00:18 → 2026-12-06_12:00:00.
