# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9771 | 16.285 | 16.262 | 9.00 |
| d02 | 1800 | 9105 | 5.058 | 5.049 | 9.00 |
| d03 | 5400 | 6074 | 1.125 | 1.123 | 9.00 |

- Scrittura dei file: 67 s in tutto.
- Tempo di WRF misurato dal flusso: 9924 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.1 minuti di runner.**
- **Costante: 1.82 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-05-12_09:00:54 → 2025-05-12_18:00:00.
