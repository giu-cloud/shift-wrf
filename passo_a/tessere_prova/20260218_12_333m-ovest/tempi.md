# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 16472 | 27.453 | 27.734 | 9.00 |
| d02 | 1800 | 16117 | 8.954 | 8.983 | 9.00 |
| d03 | 5400 | 14350 | 2.657 | 2.660 | 9.00 |
| d04 | 14400 | 8919 | 0.619 | 0.619 | 6.00 |

- Scrittura dei file: 68 s in tutto.
- Tempo di WRF misurato dal flusso: 16572 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 30.8 minuti di runner.**
- **Costante: 0.80 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-02-18_21:00:54 → 2026-02-19_06:00:00.
- d04 parte alle 2026-02-19_00:00:01: prima 11.5 minuti di runner per ora, dopo 40.0.
