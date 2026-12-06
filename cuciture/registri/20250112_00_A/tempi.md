# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 6098 | 10.163 | 10.184 | 9.00 |
| d02 | 1800 | 5745 | 3.192 | 3.193 | 9.00 |
| d03 | 5400 | 4010 | 0.743 | 0.742 | 9.00 |

- Scrittura dei file: 42 s in tutto.
- Tempo di WRF misurato dal flusso: 6182 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 11.3 minuti di runner.**
- **Costante: 1.14 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-01-12_06:00:54 → 2025-01-12_15:00:00.
