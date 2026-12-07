# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9431 | 15.719 | 15.712 | 9.00 |
| d02 | 1800 | 8844 | 4.913 | 4.907 | 9.00 |
| d03 | 5400 | 6086 | 1.127 | 1.126 | 9.00 |

- Scrittura dei file: 67 s in tutto.
- Tempo di WRF misurato dal flusso: 9606 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 17.5 minuti di runner.**
- **Costante: 1.76 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-07_09:00:54 → 2026-05-07_18:00:00.
