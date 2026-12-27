#!/bin/bash
set -e
dst=${1:-repeat13}
mkdir "$dst"
cp study13*.py study13_run.sh study13_score.sh study10_build.sh study10_orb.cc study09.yaml study09_world.py study08_{world,live,vision}.py record_rgbd.py corridor.world study11_scene.py "$dst/"
mkdir -p "$dst/runs/study12"
cp runs/study12/probes.csv "$dst/runs/study12/"
for i in 0 1 2; do
 d=runs/study11/m$i
 mkdir -p "$dst/$d/map"
 cp "$d/atlas.osa" "$dst/$d/"
 cp "$d/map/trajectory.csv" "$dst/$d/map/"
done
cd "$dst"
bash study10_build.sh
bash study13_run.sh
bash study13_score.sh
