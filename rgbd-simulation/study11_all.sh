#!/bin/bash
set -e
ulimit -c 0
R=${1:-runs/study11_repeat}
D=${2:-75}
if [[ "$R" == /* || -e "$R" ]]; then echo "Use a fresh relative path";exit 2;fi
unset S11_ALIGN
bash study09_build.sh
bash study10_build.sh
for i in 0 1 2; do
  bash study11_map.sh "$R" "$D" "$i"
  for c in 0 1; do bash study11_run.sh "$R" "$D" "$i" "$c";done
done
/usr/bin/python3 study11_copy.py "$R"
for i in 0 1 2; do
  for c in 0 1; do S11_ALIGN=1 bash study11_run.sh "$R/aligned" "$D" "$i" "$c";done
done
for obs in map v1_0; do /usr/bin/python3 study11_cross.py "$R" "$obs";done
bash study11_score.sh "$R"
