#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source env.sh
mkdir -p refs
pids=()
for j in 0 1 2 3 4 5;do
  (
  export ROS_DOMAIN_ID=$((61+j))
  for i in "$j" "$((j+6))";do
    test -f "refs/$i/reference.json" || /usr/bin/python3 survey.py "$i" refs >"refs/$i.log" 2>&1
  done
  ) & pids+=($!)
done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
