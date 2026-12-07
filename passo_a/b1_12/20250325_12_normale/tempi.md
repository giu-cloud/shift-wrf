# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 6590 | 10.984 | 10.987 | 9.00 |
| d02 | 1800 | 6211 | 3.451 | 3.449 | 9.00 |
| d03 | 5400 | 4333 | 0.802 | 0.802 | 9.00 |

- Scrittura dei file: 50 s in tutto.
- Tempo di WRF misurato dal flusso: 6691 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.2 minuti di runner.**
- **Costante: 1.23 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-25_21:00:54 → 2025-03-26_06:00:00.
