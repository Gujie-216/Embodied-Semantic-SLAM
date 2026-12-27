#!/bin/bash
set -e
# Run from a newly extracted copy. Do not overwrite the archived logs.
dest="${1:-repeat12}"
if [[ -e "$dest" ]]; then echo "Choose a new directory"; exit 2; fi
mkdir -p "$dest/runs/study12/input"
cp study12*.py study12_collect.sh study12_live.sh study10_build.sh study10_orb.cc study09.yaml study09_{world,detect}.py study08_{world,live,vision}.py record_rgbd.py corridor.world study11_scene.py "$dest/"
for i in 0 1 2; do mkdir -p "$dest/runs/study11/m$i"; cp "runs/study11/m$i/atlas.osa" "$dest/runs/study11/m$i/"; done
cp -r runs/study12/ref "$dest/runs/study12/"
cp -r runs/study12/input/m?_v* "$dest/runs/study12/input/"
cd "$dest"
bash study10_build.sh
bash study12_collect.sh
/usr/bin/python3 study12_probe.py
/usr/bin/python3 study12_score.py
/usr/bin/python3 study12_plot.py
bash study12_live.sh 0 1 2 3 4 5
/usr/bin/python3 study12_audit.py
