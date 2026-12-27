set -e
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
python3 score.py
python3 risk.py
python3 verify.py
python3 book.py
