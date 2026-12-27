#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
STUDY09_V2=1 /usr/bin/python3 -u study11_map.py "$1/m$3" "$2" "$3"
