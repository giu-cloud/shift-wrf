# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 267 | 3184 | 11.925 | 11.917 | 4.00 |
| d02 | 801 | 2986 | 3.728 | 3.716 | 4.00 |
| d03 | 2403 | 2071 | 0.862 | 0.860 | 4.00 |

- Scrittura dei file: 23 s in tutto.
- Tempo di WRF misurato dal flusso: 3284 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.2 minuti di runner.**
- **Costante: 1.34 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-12-26_12:00:54 → 2025-12-26_16:00:18.
