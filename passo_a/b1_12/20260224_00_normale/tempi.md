# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 9066 | 15.110 | 15.099 | 9.00 |
| d02 | 1800 | 8502 | 4.723 | 4.716 | 9.00 |
| d03 | 5400 | 5843 | 1.082 | 1.081 | 9.00 |

- Scrittura dei file: 64 s in tutto.
- Tempo di WRF misurato dal flusso: 9240 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.8 minuti di runner.**
- **Costante: 1.69 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-02-24_09:00:54 → 2026-02-24_18:00:00.
