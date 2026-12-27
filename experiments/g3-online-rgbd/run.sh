#!/usr/bin/env bash
set -euo pipefail
sequence="${1:?Usage: bash run.sh <walking_xyz|sitting_xyz> <run-id>}"
run_id="${2:?Use a new run ID}"
case "$sequence" in walking_xyz|sitting_xyz) ;; *) exit 2 ;; esac
[[ "$run_id" =~ ^[A-Za-z0-9_-]+$ ]] || exit 2
root=$(cd "$(dirname "$0")" && pwd)
baseline="$root/../g0-g2-fr3_xyz"
orb="${FR3_ORB_DIR:-$HOME/slam-src/orbslam3-fr3}"
pangolin="${PANGOLIN_PREFIX:-$HOME/.local/slam-g0}"
vocab="${ORB_DIR:-$HOME/ORB_SLAM3}/Vocabulary/ORBvoc.txt"
data="${SLAM_DATA_DIR:-$HOME/slam-data}"
evo="${EVO_DIR:-$HOME/.local/slam-g0-evo}/bin"
dataset="$data/rgbd_dataset_freiburg3_$sequence"
pairs="$data/fr3_xyz_prepared/$sequence/associations.txt"
model="$data/models/pphumanseg_2023mar.onnx"
settings="$baseline/TUM3.yaml"
out="$root/runs/$sequence/$run_id"

mkdir -p "$(dirname "$out")"
mkdir "$out"
export LD_LIBRARY_PATH="$pangolin/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
ulimit -c 0
bash "$root/build.sh" "$out/rgbd_online" > "$out/build.log" 2>&1
sha256sum "$out/rgbd_online" "$orb/lib/libORB_SLAM3.so" "$vocab" "$model" \
  "$settings" "$pairs" "$dataset/groundtruth.txt" "$root/rgbd_online.cc" > "$out/input_hashes.txt"

for mode in g0 sync; do
  echo "Running $sequence $mode"
  mkdir "$out/$mode"
  (
    cd "$out/$mode"
    cp "$pairs" associations.txt
    args=("$vocab" "$settings" "$dataset" associations.txt)
    if [[ "$mode" == sync ]]; then
      args+=("$model")
    fi
    "$out/rgbd_online" "${args[@]}" > run.log 2>&1
    test -s CameraTrajectory.txt
    "$evo/python" -B "$baseline/evaluate.py" . "$dataset/groundtruth.txt"
    if [[ $(wc -l < tracked_trajectory.txt) -ge 3 ]]; then
      mkdir ape
      "$evo/evo_ape" tum "$dataset/groundtruth.txt" tracked_trajectory.txt \
        -r trans_part --align --t_max_diff 0.02 -v --save_results ape/ape.zip \
        > ape/evaluation.log 2>&1
      "$evo/python" -B "$baseline/evaluate.py" . "$dataset/groundtruth.txt"
    fi
  )
done

"$evo/python" -B "$root/summarize.py" "$out"
