# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 11621 | 8.300 | 8.335 | 7.00 |
| d02 | 4200 | 10113 | 2.408 | 2.412 | 7.00 |
| d03 | 9600 | 6317 | 0.658 | 0.658 | 4.00 |

- Scrittura dei file: 47 s in tutto.
- Tempo di WRF misurato dal flusso: 11773 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 27.8 minuti di runner.**
- **Costante: 0.93 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-12_03:00:18 → 2026-12-12_10:00:00.
- d03 parte alle 2026-12-12_06:00:01: prima 10.1 minuti di runner per ora, dopo 40.8.
