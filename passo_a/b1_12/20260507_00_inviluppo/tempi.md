# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9562 | 15.937 | 15.930 | 9.00 |
| d02 | 1800 | 8972 | 4.985 | 4.978 | 9.00 |
| d03 | 5400 | 6176 | 1.144 | 1.142 | 9.00 |

- Scrittura dei file: 68 s in tutto.
- Tempo di WRF misurato dal flusso: 9730 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 17.7 minuti di runner.**
- **Costante: 1.79 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-07_09:00:54 → 2026-05-07_18:00:00.
