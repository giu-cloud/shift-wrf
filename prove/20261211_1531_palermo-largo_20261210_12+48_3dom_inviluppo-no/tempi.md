# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1000 | 7364 | 7.364 | 7.392 | 5.00 |
| d02 | 3000 | 6109 | 2.036 | 2.039 | 5.00 |
| d03 | 4800 | 3257 | 0.679 | 0.677 | 2.00 |

- Scrittura dei file: 38 s in tutto.
- Tempo di WRF misurato dal flusso: 7546 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 24.6 minuti di runner.**
- **Costante: 0.82 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-12_12:00:18 → 2026-12-12_17:00:00.
- d03 parte alle 2026-12-12_15:00:01: prima 11.9 minuti di runner per ora, dopo 43.4.
