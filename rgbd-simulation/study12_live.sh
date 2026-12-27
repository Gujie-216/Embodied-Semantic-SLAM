#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
for i in "$@"; do /usr/bin/python3 study12_online.py "$i" 1; done
