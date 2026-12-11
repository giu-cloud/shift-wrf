# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 13906 | 9.933 | 9.969 | 7.00 |
| d02 | 4200 | 11981 | 2.853 | 2.856 | 7.00 |
| d03 | 9600 | 7365 | 0.767 | 0.766 | 4.00 |

- Scrittura dei file: 59 s in tutto.
- Tempo di WRF misurato dal flusso: 14079 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 33.2 minuti di runner.**
- **Costante: 1.11 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-11_09:00:18 → 2026-12-11_16:00:00.
- d03 parte alle 2026-12-11_12:00:01: prima 13.2 minuti di runner per ora, dopo 48.0.
