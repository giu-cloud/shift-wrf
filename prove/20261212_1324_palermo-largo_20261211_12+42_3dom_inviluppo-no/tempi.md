# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 5088 | 3.635 | 3.649 | 7.00 |
| d02 | 4200 | 4399 | 1.047 | 1.049 | 7.00 |
| d03 | 9600 | 2769 | 0.288 | 0.288 | 4.00 |

- Scrittura dei file: 51 s in tutto.
- Tempo di WRF misurato dal flusso: 5142 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.2 minuti di runner.**
- **Costante: 0.41 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_06:00:18 → 2026-12-13_13:00:00.
- d03 parte alle 2026-12-13_09:00:01: prima 4.2 minuti di runner per ora, dopo 18.1.
