# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 467 | 7836 | 16.779 | 16.788 | 7.00 |
| d02 | 1401 | 7344 | 5.242 | 5.235 | 7.00 |
| d03 | 4203 | 5024 | 1.195 | 1.194 | 7.00 |

- Scrittura dei file: 57 s in tutto.
- Tempo di WRF misurato dal flusso: 8008 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 18.7 minuti di runner.**
- **Costante: 1.88 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_09:00:54 → 2025-01-12_16:00:18.
