# Velocità di WRF sul runner

| Dominio | Passi | Secondi (somma) | Media per passo (s) | Media senza i primi 10 | Ore simulate |
|---|---|---|---|---|---|
| d01 | 3600 | 8083 | 2.245 | 2.242 | 18.00 |
| d02 | 10800 | 2235 | 0.207 | 0.207 | 18.00 |

- Scrittura dei file: 53 s in tutto.
- Tempo di WRF misurato dal flusso: 8184 s (comprese le tabelle di Thompson e l'avvio).
- Il tempo di un passo di d01 comprende quelli dei domini annidati: il totale è quello di d01.
- **Calcolo per ora di previsione (a regime): 7.5 minuti di runner.**
- **Costante: 1.19 µs per punto e per passo** (stima della fase 0: 3, forchetta 2-4,5, più il 20% di contorno).
- Primo e ultimo passo di d01: 2026-04-11_06:00:18 → 2026-04-12_00:00:00.
