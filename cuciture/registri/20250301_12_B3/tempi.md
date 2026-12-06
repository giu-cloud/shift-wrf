# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 267 | 3568 | 13.361 | 13.343 | 4.00 |
| d02 | 801 | 3354 | 4.187 | 4.179 | 4.00 |
| d03 | 2403 | 2301 | 0.958 | 0.956 | 4.00 |

- Scrittura dei file: 30 s in tutto.
- Tempo di WRF misurato dal flusso: 3698 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 14.8 minuti di runner.**
- **Costante: 1.50 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-02_00:00:54 → 2025-03-02_04:00:18.
