#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
pids=()
for i in 0 1 2;do /usr/bin/python3 study17_ref.py "$i" & pids+=($!);done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
