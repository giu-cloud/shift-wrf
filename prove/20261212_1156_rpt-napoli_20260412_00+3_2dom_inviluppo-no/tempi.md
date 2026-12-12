# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3600 | 6288 | 1.747 | 1.746 | 18.00 |
| d02 | 10800 | 1531 | 0.142 | 0.142 | 18.00 |

- Scrittura dei file: 44 s in tutto.
- Tempo di WRF misurato dal flusso: 6374 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 5.8 minuti di runner.**
- **Costante: 0.98 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-04-12_03:00:18 → 2026-04-12_21:00:00.
