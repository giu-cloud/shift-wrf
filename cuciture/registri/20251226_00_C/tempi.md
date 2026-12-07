# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 867 | 13785 | 15.899 | 15.905 | 13.01 |
| d02 | 2601 | 12953 | 4.980 | 4.979 | 13.01 |
| d03 | 7803 | 8980 | 1.151 | 1.151 | 13.01 |

- Scrittura dei file: 98 s in tutto.
- Tempo di WRF misurato dal flusso: 13960 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 17.7 minuti di runner.**
- **Costante: 1.78 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-12-26_03:00:54 → 2025-12-26_16:00:18.
