set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
pids=""
for n in "$@"; do
 python3 experiment.py "$n" &
 pids="$pids $!"
done
for p in $pids; do wait "$p"; done
