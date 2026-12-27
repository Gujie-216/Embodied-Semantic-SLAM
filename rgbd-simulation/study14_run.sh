#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
worker(){
 for r in 0 1 2;do
  /usr/bin/python3 study14_online.py "$1" "$2" "$r" || return 1
 done
}
pids=()
for i in 0 1 2;do for c in 0 1;do
 worker "$i" "$c" & pids+=($!)
done;done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
