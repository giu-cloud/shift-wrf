# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 5184 | 8.641 | 8.641 | 9.00 |
| d02 | 1800 | 4868 | 2.704 | 2.703 | 9.00 |
| d03 | 5400 | 3363 | 0.623 | 0.622 | 9.00 |

- Scrittura dei file: 39 s in tutto.
- Tempo di WRF misurato dal flusso: 5273 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 9.6 minuti di runner.**
- **Costante: 0.97 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-11-20_21:00:54 → 2025-11-21_06:00:00.
