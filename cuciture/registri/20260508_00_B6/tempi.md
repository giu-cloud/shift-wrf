# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 467 | 5790 | 12.399 | 12.401 | 7.00 |
| d02 | 1401 | 5430 | 3.876 | 3.870 | 7.00 |
| d03 | 4203 | 3710 | 0.883 | 0.881 | 7.00 |

- Scrittura dei file: 42 s in tutto.
- Tempo di WRF misurato dal flusso: 5941 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.8 minuti di runner.**
- **Costante: 1.39 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-08_09:00:54 → 2026-05-08_16:00:18.
