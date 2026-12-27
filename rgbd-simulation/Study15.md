# Study15 轮滑与复杂运动下的多源定位

在解压根目录打开终端。先复算，再决定是否重跑。PDF 对应原始记录，新的仿真会有时序差异。

## 复核随包数据

    bash study15_score.sh

依赖 /usr/bin/python3、NumPy、OpenCV 和 Matplotlib。脚本从每次 ORB 返回的位姿、轮式记录和 RGB-D 帧重建五种输出，核对在线 JSON，计算统计、故障注入与图表。不会启动 ROS 或改动原始图像。不同 OpenCV 或浮点实现可能触发精确核对断言，保留原始日志定位差异。原始数据由 48 次启动构成，每次 5 个观察点，首点初始化，随后 4 点用于主评价。

## 从 Study11 旧图重新采集

    bash study15_repeat.sh repeat15

使用不存在的目录。脚本复制旧 atlas 与轨迹，编译 C++ 探测器，依次运行三档主实验与 0.20 补充组，再复算。每批并发六个 Gazebo 实例，使用域 80 至 85。需要空闲域与图形显示。依赖 ROS 2 Humble、Gazebo Classic、gazebo_ros、gazebo_plugins、cv_bridge、message_filters、SciPy、OpenCV、g++、Eigen、GLEW、Pangolin、ORB-SLAM3 及 ORBvoc.txt。第三方环境与词典未打包。路径默认 ~/ORB_SLAM3 和 ~/.local/slam-g0，见 study10_build.sh 和 study15_probe.py。旧 atlas 和内部定位接口要求兼容构建。

## 记录说明

- runs/study11/m*/map/trajectory.csv 为首访数据。模型仅用正常跟踪帧的视觉及轮式平面位置拟合过原点的旋转与统一比例。三张地图分别拟合。旧图来自近直线轨迹，不支持任意空间变形。
- runs/study15/worlds 按 m地图_f摩擦_s方向_r轮次命名，含场景、真值、编码器和仿真日志。f0、f1、f2、f3 分别是 0.85、0.06、0.012、0.20。s 的正负表示首个转向的符号。r0、r1 为两次重启。input 末尾 0 至 4 是观察序号。log 的子目录编号是预先指定的旧图编号。每帧重新加载 ORB 旧图，未做自动选图。
- encoder.csv 是仿真秒、左右轮累计米数、轮式 X、Y、偏航。truth.csv 是仿真秒、真实 X、Y、偏航。原始角度为弧度。motion.csv 中带 deg 的角度为度。wheel_m 与 body_m 是相邻观察时刻的平面净位移长度，不是轨迹弧长。mismatch_m 是两个位移向量之差的模。以超过 0.15 米作为大偏差标签。residual 是视觉与轮式预测之间的混合残差，gain 是轮式权重。alarm 是残差超过 0.15 的离线诊断标志，不控制车辆。
- frames.csv 含初始化；summary.csv、routes.csv、tests.csv 排除初始化。pos、box 为有输出样本平面误差的毫米均值，p95 是位置误差第 95 百分位，yaw 为偏航绝对误差均值（度）。pose_ok 与 joint 是通过数。joint 要求小车 150 毫米内、偏航 5 度内、目标 100 毫米内。配对符号检验按启动汇总，pos 比较均值降低量，joint 比较每条路线通过点增加数。相同地图内数据相关，未校正多重比较。
- slip.csv 的 valid 为可评价告警数。thresholds.csv 仅改变检测阈值，真实标签固定。ablation.csv 中 step=0 表示合并四个动作，step=2、3、4 分别为单步统计。replay.csv 是回放明细。drop2、drop23 只屏蔽 ORB 位置接口，不删除 RGB-D 目标检测；shift2 在第二步给原始视觉 X 加 0.30 米，shift2_low 还把内点数改为 40。所有注入均为离线模拟。
- 这是已知地图内分段定位实验。动作按脚本发出，在线位姿用于红箱投影，未反馈调节轮速，未更新地图。低摩擦时转弯命令不代表实际完成转弯。箱子顺序固定且目标居中。复算结果不应外推为实车制动、安全控制或任意场景性能。

PDF 构建脚本另需 ReportLab、Pillow、DroidSansFallbackFull 与 DejaVu，输出在 ../output/pdf。重建时先创建此目录。文字针对原始记录。
