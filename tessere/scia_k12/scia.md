# Rapporto di scia, rumore del radar, soglie alla cieca (F64)

Scene con fondo ≥ 4 m/s: 11 su 12. Isole finte valide: 29.

**Rumore del radar** (deviazione standard del rapporto sulle isole finte): **0.035** (media 0.990)

## Soglie alla cieca

| ombra | accelerazione | eventi ECMWF | eventi radar sulle isole finte | passa |
|---|---|---|---|---|
| 0.70 | 1.20 | 0 | 1 | sì |
| 0.75 | 1.15 | 0 | 1 | sì |
| 0.80 | 1.10 | 2 | 2 | sì |

**Scelte:** 0.80 e 1.10

## Rapporto di scia: errore contro il radar (media dei valori assoluti, coppie isola-scena)

| campo | errore | coppie |
|---|---|---|
| ECMWF del prodotto | 0.094 | 38 |
| ECMWF della corsa | 0.086 | 38 |
| Kothon 333 m | 0.095 | 13 |
| Phoenician 1 km | 0.084 | 38 |

Due campi che differiscono meno del rumore (0.035) sono pari.

**Sulle stesse coppie per tutti** (quelle dove c'è ICON-2I, F66.8):

| campo | errore | coppie |
|---|---|---|
| ECMWF del prodotto | nan | 0 |
| ECMWF della corsa | nan | 0 |
| Kothon 333 m | nan | 0 |
| Phoenician 1 km | nan | 0 |

**Il riquadro stretto verso il minimo del radar** (F66.9): largo quanto l'isola, girato entro ±30° dove il radar ha il vento più basso; fianchi uguali.

- Il radar si scosta da 1: riquadro di sempre 0.084 (38 coppie); riquadro stretto 0.102 (41 coppie).

| campo | errore contro il radar, riquadro stretto | coppie |
|---|---|---|
| ECMWF del prodotto | 0.107 | 41 |
| ECMWF della corsa | 0.097 | 41 |
| Kothon 333 m | 0.096 | 15 |
| Phoenician 1 km | 0.091 | 41 |

## Eventi con le soglie scelte (seconda riga)

| campo | riquadri guardati | eventi radar | presi | mancati | inventati | disegnati | presi / radar | inventati / disegnati | lunghezze |
|---|---|---|---|---|---|---|---|---|---|
| ECMWF del prodotto | 60 | 18 | 2 | 16 | 0 | 2 | 0.11 | 0.00 | +nan (0) |
| ECMWF della corsa | 60 | 18 | 0 | 18 | 0 | 0 | 0.00 | nan | +nan (0) |
| Kothon 333 m | 25 | 6 | 2 | 4 | 5 | 7 | 0.33 | 0.71 | +nan (0) |
| Phoenician 1 km | 60 | 18 | 6 | 12 | 4 | 10 | 0.33 | 0.40 | +nan (0) |

## Kothon contro il chilometro (sezione 4.3)

Coppie in cui differiscono più del rumore: 2; Kothon più vicino al radar: 1. **Esito: in mezzo (meno di 20 coppie contate: 2).**

## Per scena

- 2025-03-26 05:05 (fondo 5.2 m/s): Alicudi: radar 0.61, ECMWF 1.00, Phoenician 1km 0.94, ECMWF 1.00; Filicudi: radar 0.70, ECMWF 1.00, Phoenician 1km 0.87, Kothon 333m 0.89, ECMWF 1.00; Salina: radar 1.27, ECMWF 0.98, Phoenician 1km 0.81, Kothon 333m 0.83, ECMWF 1.00; Lipari-Vulcano: radar 1.02, ECMWF 1.10, Phoenician 1km 0.75, ECMWF 1.03; Panarea: radar 0.99, ECMWF 1.00, Phoenician 1km 0.99, ECMWF 1.00; Stromboli: radar 0.97, ECMWF 1.01, Phoenician 1km 0.88, ECMWF 1.00
- 2025-04-07 05:05 (fondo 6.6 m/s): Alicudi: radar 0.98, ECMWF 0.99, Phoenician 1km 0.94, ECMWF 1.00; Filicudi: radar 0.97, ECMWF 0.99, Phoenician 1km 0.91, Kothon 333m 0.90, ECMWF 0.99; Salina: radar 0.97, ECMWF 1.01, Phoenician 1km 0.91, Kothon 333m 0.97, ECMWF 1.06; Lipari-Vulcano: radar 0.89, ECMWF 0.71, Phoenician 1km 0.95, ECMWF 0.91; Panarea: radar 0.99, ECMWF 1.00, Phoenician 1km 0.92, Kothon 333m 0.91, ECMWF 1.01; Stromboli: radar 1.00, ECMWF 0.99, Phoenician 1km 0.99, Kothon 333m 0.99, ECMWF 1.01
- 2025-05-12 17:05 (fondo 4.0 m/s): Alicudi: radar 0.98, ECMWF 1.02, Phoenician 1km 0.97, ECMWF 1.01; Filicudi: ECMWF 1.00, Phoenician 1km 0.95, ECMWF 1.01; Salina: Phoenician 1km 0.90, Kothon 333m 0.97, ECMWF 1.03; Lipari-Vulcano: Phoenician 1km 0.93, ECMWF 1.00; Panarea: ; Stromboli: 
- 2025-08-04 17:05 (fondo 6.8 m/s): Alicudi: radar 1.02, ECMWF 1.01, Phoenician 1km 0.98, ECMWF 1.00; Filicudi: ECMWF 1.00, Phoenician 1km 0.95, ECMWF 1.00; Salina: Phoenician 1km 0.93, Kothon 333m 0.96, ECMWF 1.01; Lipari-Vulcano: Phoenician 1km 0.97, ECMWF 1.02; Panarea: ; Stromboli: 
- 2025-10-03 17:05 (fondo 6.4 m/s): Alicudi: radar 1.01, ECMWF 0.99, Phoenician 1km 0.99, ECMWF 1.00; Filicudi: ECMWF 1.00, Phoenician 1km 0.95, ECMWF 1.00; Salina: Phoenician 1km 0.90, Kothon 333m 1.02, ECMWF 0.99; Lipari-Vulcano: Phoenician 1km 0.94, ECMWF 1.03; Panarea: ; Stromboli: 
- 2025-11-21 05:05 (fondo 8.3 m/s): Alicudi: radar 0.97, ECMWF 1.02, Phoenician 1km 0.98, ECMWF 1.00; Filicudi: radar 1.06, ECMWF 1.01, Phoenician 1km 0.98, ECMWF 1.00; Salina: radar 0.91, ECMWF 1.03, Phoenician 1km 1.01, Kothon 333m 1.00, ECMWF 0.97; Lipari-Vulcano: radar 0.99, ECMWF 1.05, Phoenician 1km 0.92, ECMWF 0.88; Panarea: radar 0.92, ECMWF 1.00, Phoenician 1km 0.98, Kothon 333m 0.98, ECMWF 0.97; Stromboli: radar 0.99, ECMWF 0.93, Phoenician 1km 1.09, ECMWF 1.00
- 2025-12-20 17:03 (fondo 8.8 m/s): Alicudi: radar 1.03, ECMWF 1.00, Phoenician 1km 0.96, ECMWF 1.01; Filicudi: radar 0.93, ECMWF 1.00, Phoenician 1km 0.90, ECMWF 1.00; Salina: ECMWF 0.98, Phoenician 1km 0.79, ECMWF 1.00; Lipari-Vulcano: Phoenician 1km 0.79, ECMWF 0.93; Panarea: ; Stromboli: 
- 2026-01-20 16:56 (fondo 19.5 m/s): Alicudi: radar 0.92, ECMWF 1.02, Phoenician 1km 1.01, ECMWF 1.01; Filicudi: radar 0.87, ECMWF 1.00, Phoenician 1km 0.98, ECMWF 1.00; Salina: radar 0.98, ECMWF 0.99, Phoenician 1km 0.99, ECMWF 1.00; Lipari-Vulcano: radar 0.98, ECMWF 1.04, Phoenician 1km 1.00, ECMWF 1.03; Panarea: radar 0.95, ECMWF 1.00, Phoenician 1km 1.01, ECMWF 1.00; Stromboli: radar 0.93, ECMWF 1.00, Phoenician 1km 0.98, ECMWF 1.00
- 2026-02-19 05:03 (fondo 4.9 m/s): Alicudi: radar 0.88, ECMWF 1.02, Phoenician 1km 1.00, ECMWF 1.00; Filicudi: radar 0.90, ECMWF 0.99, Phoenician 1km 1.00, Kothon 333m 1.02, ECMWF 1.00; Salina: radar 0.82, ECMWF 1.01, Phoenician 1km 0.98, ECMWF 1.00; Lipari-Vulcano: radar 0.72, ECMWF 0.99, Phoenician 1km 0.90, ECMWF 1.03; Panarea: radar 1.00, ECMWF 1.00, Phoenician 1km 1.02, Kothon 333m 1.02, ECMWF 1.00; Stromboli: radar 0.84, ECMWF 1.00, Phoenician 1km 0.83, Kothon 333m 0.90, ECMWF 1.00
- 2026-02-24 17:05 (fondo 3.3 m/s): Alicudi: radar 0.96, ECMWF 1.01, Phoenician 1km 0.97, ECMWF 1.01; Filicudi: ECMWF 1.00, Phoenician 1km 0.93, ECMWF 1.02; Salina: Phoenician 1km 0.84, Kothon 333m 0.90, ECMWF 1.02; Lipari-Vulcano: Phoenician 1km 0.82, ECMWF 1.07; Panarea: ; Stromboli: 
- 2026-05-07 17:05 (fondo 5.8 m/s): Alicudi: radar 1.25, ECMWF 1.01, Phoenician 1km 1.21, ECMWF 1.01; Filicudi: radar 1.07, ECMWF 0.99, Phoenician 1km 1.13, Kothon 333m 1.14, ECMWF 1.00; Salina: ECMWF 0.99, Phoenician 1km 0.81, Kothon 333m 0.69, ECMWF 1.00; Lipari-Vulcano: Phoenician 1km 1.03, ECMWF 1.12; Panarea: ; Stromboli: 
- 2026-05-13 17:03 (fondo 10.8 m/s): Alicudi: radar 0.98, ECMWF 1.01, Phoenician 1km 1.00, Kothon 333m 1.00, ECMWF 1.00; Filicudi: ECMWF 1.00, Phoenician 1km 0.97, Kothon 333m 0.97, ECMWF 1.00; Salina: Phoenician 1km 1.01, Kothon 333m 1.06, ECMWF 1.01; Lipari-Vulcano: Phoenician 1km 0.90, ECMWF 1.03; Panarea: ; Stromboli: 
