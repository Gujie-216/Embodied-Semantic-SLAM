#!/usr/bin/env bash
set -euo pipefail
sequence="${1:?Usage: bash run.sh <sitting_xyz|walking_xyz> <g0|g1|g2> <run-id>}"
method="${2:?Specify g0, g1, or g2}"
run_id="${3:?Specify a new run ID}"
case "$sequence" in sitting_xyz|walking_xyz) ;; *) exit 2 ;; esac
case "$method" in g0|g1|g2) ;; *) exit 2 ;; esac
[[ "$run_id" =~ ^[A-Za-z0-9_-]+$ ]] || exit 2
root=$(cd "$(dirname "$0")" && pwd)
orb_dir="${FR3_ORB_DIR:-$HOME/slam-src/orbslam3-fr3}"
upstream_dir="${ORB_DIR:-$HOME/ORB_SLAM3}"
data_dir="${SLAM_DATA_DIR:-$HOME/slam-data}"
evo_dir="${EVO_DIR:-$HOME/.local/slam-g0-evo}"
export LD_LIBRARY_PATH="$HOME/.local/slam-g0/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
dataset="$data_dir/rgbd_dataset_freiburg3_$sequence"
prepared="$data_dir/fr3_xyz_prepared/$sequence"
out="$root/runs/$sequence/$method"
mkdir -p "$out"
mkdir "$out/$run_id"
cd "$out/$run_id"
ulimit -c 0

settings="$root/TUM3.yaml"
binary="$orb_dir/Examples/RGB-D/rgbd_tum"
vocab="$upstream_dir/Vocabulary/ORBvoc.txt"
pairs="$prepared/associations.txt"
git -C "$upstream_dir" rev-parse HEAD > upstream_commit.txt
sha256sum "$binary" "$settings" "$pairs" "$vocab" > input_hashes.txt
cp "$pairs" .
args=("$vocab" "$settings" "$dataset" "$pairs")
if [[ "$method" != g0 ]]; then
    args+=("$prepared/$method")
    cp "$prepared/${method}_masks.csv" mask_stats.csv
fi
"$binary" "${args[@]}" > run.log 2>&1
test -s CameraTrajectory.txt
"$evo_dir/bin/python" "$root/evaluate.py" . "$dataset/groundtruth.txt"
if [[ $(wc -l < tracked_trajectory.txt) -ge 3 ]]; then
    mkdir ape
    # Isolated settings keep plots usable without a graphical session.
    printf '{"plot_backend":"Agg","plot_split":false}\n' > ape/config.json
    "$evo_dir/bin/evo_ape" tum "$dataset/groundtruth.txt" tracked_trajectory.txt \
        --align --t_max_diff 0.02 -c ape/config.json --save_results ape/ape.zip \
        --save_plot ape/trajectory.pdf > ape/evaluation.log 2>&1
    "$evo_dir/bin/python" "$root/evaluate.py" . "$dataset/groundtruth.txt"
fi
