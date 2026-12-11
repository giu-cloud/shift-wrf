# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 10941 | 7.815 | 7.849 | 7.00 |
| d02 | 4200 | 9482 | 2.258 | 2.261 | 7.00 |
| d03 | 9600 | 5958 | 0.621 | 0.620 | 4.00 |

- Scrittura dei file: 43 s in tutto.
- Tempo di WRF misurato dal flusso: 11042 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 26.2 minuti di runner.**
- **Costante: 0.87 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-11_06:00:18 → 2026-12-11_13:00:00.
- d03 parte alle 2026-12-11_09:00:01: prima 9.6 minuti di runner per ora, dopo 38.4.
