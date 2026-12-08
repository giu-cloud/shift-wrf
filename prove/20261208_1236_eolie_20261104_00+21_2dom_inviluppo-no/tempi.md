# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 10457 | 3.486 | 3.484 | 15.00 |
| d02 | 9000 | 7310 | 0.812 | 0.812 | 15.00 |

- Scrittura dei file: 29 s in tutto.
- Tempo di WRF misurato dal flusso: 10559 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 11.6 minuti di runner.**
- **Costante: 1.22 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-11-04_21:00:18 → 2026-11-05_12:00:00.
