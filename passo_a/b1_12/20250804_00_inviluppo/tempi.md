# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 7773 | 12.956 | 12.956 | 9.00 |
| d02 | 1800 | 7307 | 4.059 | 4.054 | 9.00 |
| d03 | 5400 | 5077 | 0.940 | 0.939 | 9.00 |

- Scrittura dei file: 51 s in tutto.
- Tempo di WRF misurato dal flusso: 7925 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 14.4 minuti di runner.**
- **Costante: 1.45 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-08-04_09:00:54 → 2025-08-04_18:00:00.
