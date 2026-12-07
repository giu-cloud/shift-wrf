# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 467 | 7090 | 15.181 | 15.177 | 7.00 |
| d02 | 1401 | 6637 | 4.737 | 4.728 | 7.00 |
| d03 | 4203 | 4535 | 1.079 | 1.077 | 7.00 |

- Scrittura dei file: 51 s in tutto.
- Tempo di WRF misurato dal flusso: 7221 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.9 minuti di runner.**
- **Costante: 1.70 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-05-24_09:00:54 → 2025-05-24_16:00:18.
