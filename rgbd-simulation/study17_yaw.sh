#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
worker(){
 local i=$1 side=$2 domain=$3
 for r in 0 1;do
  for k in 3;do
    c=3
    [[ -f "runs/study17/trials/yaw_m${i}_c${c}_s${side}_r${r}/result.json" ]] && continue
    S17_REFINE=1 /usr/bin/python3 study17_online.py "$i" "$c" "$side" "$r" "$domain" || return 1
  done
 done
}
pids=()
for i in 0 1 2;do for s in -1 1;do
 worker "$i" "$s" "$((50+2*i+(s+1)/2))" & pids+=($!)
done;done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
