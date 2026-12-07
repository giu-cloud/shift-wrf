#!/bin/bash
# Catena di Phoenician dentro il contenitore, a fasi:
#   catena.sh geogrid AREA INIZIO FINE_BORDI ORE MAX_DOM RISOLUZIONE
#   catena.sh metgrid AREA INIZIO FINE_BORDI ORE MAX_DOM RISOLUZIONE
#   catena.sh wrf     AREA INIZIO FINE_BORDI ORE MAX_DOM RISOLUZIONE
# Ottavo argomento facoltativo, TARDI = D:ORE: il dominio D parte ORE ore dopo (vedi namelist.py).
# Tra geogrid e metgrid, fuori dal contenitore, si può ritoccare il rilievo (inviluppo).
# La cartella di lavoro è /lavoro: geog/ (dati fissi), intermedi/ (ECMWF:...), repo/.
# Registri in /lavoro/registri; uscite di WRF in /lavoro/uscite con i nomi senza ":".
set -uo pipefail
FASE=$1; AREA=$2; T0=$3; T1=$4; ORE=$5; MAXDOM=$6; RIS=${7:-default}; TARDI=${8:-}
OPZ=(); [ -n "$TARDI" ] && OPZ=(--tardi "$TARDI")
L=/lavoro; R=$L/repo; REG=$L/registri
mkdir -p $REG $L/wps $L/wrf $L/uscite
secondi() { date +%s; }

case $FASE in
geogrid)
  GEOG=$(dirname "$(find $L/geog -maxdepth 3 -type d -name topo_gmted2010_30s | head -1)")/
  echo "dati fissi in $GEOG; risoluzione del rilievo dei domini fini: $RIS; partenza ritardata: ${TARDI:-nessuna}"
  cd $L/wps
  python3 $R/strumenti/namelist.py wps $R/aree/$AREA $T0 $T1 $MAXDOM $GEOG $RIS "${OPZ[@]}" > namelist.wps
  cp namelist.wps $REG/
  t=$(secondi)
  geogrid.exe > $REG/geogrid.log 2>&1; echo "geogrid: codice $? in $(( $(secondi) - t )) s"; tail -2 $REG/geogrid.log
  ls geo_em.d0*.nc || { echo "geogrid non ha prodotto file"; exit 1; }
  ;;
metgrid)
  cd $L/wps
  ln -sf $L/intermedi/ECMWF:* .
  t=$(secondi)
  metgrid.exe > $REG/metgrid.log 2>&1; echo "metgrid: codice $? in $(( $(secondi) - t )) s"; tail -2 $REG/metgrid.log
  ls met_em.d0*.nc || { echo "metgrid non ha prodotto file"; exit 1; }
  ;;
wrf)
  LIV=$(ncdump -h $(ls $L/wps/met_em.d01.*.nc | head -1) | awk '/num_metgrid_levels =/{print $3; exit}')
  echo "livelli di metgrid: $LIV"
  cd $L/wrf
  ln -sf /opt/phoenician/wrf/run/* .
  rm -f namelist.input
  ln -sf $L/wps/met_em.d0*.nc .
  python3 $R/strumenti/namelist.py input $R/aree/$AREA $T0 $T1 $ORE $MAXDOM $LIV "${OPZ[@]}" > namelist.input || exit 1
  # leva facoltativa: un gruppo &fdda in più (per esempio il nudging spettrale di B1), se il flusso lo ha scritto
  [ -f $L/fdda.nml ] && { cat $L/fdda.nml >> namelist.input; echo "namelist: aggiunto $L/fdda.nml"; }
  cp namelist.input $REG/
  NP=$(nproc); echo "processori: $NP"
  ulimit -s unlimited || echo "ulimit -s non cambiato"
  t=$(secondi)
  mpirun --allow-run-as-root --oversubscribe -np $NP ./real.exe > $REG/real.mpirun.txt 2>&1
  echo "real: codice $? in $(( $(secondi) - t )) s"
  cp rsl.error.0000 $REG/real.rsl.error.0000 2>/dev/null; tail -2 rsl.error.0000
  grep -q "SUCCESS COMPLETE REAL_EM" rsl.error.0000 || { echo "real non è riuscito"; head -20 $REG/real.mpirun.txt; exit 1; }
  rm -f rsl.*
  t=$(secondi)
  mpirun --allow-run-as-root --oversubscribe -np $NP ./wrf.exe > $REG/wrf.mpirun.txt 2>&1
  echo "wrf: codice $? in $(( $(secondi) - t )) s"
  cp rsl.error.0000 $REG/wrf.rsl.error.0000 2>/dev/null; tail -4 rsl.error.0000
  for f in wrfout_d0*; do [ -e "$f" ] && mv "$f" "$L/uscite/${f//:/_}"; done
  ls -l $L/uscite | awk 'NR>1{print $5, $9}'
  grep -q "SUCCESS COMPLETE WRF" rsl.error.0000 || { echo "wrf non è riuscito"; grep -iE "cfl|error|nan" rsl.error.0000 | head -10; exit 1; }
  ;;
*)
  echo "fase sconosciuta: $FASE"; exit 2 ;;
esac
