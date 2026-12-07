# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 19171 | 31.952 | 32.217 | 9.00 |
| d02 | 1800 | 18583 | 10.324 | 10.347 | 9.00 |
| d03 | 5400 | 15815 | 2.929 | 2.931 | 9.00 |
| d04 | 14400 | 8082 | 0.561 | 0.561 | 6.00 |

- Scrittura dei file: 86 s in tutto.
- Tempo di WRF misurato dal flusso: 19345 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 35.8 minuti di runner.**
- **Costante: 1.39 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-12-26_09:00:54 → 2025-12-26_18:00:00.
- d04 parte alle 2025-12-26_12:00:01: prima 18.1 minuti di runner per ora, dopo 44.2.
