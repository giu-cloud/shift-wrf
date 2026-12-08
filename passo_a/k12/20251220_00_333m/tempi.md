# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 14138 | 23.564 | 23.757 | 9.00 |
| d02 | 1800 | 13708 | 7.616 | 7.632 | 9.00 |
| d03 | 5400 | 11628 | 2.153 | 2.155 | 9.00 |
| d04 | 14400 | 5961 | 0.414 | 0.414 | 6.00 |

- Scrittura dei file: 62 s in tutto.
- Tempo di WRF misurato dal flusso: 14239 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 26.4 minuti di runner.**
- **Costante: 1.02 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-12-20_09:00:54 → 2025-12-20_18:00:00.
- d04 parte alle 2025-12-20_12:00:01: prima 13.7 minuti di runner per ora, dopo 32.4.
