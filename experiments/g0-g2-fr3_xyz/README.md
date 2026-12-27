# TUM fr3 开发序列的 G0、G1、G2 对照

使用 TUM RGB-D 的 `fr3/sitting_xyz` 与 `fr3/walking_xyz`。深度与彩色图像按时间差从小到大进行一对一匹配，容差 20 ms。坐姿序列得到 1,219 对，行走序列得到 827 对。两条序列用于开发，冻结参数后的泛化评价另用留出的序列。

| 组别 | 方法 |
| --- | --- |
| G0 | ORB-SLAM3 RGB-D，记录逐帧跟踪状态。 |
| G1 | PP-HumanSeg 将每帧缩放到 192×192 进行分割，将人像掩膜还原到原图尺寸。 |
| G2 | 对前一帧角点做前后向 LK 跟踪，用前一帧深度和 PnP RANSAC 估计相机运动。重投影偏差超过 4 px 且三维残差超过 35 mm 的观测，在当前图像上屏蔽半径 12 px 的邻域。内点不足或空间分布不够时使用空掩膜。 |

各组都用上游 `TUM3.yaml` 和 1,000 个 ORB 特征的提取预算。G1、G2 在特征提取后按掩膜删除点及对应描述子。G2 的 PnP 只使用相邻两帧观测。两种掩膜均预先生成，生成耗时在 `mask_stats.csv` 中单独记录。逐帧日志的耗时覆盖 `TrackRGBD` 调用，端到端性能需要含在线掩膜计算的独立实验。

评估用跟踪状态为 OK 或 OK_KLT 的导出位姿。跟踪完整率以全部匹配输入帧为分母。ATE 使用 SE(3) 对齐和 20 ms 时间容差。RPE 在关联后的真值时间轴上为每个起点选取距 1 秒最近且偏差不超过 20 ms 的终点，分别统计平移与旋转 RMSE。失跟次数从获得首个有效位姿后开始记录。

## 2026 年 12 月 16 日实测

[阶段报告与学习指南 PDF](阶段报告与学习指南.pdf)

每种方法在每条序列上独立运行 5 次，共 30 次。表中误差取 5 次 RMSE 的中位数，括号内为最小值和最大值。

| 序列 | 组别 | ATE RMSE（mm） | 1 s 平移 RPE RMSE（mm） | 1 s 旋转 RPE RMSE（°） | 跟踪完整率最小值 |
| --- | --- | ---: | ---: | ---: | ---: |
| sitting_xyz | G0 | 9.27（8.88–9.55） | 11.58 | 0.494 | 100.00% |
| sitting_xyz | G1 | 12.76（12.59–13.45） | 15.08 | 0.519 | 100.00% |
| sitting_xyz | G2 | 9.23（9.09–9.26） | 11.73 | 0.488 | 100.00% |
| walking_xyz | G0 | 533.74（367.26–564.23） | 263.01 | 4.752 | 100.00% |
| walking_xyz | G1 | 16.04（14.71–17.02） | 20.84 | 0.616 | 100.00% |
| walking_xyz | G2 | 364.85（319.25–416.82） | 211.50 | 4.006 | 100.00% |

本次评估使用同一可执行文件。各序列内部使用同一份 RGB-D 配对表。G1 掩膜平均覆盖 sitting_xyz 的 18.93% 和 walking_xyz 的 15.39% 图像面积。G2 分别覆盖 0.03% 和 0.60%。当前几何筛选结果受局部屏蔽范围与 PnP 初值质量影响。

[逐次指标](metrics.csv) · [ATE 对照图](ate_comparison.png) · [轨迹与逐帧跟踪日志](runs/)

## 本机复跑

数据集放在 `~/slam-data/rgbd_dataset_freiburg3_sitting_xyz` 和 `~/slam-data/rgbd_dataset_freiburg3_walking_xyz`。

| 官方压缩包 | SHA-256 |
| --- | --- |
| sitting_xyz | `05c071672cda22a668860a935124737a4eb4fa772cbad372e73d5a99ce4be205` |
| walking_xyz | `1459e9488ac0e61a2ec80dfbc35cfb77942f6d8eabded1c8d26a70be650d0e1d` |

依赖沿用 [fr1 G0](../g0-fr1_xyz/README.md)。本实验的独立构建位于 `~/slam-src/orbslam3-fr3`，基于上游 `4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4`，依次使用 fr1 的构建选项和关闭 Viewer 补丁，以及本目录 [掩膜与日志补丁](orbslam3-rgbd-masks.patch)。

G1 权重默认读取 `~/slam-data/models/pphumanseg_2023mar.onnx`。使用 OpenCV Zoo 的 `human_segmentation_pphumanseg_2023mar.onnx`，提交 `48b10fa505aeb51fbd127fc60a5c660040e823b7`。权重 SHA-256 为 `552d8a984054e59b5d773d24b9b12022b22046ceb2bbc4c9aaeaceb36a9ddf24`。

```bash
sequence=walking_xyz
data="$HOME/slam-data/rgbd_dataset_freiburg3_$sequence"
prepared="$HOME/slam-data/fr3_xyz_prepared/$sequence"
python3 -B prepare.py "$data" "$prepared" associate
python3 -B prepare.py "$data" "$prepared" g1
python3 -B prepare.py "$data" "$prepared" g2
bash run.sh "$sequence" g0 manual01
bash run.sh "$sequence" g1 manual01
bash run.sh "$sequence" g2 manual01
"$HOME/.local/slam-g0-evo/bin/python" -B compare.py
```

[数据集来源](https://cvg.cit.tum.de/data/datasets/rgbd-dataset/download) · [PP-HumanSeg 模型与许可证](https://github.com/opencv/opencv_zoo/tree/48b10fa505aeb51fbd127fc60a5c660040e823b7/models/human_segmentation_pphumanseg)
