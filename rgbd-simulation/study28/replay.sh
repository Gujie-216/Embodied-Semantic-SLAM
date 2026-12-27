set -e
cd "$(dirname "$0")"
python3 score.py
python3 ablate.py
python3 book.py
