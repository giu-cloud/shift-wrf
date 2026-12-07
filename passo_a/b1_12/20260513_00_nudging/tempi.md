# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9745 | 16.241 | 16.233 | 9.00 |
| d02 | 1800 | 9002 | 5.001 | 4.993 | 9.00 |
| d03 | 5400 | 5959 | 1.104 | 1.102 | 9.00 |

- Scrittura dei file: 68 s in tutto.
- Tempo di WRF misurato dal flusso: 9898 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.0 minuti di runner.**
- **Costante: 1.82 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-13_09:00:54 → 2026-05-13_18:00:00.
