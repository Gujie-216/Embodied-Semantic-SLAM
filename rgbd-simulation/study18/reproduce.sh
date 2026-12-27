set -e
export OPENBLAS_NUM_THREADS=1
mkdir -p results
for name in extract score audit long live_score book; do
  /usr/bin/python3 "$name.py"
done
