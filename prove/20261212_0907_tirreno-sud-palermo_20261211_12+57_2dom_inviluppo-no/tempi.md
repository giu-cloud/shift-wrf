# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 8880 | 2.960 | 2.958 | 15.00 |
| d02 | 9000 | 1748 | 0.194 | 0.194 | 15.00 |

- Scrittura dei file: 48 s in tutto.
- Tempo di WRF misurato dal flusso: 8976 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 9.9 minuti di runner.**
- **Costante: 1.02 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_21:00:18 → 2026-12-14_12:00:00.
