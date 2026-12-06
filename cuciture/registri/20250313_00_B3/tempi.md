# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 267 | 4073 | 15.254 | 15.227 | 4.00 |
| d02 | 801 | 3815 | 4.763 | 4.748 | 4.00 |
| d03 | 2403 | 2615 | 1.088 | 1.085 | 4.00 |

- Scrittura dei file: 32 s in tutto.
- Tempo di WRF misurato dal flusso: 4247 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 16.9 minuti di runner.**
- **Costante: 1.71 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2025-03-13_12:00:54 → 2025-03-13_16:00:18.
