# 具身语义 SLAM 实验

本项目从 TUM RGB-D 数据集上的 ORB-SLAM3 轨迹评估出发，在 Gazebo 走廊场景中研究动态观测筛选、跨会话重定位和感知失效后的恢复。仿真指标不能直接代表实车性能。

## 实验导航

| 任务 | 入口 | 可查看的内容 |
| --- | --- | --- |
| 跑通定位基线 | [G0 · fr1/xyz](experiments/g0-fr1_xyz/) | 编译补丁、无界面回放、轨迹评估 |
| 比较动态观测筛选方法 | [G0–G2 · fr3](experiments/g0-g2-fr3_xyz/) | 原版跟踪、人体掩膜、几何筛选的[逐轮指标](experiments/g0-g2-fr3_xyz/metrics.csv) |
| 测量在线推理耗时 | [G3](experiments/g3-online-rgbd/) | C++ 回放程序、构建脚本与耗时统计 |
| 采集仿真数据 | [RGB-D 走廊](rgbd-simulation/) | Gazebo 场景、相机、深度和真值轨迹 |
| 研究重定位 | [跨会话记忆](rgbd-simulation/Study10.md) · [多源故障](rgbd-simulation/Study16.md) · [几何重定位](rgbd-simulation/study20/) | 观测一致性、拒识与主动恢复 |
| 检查长期失效和闭环恢复 | [Study 32](rgbd-simulation/study32/) · [Study 33](rgbd-simulation/study33/) | [阶段统计](rgbd-simulation/study32/summary.csv)、多源验证与实验设计 |

## 从哪里开始

只查看结果时，可直接打开表中的 CSV。复跑 TUM 基线时，请按相应实验目录的 README 准备 [ORB-SLAM3](https://github.com/UZ-SLAMLab/ORB_SLAM3) 和 TUM RGB-D 数据。不同实验的补丁和标定文件须与对应脚本配套使用。

仿真使用 Ubuntu 22.04、ROS 2 Humble 和 Gazebo Classic。安装依赖后，可在仓库根目录录制 20 帧，运行前确保输出目录尚不存在。

~~~bash
cd rgbd-simulation
source /opt/ros/humble/setup.bash
/usr/bin/python3 -B record_rgbd.py runs/quickstart --frames 20
~~~

仓库保留源码、实验协议、配置、地图参数和部分汇总表。原始传感器记录、模型权重、编译产物、PDF 教材和完整运行目录未随代码发布。各阶段说明中依赖 raw、runs、refs 或 output 的回放、绘图和校验步骤，需要先重新生成数据或使用原始实验包。

早期环境准备见[首周笔记](README-local-backup.md)和[实验记录](实验记录.md)。

