# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 13433 | 9.595 | 9.635 | 7.00 |
| d02 | 4200 | 11621 | 2.767 | 2.771 | 7.00 |
| d03 | 9600 | 7249 | 0.755 | 0.755 | 4.00 |

- Scrittura dei file: 58 s in tutto.
- Tempo di WRF misurato dal flusso: 13568 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 32.1 minuti di runner.**
- **Costante: 1.07 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-11_03:00:18 → 2026-12-11_10:00:00.
- d03 parte alle 2026-12-11_06:00:01: prima 11.3 minuti di runner per ora, dopo 47.5.
