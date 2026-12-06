# Phoenician

Un modello meteo occasionale per piccole aree di regata: WRF 4.8 con la fisica dell'HRRR, partito dall'ultima corsa ECMWF, calcolato sui runner di GitHub. Prima area: le Eolie della Round Aeolian Race.

In costruzione. Che cosa c'è adesso:

- `strumenti/ritaglio.py`: ritaglia campi GRIB2 su griglia regolare lat/lon.
- `strumenti/sonda_ecmwf.py` e il flusso "Sonda ECMWF": controllano che cosa offrono i dati aperti ECMWF (rapporti nel ramo `sonde`).
- `strumenti/archivio_ecmwf.py` e il flusso "Archivio ECMWF": ogni 6 ore archiviano le corse 00 e 12 di ECMWF a 0,1°, ritagliate sul Tirreno (35-45 N, 7-19,5 E), passi 0-84 h, nelle release `ecmwf-AAAA-MM`.

WRF e WPS sono di NCAR/UCAR, in pubblico dominio.

## Dati e licenze

Il deposito usa solo dati aperti, ognuno con la sua licenza.

- **ECMWF, dati aperti in tempo reale:** © ECMWF, licenza [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) e [condizioni d'uso ECMWF](https://apps.ecmwf.int/datasets/licences/general/). I file nelle release sono ritagli dei dati originali.
- `contenitore/` e il flusso "Contenitore WRF": compilano WRF 4.8.1 e WPS 4.7.0 una volta e salvano l'immagine `ghcr.io/giu-cloud/shift-wrf` nei Packages del deposito.
