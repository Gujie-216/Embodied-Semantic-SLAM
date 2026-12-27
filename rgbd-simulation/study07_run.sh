#!/bin/bash
set -eu
root=${1:-runs/study07}
for i in 1 2 3 4 5 6 7 8; do
  if ! test -s "$root/t$i/orb/CameraTrajectory.txt"; then
    bash study06_replay.sh "$root" "t$i"
  fi
done
/usr/bin/python3 study07_eval.py "$root"
