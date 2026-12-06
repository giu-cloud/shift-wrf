# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1 | 17 | 16.842 | 16.842 | 0.01 |
| d02 | 3 | 12 | 3.855 | 3.855 | 0.01 |
| d03 | 10 | 5 | 0.501 | 0.501 | 0.01 |

- Scrittura dei file: 2 s in tutto.
- Tempo di WRF misurato dal flusso: 128 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 56.1 minuti di runner.**
- **Costante: 2.51 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-11-21_00:00:18 → 2026-11-21_00:00:18.
