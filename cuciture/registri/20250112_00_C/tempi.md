# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 867 | 14731 | 16.990 | 17.013 | 13.01 |
| d02 | 2601 | 13846 | 5.323 | 5.324 | 13.01 |
| d03 | 7803 | 9594 | 1.229 | 1.229 | 13.01 |

- Scrittura dei file: 102 s in tutto.
- Tempo di WRF misurato dal flusso: 14904 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.9 minuti di runner.**
- **Costante: 1.91 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_03:00:54 → 2025-01-12_16:00:18.
