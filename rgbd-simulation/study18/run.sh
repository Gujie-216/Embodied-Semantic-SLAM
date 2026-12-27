set -e
source /opt/ros/humble/setup.bash
export PYTHONPATH="$PWD:$PYTHONPATH" OPENBLAS_NUM_THREADS=1
pids=()
for i in 0 1 2;do for j in 0 1;do
 (for r in "$j" "$((j+2))"; do
  test -f raw/m${i}r${r}/events.json || /usr/bin/python3 collect.py "$i" "$r" || exit 1
 done) & pids+=($!)
done;done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
