# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 10318 | 17.197 | 17.342 | 9.00 |
| d02 | 1800 | 10024 | 5.569 | 5.583 | 9.00 |
| d03 | 5400 | 8489 | 1.572 | 1.573 | 9.00 |
| d04 | 14400 | 4288 | 0.298 | 0.298 | 6.00 |

- Scrittura dei file: 50 s in tutto.
- Tempo di WRF misurato dal flusso: 10409 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 19.3 minuti di runner.**
- **Costante: 0.75 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-11-20_21:00:54 → 2025-11-21_06:00:00.
- d04 parte alle 2025-11-21_00:00:01: prima 9.4 minuti di runner per ora, dopo 24.0.
