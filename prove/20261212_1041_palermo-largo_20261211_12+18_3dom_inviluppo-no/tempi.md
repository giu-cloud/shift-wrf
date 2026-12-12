# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 12098 | 8.641 | 8.678 | 7.00 |
| d02 | 4200 | 10456 | 2.490 | 2.494 | 7.00 |
| d03 | 9600 | 6422 | 0.669 | 0.668 | 4.00 |

- Scrittura dei file: 51 s in tutto.
- Tempo di WRF misurato dal flusso: 12219 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 28.9 minuti di runner.**
- **Costante: 0.97 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-12_06:00:18 → 2026-12-12_13:00:00.
- d03 parte alle 2026-12-12_09:00:01: prima 10.9 minuti di runner per ora, dopo 42.2.
