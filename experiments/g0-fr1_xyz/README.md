# G0 基线实验，TUM RGB-D fr1/xyz

2026 年 11 月 19 日在本机完成首跑和独立进程复跑。使用 ORB-SLAM3 的 RGB-D 示例，分别保存相机轨迹、关键帧轨迹、运行日志、evo 评估和真值对齐图。

| 运行 | 输入配对帧 | 导出相机位姿 | 真值关联 | 平移 ATE RMSE | 跟踪调用耗时中位数 |
| --- | ---: | ---: | ---: | ---: | ---: |
| [run01](run01/) | 792 | 792（100%） | 790 | 10.685 mm | 12.91 ms |
| [run02](run02/) | 792 | 792（100%） | 790 | 10.516 mm | 12.55 ms |

两次 RMSE 相差约 0.169 mm，轨迹覆盖率均为 100%。evo 使用 SE(3) 对齐，时间关联容差为 20 ms。每次都有两帧未进入 ATE 计算，分别位于序列起点后约 6.701 秒和 6.736 秒，与最近真值的时间差分别约 40.8 ms 和 34.4 ms。耗时来自示例程序对 TrackRGBD 的计时。

## 版本与配置

- Ubuntu 22.04.5、Intel Core i7-13620H、GCC 11.4.0、CMake 3.22.1、OpenCV 4.5.4、Eigen 3.4.0。
- ORB-SLAM3 提交 `4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4`，Pangolin v0.8（`aff6883c83f3fd7e8268a9715e84266c42e2efe3`），evo v1.38.0。
- Release 构建对 ORB-SLAM3、DBoW2 和 g2o 使用 C++14，并通过 [构建补丁](build-flags.patch) 移除 `-march=native`。通过 [入口补丁](disable-viewer.patch) 关闭 Pangolin Viewer。运行使用原版 RGB-D 跟踪、建图和回环算法。
- 官方 fr1/xyz 压缩包 SHA-256 为 `a0236d97b8c30cd93b653656d2b6c293ff7c982a4130ef2a1a8beecdb124ef98`。每次运行目录保留 `TUM1.yaml`、`fr1_xyz.txt` 和输入文件校验值。

## 本机复跑

在本目录运行 `bash run.sh run03`。脚本默认使用 `~/ORB_SLAM3`、`~/slam-data/rgbd_dataset_freiburg1_xyz` 和 `~/.local/slam-g0-evo/bin/evo_ape`，可通过 `ORB_DIR`、`TUM_SEQUENCE` 和 `EVO_APE` 指定其他位置。

失败记录见 [动态库查找](startup-missing-library/run.log)、[地图初始化后内存错误](startup-native-build/run.log) 和 [Viewer 退出异常](shutdown-viewer/run.log)。两次表内运行均在关闭 Viewer 后正常退出。
