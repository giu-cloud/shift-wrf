# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 200 | 3005 | 15.024 | 14.956 | 1.00 |
| d02 | 600 | 2757 | 4.595 | 4.574 | 1.00 |
| d03 | 2400 | 1914 | 0.798 | 0.795 | 1.00 |

- Scrittura dei file: 8 s in tutto.
- Tempo di WRF misurato dal flusso: 3156 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 49.9 minuti di runner.**
- **Costante: 1.31 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-11-04_09:00:18 → 2026-11-04_10:00:00.
