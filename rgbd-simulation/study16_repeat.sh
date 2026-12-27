#!/bin/bash
set -e
dst=${1:-repeat16}
mkdir "$dst"
cp study16_{imu,model,online,probe,turn,score,checks,replay,plot}.py study16_{run,wait,turn,score}.sh study15_model.py study10_build.sh study10_orb.cc study09.yaml study09_{world,detect}.py study08_{world,live,vision}.py record_rgbd.py corridor.world study11_scene.py "$dst/"
for i in 0 1 2;do
 d=runs/study11/m$i
 mkdir -p "$dst/$d/map"
 cp "$d/atlas.osa" "$dst/$d/"
 cp "$d/map/trajectory.csv" "$dst/$d/map/"
done
cd "$dst"
bash study10_build.sh
unset S16_PASSIVE
bash study16_run.sh
bash study16_wait.sh
bash study16_turn.sh
bash study16_score.sh
