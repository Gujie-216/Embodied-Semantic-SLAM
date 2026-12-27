set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
bash batch.sh fr1 sitting sitting_static walking walking_static walking_halfsphere walking_rpy
python3 boxes.py
python3 calibration.py
python3 report.py
python3 book.py
