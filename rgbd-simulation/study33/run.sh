#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
source env.sh
n=${WORKERS:-8}
mkdir -p raw logs
pids=()
for ((j=0; j<n; j++)); do (
 export ROS_DOMAIN_ID=$((81+j))
 rc=0
 while read -r i c p;do
    d="raw/$i/$c/$p"
    if test -f "$d/run.json"; then continue; fi
    /usr/bin/python3 execute.py "$i" "$c" "$p" raw >"logs/$i-$c-$p.log" 2>&1 || rc=1
 done < <(/usr/bin/python3 design.py "$j" "$n")
 exit "$rc"
) & pids+=($!)
done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
