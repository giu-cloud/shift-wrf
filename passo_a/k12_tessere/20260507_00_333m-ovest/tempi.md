# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 600 | 15983 | 26.638 | 26.931 | 9.00 |
| d02 | 1800 | 15638 | 8.688 | 8.717 | 9.00 |
| d03 | 5400 | 13957 | 2.585 | 2.588 | 9.00 |
| d04 | 14400 | 8802 | 0.611 | 0.611 | 6.00 |

- Scrittura dei file: 64 s in tutto.
- Tempo di WRF misurato dal flusso: 16073 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 29.9 minuti di runner.**
- **Costante: 0.78 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-05-07_09:00:54 → 2026-05-07_18:00:00.
- d04 parte alle 2026-05-07_12:00:01: prima 10.3 minuti di runner per ora, dopo 39.2.
