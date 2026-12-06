# Confluence

Un modello meteo occasionale per piccole aree di regata: WRF 4.8 con la fisica dell'HRRR, partito dall'ultima corsa ECMWF, calcolato sui runner di GitHub. Prima area: le Eolie della Round Aeolian Race.

In costruzione. Che cosa c'è adesso:

- `strumenti/ritaglio.py`: ritaglia campi GRIB2 su griglia regolare lat/lon.
- `strumenti/sonda_ecmwf.py` e il flusso "Sonda ECMWF": controllano che cosa offrono i dati aperti ECMWF.

## Dati e licenze

Il deposito usa solo dati aperti, ognuno con la sua licenza.

- **ECMWF, dati aperti in tempo reale:** © ECMWF, licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) e [condizioni d'uso ECMWF](https://apps.ecmwf.int/datasets/licences/general/). I file nelle release sono ritagli dei dati originali.
