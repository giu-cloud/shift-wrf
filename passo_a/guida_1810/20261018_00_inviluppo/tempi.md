# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 7743 | 12.905 | 12.895 | 9.00 |
| d02 | 1800 | 7284 | 4.047 | 4.041 | 9.00 |
| d03 | 5400 | 5038 | 0.933 | 0.932 | 9.00 |

- Scrittura dei file: 52 s in tutto.
- Tempo di WRF misurato dal flusso: 7894 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 14.3 minuti di runner.**
- **Costante: 1.45 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-10-18_09:00:54 → 2026-10-18_18:00:00.
