# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 10359 | 7.399 | 7.430 | 7.00 |
| d02 | 4200 | 8971 | 2.136 | 2.139 | 7.00 |
| d03 | 9600 | 5662 | 0.590 | 0.589 | 4.00 |

- Scrittura dei file: 42 s in tutto.
- Tempo di WRF misurato dal flusso: 10460 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 24.8 minuti di runner.**
- **Costante: 0.83 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_06:00:18 → 2026-12-13_13:00:00.
- d03 parte alle 2026-12-13_09:00:01: prima 9.0 minuti di runner per ora, dopo 36.4.
