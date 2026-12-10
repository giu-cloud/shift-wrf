# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 9901 | 3.300 | 3.299 | 15.00 |
| d02 | 9000 | 6871 | 0.763 | 0.763 | 15.00 |

- Scrittura dei file: 29 s in tutto.
- Tempo di WRF misurato dal flusso: 10003 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 11.0 minuti di runner.**
- **Costante: 1.15 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-12_21:00:18 → 2026-12-13_12:00:00.
