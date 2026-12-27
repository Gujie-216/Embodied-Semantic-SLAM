#!/bin/bash
set -e
base="$HOME/ORB_SLAM3"
prefix="$HOME/.local/slam-g0"
g++ -fno-access-control -std=gnu++14 -O1 -DNDEBUG -DHAVE_GLEW -DHAVE_EIGEN -DCOMPILEDWITHC11 -w -I"$base" -I"$base/include" \
 -I"$base/include/CameraModels" -I"$base/Thirdparty/Sophus" -I/usr/include/eigen3 \
 -I/usr/include/opencv4 -I"$prefix/include" -I/opt/ros/humble/include study10_orb.cc \
 -L"$base/lib" -Wl,-rpath,"$base/lib:$prefix/lib" -lORB_SLAM3 -lopencv_core "$prefix"/lib/libpango_*.so -lGLEW -lGL -o study10_orb
