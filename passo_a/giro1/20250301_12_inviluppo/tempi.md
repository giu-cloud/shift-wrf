# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9060 | 15.099 | 15.095 | 9.00 |
| d02 | 1800 | 8539 | 4.744 | 4.741 | 9.00 |
| d03 | 5400 | 5927 | 1.098 | 1.097 | 9.00 |

- Scrittura dei file: 68 s in tutto.
- Tempo di WRF misurato dal flusso: 9234 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.8 minuti di runner.**
- **Costante: 1.69 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-01_21:00:54 → 2025-03-02_06:00:00.
