# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 19589 | 32.649 | 33.002 | 9.00 |
| d02 | 1800 | 19169 | 10.649 | 10.686 | 9.00 |
| d03 | 5400 | 17059 | 3.159 | 3.163 | 9.00 |
| d04 | 14400 | 10446 | 0.725 | 0.725 | 6.00 |

- Scrittura dei file: 75 s in tutto.
- Tempo di WRF misurato dal flusso: 19740 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 36.7 minuti di runner.**
- **Costante: 0.99 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-04-06_21:00:54 → 2025-04-07_06:00:00.
- d04 parte alle 2025-04-07_00:00:01: prima 12.9 minuti di runner per ora, dopo 48.0.
