# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 18245 | 30.408 | 30.662 | 9.00 |
| d02 | 1800 | 17722 | 9.845 | 9.870 | 9.00 |
| d03 | 5400 | 15139 | 2.803 | 2.806 | 9.00 |
| d04 | 14400 | 7847 | 0.545 | 0.545 | 6.00 |

- Scrittura dei file: 86 s in tutto.
- Tempo di WRF misurato dal flusso: 18419 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 34.1 minuti di runner.**
- **Costante: 1.32 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-01_21:00:54 → 2025-03-02_06:00:00.
- d04 parte alle 2025-03-02_00:00:01: prima 16.6 minuti di runner per ora, dopo 42.3.
