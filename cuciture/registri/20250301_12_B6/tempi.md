# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 467 | 5720 | 12.248 | 12.238 | 7.00 |
| d02 | 1401 | 5402 | 3.856 | 3.852 | 7.00 |
| d03 | 4203 | 3776 | 0.898 | 0.898 | 7.00 |

- Scrittura dei file: 43 s in tutto.
- Tempo di WRF misurato dal flusso: 5869 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.6 minuti di runner.**
- **Costante: 1.37 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-01_21:00:54 → 2025-03-02_04:00:18.
