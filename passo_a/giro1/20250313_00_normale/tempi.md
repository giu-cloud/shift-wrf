# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 6753 | 11.255 | 11.246 | 9.00 |
| d02 | 1800 | 6331 | 3.517 | 3.511 | 9.00 |
| d03 | 5400 | 4358 | 0.807 | 0.806 | 9.00 |

- Scrittura dei file: 47 s in tutto.
- Tempo di WRF misurato dal flusso: 6853 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 12.5 minuti di runner.**
- **Costante: 1.26 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-13_09:00:54 → 2025-03-13_18:00:00.
