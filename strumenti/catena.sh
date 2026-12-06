#!/bin/bash
# Catena di Phoenician dentro il contenitore: geogrid, metgrid, real, wrf.
#   catena.sh AREA INIZIO FINE_BORDI ORE MAX_DOM
# La cartella di lavoro è /lavoro: ci devono essere geog/ (dati fissi), intermedi/ (file
# ECMWF:...) e /lavoro/repo (il deposito). Scrive i registri in /lavoro/registri.
set -uo pipefail
AREA=$1; T0=$2; T1=$3; ORE=$4; MAXDOM=$5
L=/lavoro; R=$L/repo; REG=$L/registri
mkdir -p $REG $L/wps $L/wrf
GEOG=$(dirname "$(find $L/geog -maxdepth 3 -type d -name topo_gmted2010_30s | head -1)")/
echo "dati fissi in $GEOG"
secondi() { date +%s; }

# --- WPS
cd $L/wps
python3 $R/strumenti/namelist.py wps $R/aree/$AREA $T0 $T1 $MAXDOM $GEOG > namelist.wps
cp namelist.wps $REG/
t=$(secondi)
geogrid.exe > $REG/geogrid.log 2>&1; echo "geogrid: codice $? in $(( $(secondi) - t )) s"; tail -2 $REG/geogrid.log
ls geo_em.d0*.nc || { echo "geogrid non ha prodotto file"; exit 1; }
ln -sf $L/intermedi/ECMWF:* .
t=$(secondi)
metgrid.exe > $REG/metgrid.log 2>&1; echo "metgrid: codice $? in $(( $(secondi) - t )) s"; tail -2 $REG/metgrid.log
ls met_em.d0*.nc || { echo "metgrid non ha prodotto file"; exit 1; }
LIV=$(ncdump -h $(ls met_em.d01.*.nc | head -1) | awk '/num_metgrid_levels =/{print $3; exit}')
echo "livelli di metgrid: $LIV"

# --- WRF
cd $L/wrf
ln -sf /opt/phoenician/wrf/run/* .
rm -f namelist.input
ln -sf $L/wps/met_em.d0*.nc .
python3 $R/strumenti/namelist.py input $R/aree/$AREA $T0 $T1 $ORE $MAXDOM $LIV > namelist.input || exit 1
cp namelist.input $REG/
t=$(secondi)
NP=$(nproc); echo "processori: $NP"
mpirun --allow-run-as-root --oversubscribe -np $NP ./real.exe > $REG/real.mpirun.txt 2>&1; echo "real: codice $? in $(( $(secondi) - t )) s"; head -20 $REG/real.mpirun.txt
cp rsl.error.0000 $REG/real.rsl.error.0000 2>/dev/null; tail -3 rsl.error.0000
grep -q "SUCCESS COMPLETE REAL_EM" rsl.error.0000 || { echo "real non è riuscito"; exit 1; }
mkdir -p $REG/real_rsl; mv rsl.* $REG/real_rsl/ 2>/dev/null
t=$(secondi)
mpirun --allow-run-as-root --oversubscribe -np $NP ./wrf.exe > $REG/wrf.mpirun.txt 2>&1; echo "wrf: codice $? in $(( $(secondi) - t )) s"; head -5 $REG/wrf.mpirun.txt
cp rsl.error.0000 $REG/wrf.rsl.error.0000 2>/dev/null; tail -5 rsl.error.0000
grep -q "SUCCESS COMPLETE WRF" rsl.error.0000 || { echo "wrf non è riuscito"; exit 1; }
ls -l wrfout_d0* | awk '{print $5, $9}'
