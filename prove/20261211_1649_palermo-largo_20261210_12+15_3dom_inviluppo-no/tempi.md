# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 12146 | 8.676 | 8.713 | 7.00 |
| d02 | 4200 | 10571 | 2.517 | 2.521 | 7.00 |
| d03 | 9600 | 6710 | 0.699 | 0.699 | 4.00 |

- Scrittura dei file: 49 s in tutto.
- Tempo di WRF misurato dal flusso: 12300 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 29.0 minuti di runner.**
- **Costante: 0.97 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-11_03:00:18 → 2026-12-11_10:00:00.
- d03 parte alle 2026-12-11_06:00:01: prima 10.1 minuti di runner per ora, dopo 43.0.
