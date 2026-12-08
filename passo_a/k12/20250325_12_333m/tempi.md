# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 15242 | 25.403 | 25.622 | 9.00 |
| d02 | 1800 | 14814 | 8.230 | 8.252 | 9.00 |
| d03 | 5400 | 12667 | 2.346 | 2.348 | 9.00 |
| d04 | 14400 | 6572 | 0.456 | 0.456 | 6.00 |

- Scrittura dei file: 70 s in tutto.
- Tempo di WRF misurato dal flusso: 15393 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 28.5 minuti di runner.**
- **Costante: 1.10 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-25_21:00:54 → 2025-03-26_06:00:00.
- d04 parte alle 2025-03-26_00:00:01: prima 13.7 minuti di runner per ora, dopo 35.5.
