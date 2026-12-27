# Study25 | 复杂运动下的闭环恢复

在解压目录执行 `bash replay.sh`。默认覆盖 results/ 和 Study25.pdf，修改实验前请备份。Ubuntu 22.04，Python 3.10，NumPy、SciPy、OpenCV、Pillow、ReportLab，系统字体 DroidSansFallbackFull、DejaVu。无需联网或 ROS。单序列用 `python3 experiment.py walking_halfsphere`。教程文字描述当前版本，修改参数后请据新 CSV 重写分析。
 
## 输入和来源

TUM RGB-D，Sturm 等，A Benchmark for the Evaluation of RGB-D SLAM Systems，IROS 2012。https://webshare.cvg.cit.tum.de/g/rgbd/dataset/ 。fr1 为 freiburg1_xyz，sitting 和 walking 对应 freiburg3 的 sitting_xyz、walking_xyz，其余为 freiburg3 同名序列。六条来自 Study24，walking_rpy 本次新采算。public 下 txt 为 ORB-SLAM3 输出，npz 的 poses 和 truth 依次为时间、三维坐标和 xyzw 四元数，loops 为 i,j、平移、旋转向量、内点数。npy 为闭环编号、源与目标三维匹配点、人像标记。前端新跑日志见 runs。真值只参与时间筛选和评价。

选做前端重跑可用 `bash new.sh walking_rpy ~/slam-data`。需解压后的 rgbd_dataset_freiburg3_walking_rpy、new.sh 指定的本地 ORB-SLAM3、词典、库和 ~/slam-data/models/pphumanseg_2023mar.onnx（OpenCV Zoo，见版本文件），这些不随包附带。多线程跟踪结果可能波动。new.sh 会更新缓存，如需重跑请另用副本。

public/box0 至 box2 由同项目 Study23 的 raw/m{布局}r{会话} 通过 multi.build 提取。含初始坐标 p、旋转 A、相邻和闭环边 E、红箱子局部观测 O、二维轨迹与箱子真值 T 和 B。若在原项目内重新提取可运行 extract_boxes.py。缺少独立 ORB 证据，故仅对照开关结构。

## 输出

results 下各序列 CSV 为逐次记录，*_edges.csv 为原始输入开关，dt 与 dr_deg 为两路估计的差（无支持记 -1），*_path.npz 保存原始输入的优化轨迹。summary.csv 以毫米和度汇总，sd 为样本标准差，limit 为迭代达上限的次数。paired.csv 为 proposed 减参照的配对均差及百分位区间。rejected、kept、both 分别为压低注入分量、保留另一分量、同时达成的数量，门限 0.5。boxes 和 box_summary 记录二维回放，calibration 为合成点云实验。原始输入无重复，不计算置信区间。
