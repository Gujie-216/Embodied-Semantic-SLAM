set -e
source /opt/ros/humble/setup.bash
export OPENBLAS_NUM_THREADS=1
pids=()
folder=data; if [[ "$1" == split ]];then folder=extra;fi
for i in 0 1 2;do for j in 0 1;do
 (for r in "$j" "$((j+2))";do for k in 0 1 2;do
  test -f "$folder/m${i}r${r}/$k/online.json" || /usr/bin/python3 collect.py "$i" "$r" "$k" ${1:-} || exit 1
 done;done) & pids+=($!)
done;done
rc=0
for p in "${pids[@]}";do wait "$p" || rc=1;done
exit "$rc"
