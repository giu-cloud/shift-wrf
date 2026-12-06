# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 6810 | 11.349 | 11.367 | 9.00 |
| d02 | 1800 | 6420 | 3.567 | 3.565 | 9.00 |
| d03 | 5400 | 4483 | 0.830 | 0.830 | 9.00 |

- Scrittura dei file: 49 s in tutto.
- Tempo di WRF misurato dal flusso: 6908 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.6 minuti di runner.**
- **Costante: 1.28 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_09:00:54 → 2025-01-12_18:00:00.
