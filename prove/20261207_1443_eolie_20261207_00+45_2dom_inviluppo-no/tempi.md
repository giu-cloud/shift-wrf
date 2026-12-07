# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 15032 | 5.011 | 5.009 | 15.00 |
| d02 | 9000 | 10563 | 1.174 | 1.173 | 15.00 |

- Scrittura dei file: 40 s in tutto.
- Tempo di WRF misurato dal flusso: 15208 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.7 minuti di runner.**
- **Costante: 1.75 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-08_21:00:18 → 2026-12-09_12:00:00.
