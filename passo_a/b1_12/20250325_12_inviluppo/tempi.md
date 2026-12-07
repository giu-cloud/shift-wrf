# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 7589 | 12.648 | 12.649 | 9.00 |
| d02 | 1800 | 7160 | 3.978 | 3.976 | 9.00 |
| d03 | 5400 | 5002 | 0.926 | 0.926 | 9.00 |

- Scrittura dei file: 55 s in tutto.
- Tempo di WRF misurato dal flusso: 7740 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 14.1 minuti di runner.**
- **Costante: 1.42 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-25_21:00:54 → 2025-03-26_06:00:00.
