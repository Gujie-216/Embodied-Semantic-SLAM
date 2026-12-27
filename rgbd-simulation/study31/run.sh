set -e
cd "$(dirname "$0")"
source env.sh
root=${1:-raw}
mkdir -p "$root"
pids=()
for j in 0 1 2 3 4 5;do
 (
 export ROS_DOMAIN_ID=$((91+j))
 for i in "$j" "$((j+6))";do
 for phase in active passive fixed narrow corridor lost bias clean; do
 test -f "$root/$i/$phase/run.json" || /usr/bin/python3 navigate.py "$i" "$phase" "$root" >"$root/$i-$phase.log" 2>&1
 done
 done
 ) & pids+=($!)
done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
