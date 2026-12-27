set -e
export OPENBLAS_NUM_THREADS=1
for m in experiment analyse rollback release book;do /usr/bin/python3 "$m.py";done
