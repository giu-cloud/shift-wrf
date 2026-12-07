# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 11636 | 3.879 | 3.874 | 15.00 |
| d02 | 9000 | 8222 | 0.914 | 0.913 | 15.00 |

- Scrittura dei file: 31 s in tutto.
- Tempo di WRF misurato dal flusso: 11787 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.9 minuti di runner.**
- **Costante: 1.35 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-08_09:00:18 → 2026-12-09_00:00:00.
