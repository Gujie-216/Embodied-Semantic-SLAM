#!/usr/bin/env bash
set -euo pipefail
output="${1:?Usage: bash build.sh /path/to/rgbd_online}"
source_dir=$(cd "$(dirname "$0")" && pwd)
orb="${FR3_ORB_DIR:-$HOME/slam-src/orbslam3-fr3}"
pangolin="${PANGOLIN_PREFIX:-$HOME/.local/slam-g0}"
opencv_includes=$(pkg-config --cflags opencv4 eigen3)
read -r -a includes <<< "$opencv_includes"
"${CXX:-c++}" -std=c++14 -O3 -DNDEBUG -DHAVE_EIGEN -DHAVE_GLEW -pthread \
  -isystem "$orb" -isystem "$orb/include" -isystem "$orb/include/CameraModels" \
  -isystem "$orb/Thirdparty/Sophus" -isystem "$pangolin/include" "${includes[@]}" \
  "$source_dir/rgbd_online.cc" -o "$output" \
  -L"$orb/lib" -lORB_SLAM3 -lopencv_core -lopencv_imgproc -lopencv_imgcodecs -lopencv_dnn \
  -L"$pangolin/lib" -lpango_display -lpango_opengl -lpango_vars -lGLEW -lGL \
  -Wl,-rpath,"$orb/lib" -Wl,-rpath-link,"$pangolin/lib" \
  -Wl,-rpath-link,"$orb/Thirdparty/DBoW2/lib" -Wl,-rpath-link,"$orb/Thirdparty/g2o/lib"
