# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 267 | 3345 | 12.529 | 12.529 | 4.00 |
| d02 | 801 | 3135 | 3.913 | 3.903 | 4.00 |
| d03 | 2403 | 2145 | 0.893 | 0.890 | 4.00 |

- Scrittura dei file: 24 s in tutto.
- Tempo di WRF misurato dal flusso: 3440 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.9 minuti di runner.**
- **Costante: 1.41 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_12:00:54 → 2025-01-12_16:00:18.
