# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 7570 | 12.617 | 12.606 | 9.00 |
| d02 | 1800 | 7113 | 3.952 | 3.946 | 9.00 |
| d03 | 5400 | 4918 | 0.911 | 0.910 | 9.00 |

- Scrittura dei file: 52 s in tutto.
- Tempo di WRF misurato dal flusso: 7721 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 14.0 minuti di runner.**
- **Costante: 1.41 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-13_09:00:54 → 2025-03-13_18:00:00.
