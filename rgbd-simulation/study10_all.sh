#!/bin/bash
set -e
ulimit -c 0
source /opt/ros/humble/setup.bash
R=${1:-runs/study10_repeat}
D=${2:-81}
if [[ "$R" == /* || -e "$R" ]]; then echo "Choose a fresh relative directory"; exit 2; fi
bash study09_build.sh
bash study10_build.sh
STUDY09_V2=1 /usr/bin/python3 study10_map.py "$R" "$D"
for c in 0 1 2 3 4 5; do bash study10_run.sh "$R" "$D" "$c"; done
/usr/bin/python3 study10_angles.py "$R" "$D" 0 15 45 90 180
for yaw in 90 180; do /usr/bin/python3 study10_search.py "$R" "$D" "$yaw"; done
/usr/bin/python3 study10_eval.py "$R"
/usr/bin/python3 study10_figures.py "$R"
/usr/bin/python3 study10_audit.py "$R"
