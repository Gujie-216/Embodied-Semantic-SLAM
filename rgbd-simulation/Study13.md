# Study13 自适应置信度与多视角融合

解压后在包含本文件的目录中运行。PDF 中数字对应随包实测记录。

## 复算

    bash study13_score.sh

使用 /usr/bin/python3、NumPy、OpenCV、Matplotlib。程序从 216 个候选结果和 72 个图像记录复核动作与输出，再计算配对统计、偏差校正和敏感性分析。它会更新派生表和图，保留原始证据。Study12 仅复用 probes.csv 中 g 序列的分数，作为开发集回放。

## 重新运行仿真

    bash study13_repeat.sh repeat13

使用不存在的新目录。复用 Study11 三张 atlas 和首访轨迹，重新编译 ORB 探测器，在 ROS 域 90 至 92 启动三个独立工作进程，各自执行八次仿真。系统需要可用显示、ROS 2 Humble、gazebo_ros、gazebo_plugins、Gazebo Classic、cv_bridge、message_filters、SciPy、OpenCV、Eigen、GLEW、Pangolin 和与已保存 atlas 兼容的 ORB-SLAM3。第三方依赖与词典未打包。默认 ~/ORB_SLAM3 和 ~/.local/slam-g0，具体见 study10_build.sh 及 study13_probe.py。留足资源给三台仿真与最多九个匹配进程。仿真和多线程跟踪存在时序波动，复跑结果可能不同。不要把新旧日志混在一起。

## 证据路径与单位

runs/study13/worlds 保存每次 scene.world、server.log 和 truth.csv。input 保存每次彩色图、米制深度、choice.json。log 按视角和候选编号保存 ORB 日志及返回位姿。active_0_-1_2 表示主动模式、M0、负向起点、第三帧。choice.json 的 cmd 为下一步转角，单位弧度。frames.csv 的 yaw 和 cmd 已转为度，time 为仿真秒。M0 至 M2 列为每张地图的有效内点数。预测 -1 表示拒绝。不同地图的分数无法直接解释为概率。

trials.csv 每行是一条序列在一种决策规则下的结果。mm 和 deg 仅在在线已知环境选图正确时填写。summary.csv 的已知和未知分母各六，joint 要求正确地图、位置误差不超过 150 毫米、偏航误差不超过 5 度。paired.csv 比较 A 减 B 的二元指标，false_accept 上升代表变差。相同房间的观测相关，双侧精确 McNemar 结果仅供探索。archive 的 side 为原布置编号。offsets.csv、correction.csv 和 sweep.csv 均属事后诊断，不能替代在线成绩。

PDF 源码使用 ReportLab、Pillow、DejaVu 和 DroidSansFallbackFull。复现包顶层已有成品。如需在解压目录重建，先创建 ../output/pdf 再运行 /usr/bin/python3 study13_book.py。文字解释对应原始实验，勿直接套用到复跑结果。
