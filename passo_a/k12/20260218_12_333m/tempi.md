# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 17060 | 28.433 | 28.663 | 9.00 |
| d02 | 1800 | 16558 | 9.199 | 9.221 | 9.00 |
| d03 | 5400 | 14074 | 2.606 | 2.609 | 9.00 |
| d04 | 14400 | 7230 | 0.502 | 0.502 | 6.00 |

- Scrittura dei file: 82 s in tutto.
- Tempo di WRF misurato dal flusso: 17233 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 31.8 minuti di runner.**
- **Costante: 1.24 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-02-18_21:00:54 → 2026-02-19_06:00:00.
- d04 parte alle 2026-02-19_00:00:01: prima 15.8 minuti di runner per ora, dopo 39.5.
