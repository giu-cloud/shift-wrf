# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 2200 | 17940 | 8.155 | 8.174 | 11.00 |
| d02 | 6600 | 15232 | 2.308 | 2.310 | 11.00 |
| d03 | 12000 | 9127 | 0.761 | 0.760 | 5.00 |

- Scrittura dei file: 84 s in tutto.
- Tempo di WRF misurato dal flusso: 18121 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 27.2 minuti di runner.**
- **Costante: 0.91 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-13_00:00:18 → 2026-12-13_11:00:00.
- d03 parte alle 2026-12-13_06:00:01: prima 10.6 minuti di runner per ora, dopo 47.0.
