# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 267 | 3667 | 13.736 | 13.889 | 4.00 |
| d02 | 801 | 3509 | 4.380 | 4.390 | 4.00 |
| d03 | 2403 | 2718 | 1.131 | 1.131 | 4.00 |
| d04 | 2412 | 818 | 0.339 | 0.338 | 1.00 |

- Scrittura dei file: 23 s in tutto.
- Tempo di WRF misurato dal flusso: 3754 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 15.4 minuti di runner.**
- **Costante: 0.60 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_09:00:54 → 2025-01-12_13:00:18.
- d04 parte alle 2025-01-12_12:00:01: prima 11.3 minuti di runner per ora, dopo 27.2.
