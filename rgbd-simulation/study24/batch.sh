set -e
export OPENBLAS_NUM_THREADS=1
tasks=()
for n in fr1 sitting walking sitting_static walking_static walking_halfsphere;do
 /usr/bin/python3 adaptive.py "$n" & tasks+=($!)
done
for t in "${tasks[@]}";do wait "$t";done
