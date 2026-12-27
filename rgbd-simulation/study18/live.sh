set -e
source /opt/ros/humble/setup.bash
export PYTHONPATH="$PWD:$PYTHONPATH" OPENBLAS_NUM_THREADS=1
pids=()
for i in 0 1 2; do
 (for policy in stay reset;do
  test -f "$policy/m${i}r1/events.json" || /usr/bin/python3 collect.py "$i" 1 "$policy" || exit 1
 done) & pids+=($!)
done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
