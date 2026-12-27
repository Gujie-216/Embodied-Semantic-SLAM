#!/bin/bash
set -e
ulimit -c 0
source /opt/ros/humble/setup.bash
for k in 0 1 2 3 4 5 6; do
  /usr/bin/python3 -u study10_chain.py "$1" "$2" "$3" "$k"
done
