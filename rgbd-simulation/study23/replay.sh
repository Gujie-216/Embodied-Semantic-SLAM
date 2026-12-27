set -e
export OPENBLAS_NUM_THREADS=1
for m in multi extended tum sensitivity report verify book;do /usr/bin/python3 "$m.py";done
