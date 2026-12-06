# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 200 | 1858 | 9.292 | 9.269 | 1.00 |
| d02 | 600 | 1658 | 2.763 | 2.757 | 1.00 |
| d03 | 2400 | 1011 | 0.421 | 0.421 | 1.00 |

- Scrittura dei file: 6 s in tutto.
- Tempo di WRF misurato dal flusso: 1960 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 30.9 minuti di runner.**
- **Costante: 1.21 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-11-21_00:00:18 → 2026-11-21_01:00:00.
