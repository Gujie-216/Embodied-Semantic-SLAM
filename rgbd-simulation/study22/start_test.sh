set -e
until [ "$(find raw -name odo.json|wc -l)" = 12 ];do sleep 2;done
export OPENBLAS_NUM_THREADS=1
/usr/bin/python3 experiment.py
