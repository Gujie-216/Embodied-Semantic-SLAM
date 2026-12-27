#!/bin/bash
set -e
dst=${1:-repeat17}
mkdir "$dst"
cp study17*.py study17_{ref,run,yaw,score}.sh study16_{imu,model}.py study15_model.py study10_build.sh study10_orb.cc study09.yaml study09_{world,detect}.py study08_{world,live,vision}.py record_rgbd.py corridor.world study11_scene.py "$dst/"
for i in 0 1 2;do
 d=runs/study11/m$i
 mkdir -p "$dst/$d/map"
 cp "$d/atlas.osa" "$dst/$d/"
 cp "$d/map/trajectory.csv" "$dst/$d/map/"
done
cd "$dst"
bash study10_build.sh
unset S17_REFINE
bash study17_ref.sh
bash study17_run.sh
bash study17_yaw.sh
bash study17_score.sh
