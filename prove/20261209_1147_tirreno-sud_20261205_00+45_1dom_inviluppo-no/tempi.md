# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 4200 | 8974 | 2.137 | 2.136 | 21.00 |

- Scrittura dei file: 58 s in tutto.
- Tempo di WRF misurato dal flusso: 9063 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 7.1 minuti di runner.**
- **Costante: 0.95 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-06_21:00:18 → 2026-12-07_18:00:00.
