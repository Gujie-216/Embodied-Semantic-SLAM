set -e
export OPENBLAS_NUM_THREADS=1
for m in evaluate long stats book;do /usr/bin/python3 "$m.py";done
