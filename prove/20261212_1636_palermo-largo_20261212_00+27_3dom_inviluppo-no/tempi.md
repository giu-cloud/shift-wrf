# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 13678 | 9.770 | 9.812 | 7.00 |
| d02 | 4200 | 11874 | 2.827 | 2.831 | 7.00 |
| d03 | 9600 | 7467 | 0.778 | 0.778 | 4.00 |

- Scrittura dei file: 57 s in tutto.
- Tempo di WRF misurato dal flusso: 13853 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 32.7 minuti di runner.**
- **Costante: 1.09 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_03:00:18 → 2026-12-13_10:00:00.
- d03 parte alle 2026-12-13_06:00:01: prima 11.5 minuti di runner per ora, dopo 48.4.
