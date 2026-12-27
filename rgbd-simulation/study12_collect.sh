#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
for i in 0 1 2 3 4 5; do
  for c in 0 1; do /usr/bin/python3 study12_capture.py "$i" "$c"; done
done
