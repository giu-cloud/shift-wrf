# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 267 | 2411 | 9.029 | 9.028 | 4.00 |
| d02 | 801 | 2268 | 2.831 | 2.824 | 4.00 |
| d03 | 2403 | 1571 | 0.654 | 0.652 | 4.00 |

- Scrittura dei file: 19 s in tutto.
- Tempo di WRF misurato dal flusso: 2496 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 10.0 minuti di runner.**
- **Costante: 1.01 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-05-24_12:00:54 → 2025-05-24_16:00:18.
