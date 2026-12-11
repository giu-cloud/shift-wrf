# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 13311 | 9.508 | 9.543 | 7.00 |
| d02 | 4200 | 11496 | 2.737 | 2.741 | 7.00 |
| d03 | 9600 | 6992 | 0.728 | 0.728 | 4.00 |

- Scrittura dei file: 57 s in tutto.
- Tempo di WRF misurato dal flusso: 13486 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 31.8 minuti di runner.**
- **Costante: 1.06 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-12_09:00:18 → 2026-12-12_16:00:00.
- d03 parte alle 2026-12-12_12:00:01: prima 12.6 minuti di runner per ora, dopo 46.0.
