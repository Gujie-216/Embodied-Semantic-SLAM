set -e
export OPENBLAS_NUM_THREADS=1
for m in evaluate drift repair stress book;do /usr/bin/python3 "$m.py";done
