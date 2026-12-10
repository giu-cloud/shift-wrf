# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 10779 | 3.593 | 3.588 | 15.00 |
| d02 | 9000 | 2203 | 0.245 | 0.245 | 15.00 |

- Scrittura dei file: 57 s in tutto.
- Tempo di WRF misurato dal flusso: 10889 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.0 minuti di runner.**
- **Costante: 1.23 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-11_09:00:18 → 2026-12-12_00:00:00.
