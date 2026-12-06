# La striscia di calma lungo le coste (d03, 333 m)

- Vecchia (costa di WPS): `vecchia`, istanti 00:30, 00:45, 01:00.
- Nuova (costa da WorldCover): `nuova`, istanti 00:30, 00:45, 01:00.
- E, celle da terra a mare: 326. R, celle di mare tra 1 e 3 km dalla costa vera: 1672.

| | Mediana in E (m/s) | Mediana in R (m/s) | Rapporto E/R |
|---|---|---|---|
| Vecchia | 5.00 | 8.68 | 0.58 |
| Nuova | 7.61 | 8.86 | **0.86** |

**Esito, con la soglia fissata prima (rapporto nella nuova almeno 0,8): passa.**

Celle E per distanza del centro dalla costa vera:

| Distanza | Celle | Vecchia (m/s) | Nuova (m/s) |
|---|---|---|---|
| centro in terra vera | 4 | 7.18 | 8.65 |
| mare, entro mezza maglia | 61 | 4.61 | 6.08 |
| mare, oltre mezza maglia (terra falsa) | 261 | 5.13 | 7.41 |

Forza media sulle celle con il centro in mare vero, per fasce di distanza dalla costa vera:

| Fascia | Celle | Vecchia (m/s) | Nuova (m/s) | Celle segnate terra, vecchia | nuova |
|---|---|---|---|---|---|
| 0-333 m | 235 | 5.99 | 6.88 | 138 | 5 |
| 333-667 m | 245 | 6.42 | 7.52 | 107 | 0 |
| 667-1000 m | 252 | 7.07 | 7.96 | 62 | 0 |
| 1000-2000 m | 820 | 7.92 | 8.29 | 17 | 0 |
| 2000-3000 m | 869 | 8.31 | 8.56 | 0 | 0 |
| 3000-6000 m | 2274 | 8.33 | 8.52 | 0 | 0 |
