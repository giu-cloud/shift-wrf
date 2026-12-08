# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 20298 | 33.831 | 34.110 | 9.00 |
| d02 | 1800 | 19620 | 10.900 | 10.923 | 9.00 |
| d03 | 5400 | 16506 | 3.057 | 3.058 | 9.00 |
| d04 | 14400 | 8333 | 0.579 | 0.578 | 6.00 |

- Scrittura dei file: 86 s in tutto.
- Tempo di WRF misurato dal flusso: 20453 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 37.9 minuti di runner.**
- **Costante: 1.47 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-08-04_09:00:54 → 2025-08-04_18:00:00.
- d04 parte alle 2025-08-04_12:00:01: prima 18.7 minuti di runner per ora, dopo 47.0.
