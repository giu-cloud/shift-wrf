# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 7539 | 12.566 | 12.552 | 9.00 |
| d02 | 1800 | 7071 | 3.928 | 3.922 | 9.00 |
| d03 | 5400 | 4845 | 0.897 | 0.896 | 9.00 |

- Scrittura dei file: 51 s in tutto.
- Tempo di WRF misurato dal flusso: 7690 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 13.9 minuti di runner.**
- **Costante: 1.41 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-05-12_09:00:54 → 2025-05-12_18:00:00.
