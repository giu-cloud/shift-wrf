# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 10820 | 3.607 | 3.604 | 15.00 |
| d02 | 9000 | 2181 | 0.242 | 0.242 | 15.00 |

- Scrittura dei file: 56 s in tutto.
- Tempo di WRF misurato dal flusso: 10925 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.0 minuti di runner.**
- **Costante: 1.24 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-14_21:00:18 → 2026-12-15_12:00:00.
