# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 7597 | 12.661 | 12.664 | 9.00 |
| d02 | 1800 | 7130 | 3.961 | 3.957 | 9.00 |
| d03 | 5400 | 4889 | 0.905 | 0.904 | 9.00 |

- Scrittura dei file: 53 s in tutto.
- Tempo di WRF misurato dal flusso: 7748 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 14.1 minuti di runner.**
- **Costante: 1.42 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-08_09:00:54 → 2026-05-08_18:00:00.
