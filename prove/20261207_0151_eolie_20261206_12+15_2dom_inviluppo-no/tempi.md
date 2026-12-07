# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3000 | 14623 | 4.874 | 4.871 | 15.00 |
| d02 | 9000 | 10211 | 1.135 | 1.134 | 15.00 |

- Scrittura dei file: 40 s in tutto.
- Tempo di WRF misurato dal flusso: 14798 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.2 minuti di runner.**
- **Costante: 1.70 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-07_03:00:18 → 2026-12-07_18:00:00.
