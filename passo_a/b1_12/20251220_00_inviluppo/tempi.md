# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 10581 | 17.635 | 17.630 | 9.00 |
| d02 | 1800 | 9912 | 5.507 | 5.499 | 9.00 |
| d03 | 5400 | 6769 | 1.253 | 1.252 | 9.00 |

- Scrittura dei file: 70 s in tutto.
- Tempo di WRF misurato dal flusso: 10734 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 19.6 minuti di runner.**
- **Costante: 1.98 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-12-20_09:00:54 → 2025-12-20_18:00:00.
