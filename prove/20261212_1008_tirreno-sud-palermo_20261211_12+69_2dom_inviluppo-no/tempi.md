# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 12480 | 4.160 | 4.154 | 15.00 |
| d02 | 9000 | 2538 | 0.282 | 0.282 | 15.00 |

- Scrittura dei file: 62 s in tutto.
- Tempo di WRF misurato dal flusso: 12635 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.8 minuti di runner.**
- **Costante: 1.43 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-14_09:00:18 → 2026-12-15_00:00:00.
