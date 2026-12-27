#!/bin/bash
set -eu
base=$(realpath "$1")
yaml=$(realpath output/study02-orbslam3/ORB-SLAM3.yaml)
export LD_LIBRARY_PATH="$HOME/.local/slam-g0/lib:${LD_LIBRARY_PATH:-}"
for side in ${2:-left right}; do
  data="$base/$side"
  for i in {1..120}; do test -s "$data/event.json" && break; sleep 1; done
  test -s "$data/event.json"
  mkdir "$data/orb"
  (cd "$data/orb"
   "$HOME/ORB_SLAM3/Examples/RGB-D/rgbd_tum" "$HOME/ORB_SLAM3/Vocabulary/ORBvoc.txt" "$yaml" "$data" "$data/associations.txt" > replay.log 2>&1
   wc -l CameraTrajectory.txt)
done
