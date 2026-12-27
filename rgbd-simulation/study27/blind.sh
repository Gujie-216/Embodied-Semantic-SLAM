set -e
cd "$(dirname "$0")"
source env.sh
root=blind
export ANY_BOX=1
mkdir -p "$root"
pids=()
for j in 0 1 2 3 4 5; do
 (
 export ROS_DOMAIN_ID=$((88+j))
 for seed in "$j" "$((j+6))"; do
 for scene in moved occupied; do
 key=$(printf '%s_%02d' "$scene" "$seed")
 test -f "$root/$key/episode.json" || /usr/bin/python3 live.py "$seed" "$scene" "$root" >"$root/$key.log" 2>&1
 done
 done
 ) & pids+=($!)
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
exit "$rc"
