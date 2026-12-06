#!/bin/bash
# Prova veloce del contenitore: versioni, librerie, programmi che partono.
set -u
P=/opt/phoenician
echo "== Versioni"
cat $P/VERSIONI.txt
echo
echo "== Librerie mancanti (deve essere vuoto)"
mancano=0
for f in $P/wrf/run/wrf.exe $P/wrf/run/real.exe $P/wps/geogrid.exe $P/wps/ungrib.exe $P/wps/metgrid.exe; do
  if ldd "$f" | grep -q "not found"; then
    echo "$f:"; ldd "$f" | grep "not found"; mancano=1
  fi
done
echo
echo "== I programmi partono (senza configurazione devono lamentarne la mancanza)"
cd "$(mktemp -d)"
for f in real.exe wrf.exe; do
  timeout 20 mpirun --allow-run-as-root --oversubscribe -np 1 $P/wrf/run/$f > out.txt 2>&1
  echo "$f: $(grep -m1 -iE 'namelist|error|abort' out.txt || head -n 1 out.txt)"
done
for f in geogrid.exe ungrib.exe metgrid.exe; do
  timeout 20 $P/wps/$f > out.txt 2>&1
  echo "$f: $(grep -m1 -iE 'namelist|error|abort|not found' out.txt || head -n 1 out.txt)"
done
echo
echo "== Tabelle della fisica (RRTMG, Thompson, RUC, MYNN)"
ls $P/wrf/run | grep -E "RRTMG_(LW|SW)_DATA$|qr_acr|freezeH2O|VEGPARM|SOILPARM|LANDUSE|GENPARM|MPTABLE" | tr '\n' ' '
echo
echo
echo "== Tabelle per ECMWF in WPS"
ls $P/wps/ungrib/Variable_Tables | grep -i ecmwf | tr '\n' ' '
echo
exit $mancano
