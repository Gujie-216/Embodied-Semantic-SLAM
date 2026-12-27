#!/bin/bash
set -e
source /opt/ros/humble/setup.bash
worker(){
 local i=$1 s=$2 domain=$3
 for r in 0;do
  for t in 0 1 2;do
   c=$(((t+i+r)%3))
   S16_PASSIVE=1 /usr/bin/python3 study16_online.py "$i" "$c" "$s" "$r" "$domain" || return 1
  done
 done
}
pids=()
for i in 0 1 2;do for s in -1 1;do
 worker "$i" "$s" "$((90+2*i+(s+1)/2))" & pids+=($!)
done;done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
