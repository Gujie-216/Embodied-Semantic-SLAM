#!/usr/bin/env bash
set -euo pipefail
orb_dir="${ORB_DIR:-$HOME/ORB_SLAM3}"
export LD_LIBRARY_PATH="$HOME/.local/slam-g0/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
sequence="${TUM_SEQUENCE:-$HOME/slam-data/rgbd_dataset_freiburg1_xyz}"
evo_ape="${EVO_APE:-$HOME/.local/slam-g0-evo/bin/evo_ape}"
run_root=$(cd "$(dirname "$0")" && pwd)
run_dir="$run_root/${1:?Usage: bash run.sh run01}"
mkdir -- "$run_dir"
cd "$run_dir"
settings="$orb_dir/Examples/RGB-D/TUM1.yaml"
pairs="$orb_dir/Examples/RGB-D/associations/fr1_xyz.txt"
git -C "$orb_dir" rev-parse HEAD > orb_commit.txt
sha256sum "$settings" "$pairs" "$orb_dir/Vocabulary/ORBvoc.txt" > input_hashes.txt
cp "$settings" "$pairs" .
"$orb_dir/Examples/RGB-D/rgbd_tum" "$orb_dir/Vocabulary/ORBvoc.txt" "$settings" "$sequence" "$pairs" > run.log 2>&1
test -s CameraTrajectory.txt
"$evo_ape" tum "$sequence/groundtruth.txt" CameraTrajectory.txt --align --t_max_diff 0.02 --save_results ape.zip --save_plot trajectory.png > evaluation.log 2>&1
