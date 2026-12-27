#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
worker(){
 for i in "$1" "$(($1+6))";do
  for side in -1 1;do
   for mode in active fixed; do
    /usr/bin/python3 study13_online.py "$i" "$side" "$((90+$1))" "$mode" || return 1
   done
  done
 done
}
pids=()
for j in 0 1 2;do worker "$j" & pids+=($!);done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
