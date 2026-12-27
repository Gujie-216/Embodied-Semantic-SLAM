set -e
cd "$(dirname "$0")"
source env.sh
root=$1;shift
mkdir -p "$root"
pids=()
for j in 0 1 2 3 4 5; do
 (
 export ROS_DOMAIN_ID=$(("${DOMAIN_BASE:-81}"+j))
 for i in "$((j+${OFFSET:-0}))" "$((j+6+${OFFSET:-0}))";do
 for mode in "$@";do
 test -f "$root/$i/$mode/run.json" || /usr/bin/python3 execute.py "$i" "$mode" "$root" >"$root/$i-$mode.log" 2>&1
 done;done
 ) & pids+=($!)
done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
