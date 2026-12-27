#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1
python3 verify.py
python3 score.py
python3 diagnostics.py
python3 drift.py
python3 figures.py
if [ -f frozen.sha256 ] && sha256sum --quiet -c frozen.sha256; then
    python3 book.py
else
    echo "New or changed data: keeping the reference text separate. See CSVs and figures."
fi
