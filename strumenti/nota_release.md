Archivio di previsioni ECMWF IFS (dati aperti, 0,1°), ritagliate sul Tirreno, per le prove del modello Phoenician.

- **Un file per corsa:** `ecmwf_0p1_AAAAMMGG_HHz.grib2`, corse 00 e 12 UTC, con il suo riassunto `.json`.
- **Passi:** da 0 a 84 ore, ogni 3 ore (solo la corsa del 5/12 alle 12, la prima, va da 0 a 60).
- **Area:** 35-45 N, 7-19,5 E, allargata ai punti di griglia che la contengono.
- **Campi:**
  - livelli di pressione (14: 1000-10 hPa): gh, t, u, v, r, q;
  - tutti i campi di superficie dei dati aperti, compresi i 4 strati del suolo (sot, vsw);
  - z di superficie solo al passo 0.
- **Ritaglio:** i valori sono ricompressi con lo stesso tipo di compressione e lo stesso numero di bit, e differiscono dagli originali entro la precisione della compressione.

Fonte: © ECMWF, dati aperti in tempo reale, licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) e [condizioni d'uso ECMWF](https://apps.ecmwf.int/datasets/licences/general/). I file sono ritagli dei dati originali, modificati come descritto sopra.
