# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 200 | 2117 | 10.585 | 10.565 | 1.00 |
| d02 | 600 | 1889 | 3.148 | 3.142 | 1.00 |
| d03 | 2400 | 1154 | 0.481 | 0.480 | 1.33 |

- Scrittura dei file: 6 s in tutto.
- Tempo di WRF misurato dal flusso: 2269 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 35.2 minuti di runner.**
- **Costante: 1.58 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-11-21_00:00:18 → 2026-11-21_01:00:00.
