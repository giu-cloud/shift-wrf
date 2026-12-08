# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 17933 | 29.889 | 30.156 | 9.00 |
| d02 | 1800 | 17409 | 9.672 | 9.698 | 9.00 |
| d03 | 5400 | 14821 | 2.745 | 2.747 | 9.00 |
| d04 | 14400 | 7657 | 0.532 | 0.532 | 6.00 |

- Scrittura dei file: 84 s in tutto.
- Tempo di WRF misurato dal flusso: 18107 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 33.5 minuti di runner.**
- **Costante: 1.30 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-04-06_21:00:54 → 2025-04-07_06:00:00.
- d04 parte alle 2025-04-07_00:00:01: prima 15.4 minuti di runner per ora, dopo 42.1.
