#!/bin/bash
set -e
ulimit -c 0
source /opt/ros/humble/setup.bash
for slot in 0 1 2 3; do
 /usr/bin/python3 -u study11_trial.py "$1" "$2" "$3" "$4" "$slot"
done
