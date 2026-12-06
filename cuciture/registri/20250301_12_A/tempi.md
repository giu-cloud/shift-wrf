# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 8903 | 14.839 | 14.829 | 9.00 |
| d02 | 1800 | 8391 | 4.662 | 4.658 | 9.00 |
| d03 | 5400 | 5832 | 1.080 | 1.079 | 9.00 |

- Scrittura dei file: 67 s in tutto.
- Tempo di WRF misurato dal flusso: 9078 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.5 minuti di runner.**
- **Costante: 1.66 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-01_18:00:54 → 2025-03-02_03:00:00.
