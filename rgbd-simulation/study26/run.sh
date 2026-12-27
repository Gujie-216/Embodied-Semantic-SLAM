set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
pids=""
for n in fr1 sitting sitting_static walking walking_static walking_halfsphere walking_rpy box0 box1 box2; do
 python3 study.py "$n" &
 pids="$pids $!"
done
for pid in $pids; do wait "$pid"; done
python3 verify.py
python3 report.py
python3 book.py
