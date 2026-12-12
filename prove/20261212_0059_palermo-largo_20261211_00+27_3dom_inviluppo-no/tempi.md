# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 15829 | 11.306 | 11.355 | 7.00 |
| d02 | 4200 | 13698 | 3.261 | 3.267 | 7.00 |
| d03 | 9600 | 8438 | 0.879 | 0.879 | 4.00 |

- Scrittura dei file: 62 s in tutto.
- Tempo di WRF misurato dal flusso: 15986 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 37.8 minuti di runner.**
- **Costante: 1.26 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-12_03:00:18 → 2026-12-12_10:00:00.
- d03 parte alle 2026-12-12_06:00:01: prima 13.6 minuti di runner per ora, dopo 55.7.
