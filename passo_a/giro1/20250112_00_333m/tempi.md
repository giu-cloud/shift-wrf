# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 14516 | 24.194 | 24.394 | 9.00 |
| d02 | 1800 | 14055 | 7.809 | 7.826 | 9.00 |
| d03 | 5400 | 11851 | 2.195 | 2.196 | 9.00 |
| d04 | 14400 | 6025 | 0.418 | 0.418 | 6.00 |

- Scrittura dei file: 65 s in tutto.
- Tempo di WRF misurato dal flusso: 14616 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 27.1 minuti di runner.**
- **Costante: 1.05 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_09:00:54 → 2025-01-12_18:00:00.
- d04 parte alle 2025-01-12_12:00:01: prima 14.1 minuti di runner per ora, dopo 33.3.
