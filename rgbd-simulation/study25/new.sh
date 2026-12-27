set -e
root=$PWD
n=$1
dir=$2/rgbd_dataset_freiburg3_$n
export LD_LIBRARY_PATH="$HOME/.local/slam-g0/lib:$LD_LIBRARY_PATH"
mkdir -p runs/$n
/usr/bin/python3 -c "from helpers import *;associate(Path('$dir'),Path('runs/$n'))"
cd runs/$n
"$HOME/slam-src/orbslam3-fr3/Examples/RGB-D/rgbd_tum" "$HOME/ORB_SLAM3/Vocabulary/ORBvoc.txt" "$root/TUM3.yaml" "$dir" "$PWD/associations.txt" >orb.log 2>&1
cp CameraTrajectory.txt "$root/public/$n.txt"
cd "$root"
/usr/bin/python3 -c "from front import *;build('$n',Path('$dir'))"
/usr/bin/python3 features.py "$n" "$dir"
