set -e
bash batch.sh
/usr/bin/python3 report.py
OPENBLAS_NUM_THREADS=1 /usr/bin/python3 follow.py
/usr/bin/python3 book.py
