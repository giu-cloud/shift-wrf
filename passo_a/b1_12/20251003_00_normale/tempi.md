# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 5799 | 9.665 | 9.656 | 9.00 |
| d02 | 1800 | 5472 | 3.040 | 3.036 | 9.00 |
| d03 | 5400 | 3863 | 0.715 | 0.715 | 9.00 |

- Scrittura dei file: 40 s in tutto.
- Tempo di WRF misurato dal flusso: 5886 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 10.7 minuti di runner.**
- **Costante: 1.08 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-10-03_09:00:54 → 2025-10-03_18:00:00.
