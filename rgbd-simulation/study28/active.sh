set -e
cd "$(dirname "$0")"
source env.sh
root=${1:-active}
export ACTIVE=1
mkdir -p "$root"
pids=()
for j in 0 1 2 3 4 5;do
 (
 export ROS_DOMAIN_ID=$((102+j))
 for i in "$j" "$((j+6))";do
 for phase in first joint; do
 test -f "$root/$i/$phase/events.json" || /usr/bin/python3 mission.py "$i" "$phase" "$root" >"$root/$i-$phase.log" 2>&1
 done
 done
 ) & pids+=($!)
done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
