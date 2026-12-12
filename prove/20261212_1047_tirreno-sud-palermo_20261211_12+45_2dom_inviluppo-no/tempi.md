# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 14796 | 4.932 | 4.924 | 15.00 |
| d02 | 9000 | 2965 | 0.329 | 0.329 | 15.00 |

- Scrittura dei file: 77 s in tutto.
- Tempo di WRF misurato dal flusso: 14978 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.4 minuti di runner.**
- **Costante: 1.69 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_09:00:18 → 2026-12-14_00:00:00.
