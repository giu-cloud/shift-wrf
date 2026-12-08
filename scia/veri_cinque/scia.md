# Rapporto di scia, rumore del radar, soglie alla cieca (F64)

Scene con fondo ≥ 4 m/s: 5 su 5. Isole finte valide: 25.

**Rumore del radar** (deviazione standard del rapporto sulle isole finte): **0.029** (media 0.997)

## Soglie alla cieca

| ombra | accelerazione | eventi ECMWF | eventi radar sulle isole finte | passa |
|---|---|---|---|---|
| 0.70 | 1.20 | 0 | 0 | sì |
| 0.75 | 1.15 | 0 | 0 | sì |
| 0.80 | 1.10 | 2 | 1 | sì |

**Scelte:** 0.80 e 1.10

## Rapporto di scia: errore contro il radar (media dei valori assoluti, coppie isola-scena)

| campo | errore | coppie |
|---|---|---|
| ECMWF del prodotto | 0.077 | 21 |
| ECMWF della corsa | 0.075 | 21 |
| ICON-2I | 0.041 | 13 |
| Phoenician 1 km | 0.084 | 21 |
| Phoenician 3 km | 0.076 | 21 |

Due campi che differiscono meno del rumore (0.029) sono pari.

**Sulle stesse coppie per tutti** (quelle dove c'è ICON-2I, F66.8):

| campo | errore | coppie |
|---|---|---|
| ECMWF del prodotto | 0.051 | 13 |
| ECMWF della corsa | 0.050 | 13 |
| ICON-2I | 0.041 | 13 |
| Phoenician 1 km | 0.042 | 13 |
| Phoenician 3 km | 0.034 | 13 |

**Il riquadro stretto verso il minimo del radar** (F66.9): largo quanto l'isola, girato entro ±30° dove il radar ha il vento più basso; fianchi uguali.

- Il radar si scosta da 1: riquadro di sempre 0.066 (21 coppie); riquadro stretto 0.111 (22 coppie).

| campo | errore contro il radar, riquadro stretto | coppie |
|---|---|---|
| ECMWF del prodotto | 0.111 | 22 |
| ECMWF della corsa | 0.111 | 22 |
| ICON-2I | 0.051 | 14 |
| Phoenician 1 km | 0.089 | 22 |
| Phoenician 3 km | 0.087 | 22 |

## Eventi con le soglie scelte (seconda riga)

| campo | riquadri guardati | eventi radar | presi | mancati | inventati | disegnati | presi / radar | inventati / disegnati | lunghezze |
|---|---|---|---|---|---|---|---|---|---|
| ECMWF del prodotto | 32 | 6 | 1 | 5 | 0 | 1 | 0.17 | 0.00 | +nan (0) |
| ECMWF della corsa | 32 | 6 | 0 | 6 | 0 | 0 | 0.00 | nan | +nan (0) |
| ICON-2I | 21 | 1 | 1 | 0 | 3 | 4 | 1.00 | 0.75 | +nan (0) |
| Phoenician 1 km | 32 | 6 | 2 | 4 | 4 | 6 | 0.33 | 0.67 | +nan (0) |
| Phoenician 3 km | 32 | 6 | 1 | 5 | 2 | 3 | 0.17 | 0.67 | +2.0 (1) |

## Kothon contro il chilometro (sezione 4.3)

Coppie in cui differiscono più del rumore: 0; Kothon più vicino al radar: 0. **Esito: in mezzo (meno di 20 coppie contate: 0).**

## Per scena

- 2026-11-04 17:04 (fondo 5.7 m/s): Alicudi: radar 0.89, ECMWF 1.01, Phoenician 1km 0.98, Phoenician 3km 0.99, ECMWF 1.00; Filicudi: radar 0.98, ECMWF 1.00, Phoenician 1km 0.94, Phoenician 3km 0.98, ECMWF 1.00; Salina: ECMWF 1.01, Phoenician 1km 0.75, Phoenician 3km 0.82, ECMWF 1.01; Lipari-Vulcano: Phoenician 1km 1.04, Phoenician 3km 1.01, ECMWF 1.01; Panarea: ; Stromboli: 
- 2026-11-05 05:03 (fondo 5.6 m/s): Alicudi: radar 0.79, ECMWF 1.01, Phoenician 1km 1.13, Phoenician 3km 1.12, ECMWF 1.00; Filicudi: radar 1.08, ECMWF 0.97, Phoenician 1km 0.99, Phoenician 3km 1.00, ECMWF 1.00; Salina: radar 1.20, ECMWF 0.98, Phoenician 1km 0.87, Phoenician 3km 0.91, ECMWF 0.99; Lipari-Vulcano: radar 0.90, ECMWF 1.06, Phoenician 1km 1.23, Phoenician 3km 1.21, ECMWF 1.09; Panarea: radar 0.99, ECMWF 1.00, Phoenician 1km 0.98, Phoenician 3km 0.98, ECMWF 1.00; Stromboli: radar 0.90, ECMWF 1.00, Phoenician 1km 0.90, Phoenician 3km 0.94, ECMWF 1.00
- 2026-11-28 17:04 (fondo 6.4 m/s): Alicudi: radar 0.98, ECMWF 1.02, Phoenician 1km 0.99, Phoenician 3km 0.99, ICON-2I 0.94, ECMWF 1.01; Filicudi: ECMWF 1.00, Phoenician 1km 0.99, Phoenician 3km 0.99, ICON-2I 0.96, ECMWF 1.00; Salina: Phoenician 1km 0.93, Phoenician 3km 0.91, ICON-2I 0.79, ECMWF 1.02; Lipari-Vulcano: Phoenician 1km 1.19, Phoenician 3km 1.21, ICON-2I 1.04, ECMWF 1.09; Panarea: ; Stromboli: 
- 2026-11-29 05:03 (fondo 8.4 m/s): Alicudi: radar 1.06, ECMWF 1.00, Phoenician 1km 0.98, Phoenician 3km 0.98, ICON-2I 0.99, ECMWF 1.00; Filicudi: radar 0.99, ECMWF 0.99, Phoenician 1km 0.94, Phoenician 3km 0.96, ICON-2I 0.96, ECMWF 0.99; Salina: radar 0.96, ECMWF 0.97, Phoenician 1km 0.89, Phoenician 3km 0.90, ICON-2I 0.92, ECMWF 0.98; Lipari-Vulcano: radar 0.96, ECMWF 1.04, Phoenician 1km 0.94, Phoenician 3km 0.95, ICON-2I 0.95, ECMWF 1.02; Panarea: radar 1.00, ECMWF 1.01, Phoenician 1km 0.99, Phoenician 3km 1.00, ICON-2I 1.00, ECMWF 1.01; Stromboli: radar 0.91, ECMWF 0.97, Phoenician 1km 0.96, Phoenician 3km 0.96, ICON-2I 0.98, ECMWF 0.99
- 2026-12-05 16:55 (fondo 5.3 m/s): Alicudi: radar 1.00, ECMWF 1.01, Phoenician 1km 0.98, Phoenician 3km 0.99, ICON-2I 0.98, ECMWF 1.01; Filicudi: radar 0.93, ECMWF 1.00, Phoenician 1km 0.95, Phoenician 3km 0.97, ICON-2I 0.99, ECMWF 1.00; Salina: radar 0.88, ECMWF 0.99, Phoenician 1km 0.81, Phoenician 3km 0.82, ICON-2I 0.89, ECMWF 0.99; Lipari-Vulcano: radar 0.94, ECMWF 1.12, Phoenician 1km 0.91, Phoenician 3km 0.92, ICON-2I 0.90, ECMWF 1.10; Panarea: radar 1.04, ECMWF 1.01, Phoenician 1km 0.97, Phoenician 3km 0.98, ICON-2I 0.95, ECMWF 1.01; Stromboli: radar 0.99, ECMWF 1.00, Phoenician 1km 0.94, Phoenician 3km 0.95, ICON-2I 0.93, ECMWF 1.01
