# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 5781 | 9.635 | 9.635 | 9.00 |
| d02 | 1800 | 5452 | 3.029 | 3.026 | 9.00 |
| d03 | 5400 | 3829 | 0.709 | 0.708 | 9.00 |

- Scrittura dei file: 42 s in tutto.
- Tempo di WRF misurato dal flusso: 5869 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 10.7 minuti di runner.**
- **Costante: 1.08 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-12-26_09:00:54 → 2025-12-26_18:00:00.
