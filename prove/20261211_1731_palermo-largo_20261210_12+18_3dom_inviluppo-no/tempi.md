# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 1400 | 14606 | 10.433 | 10.477 | 7.00 |
| d02 | 4200 | 12659 | 3.014 | 3.019 | 7.00 |
| d03 | 9600 | 7968 | 0.830 | 0.829 | 4.00 |

- Scrittura dei file: 60 s in tutto.
- Tempo di WRF misurato dal flusso: 14781 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 34.9 minuti di runner.**
- **Costante: 1.17 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-12-11_06:00:18 → 2026-12-11_13:00:00.
- d03 parte alle 2026-12-11_09:00:01: prima 12.8 minuti di runner per ora, dopo 51.2.
