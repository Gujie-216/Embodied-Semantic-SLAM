# Study28
在解压目录执行 bash replay.sh。需要 Python 3.10、NumPy、SciPy、Pillow、ReportLab 和系统字体 DroidSansFallbackFull、DejaVu。读取事件与仿真真值，对 24 组首次任务重算联合地图及模块消融，重算全部 72 条轨迹得分，覆盖 CSV 和 PDF。文字和例图针对本次数据。没有保存原始逐帧深度，检测验证需要重新开仿真。

在线运行需要 Ubuntu 22.04、ROS 2 Humble、Gazebo Classic 11、gazebo_ros_pkgs、cv_bridge、message_filters、OpenCV、可用 X 显示和空闲 ROS 域 96–107。请在新目录运行以下命令，脚本会跳过已有 events.json 的任务。
```bash
mkdir repeat
cp *.py *.sh corridor.world repeat/
cd repeat
unset ACTIVE
bash run.sh
bash active.sh
bash replay.sh
```
每轮 mission.py 单独启动 ROS 节点和 gzserver，退出后再运行下一轮。若外部 gz model 命令超时，移走对应不完整阶段目录后重跑。仿真调度可能改变数字。raw 为正面接近，active 为侧向观察。目录以种子编号命名。first 中 memory.json 保存新地图。single、mean、joint 各自读取一组目的坐标，全程不扫描，停车后只观察一次。初始位置和世界方向固定。移动由程序在首次记录后注入，第二轮场景直接重建目标新位置。控制使用编码器和相机。真值只用于布景核查及评分。

trials.csv 每行一次运行。gap 是车体到目标中心的距离，stop_error 是相对 1.10 米的绝对偏差，input_error 为出发目的坐标误差，path 为真值累计路程，seconds 为仿真秒，odo 和 corrected 是关键帧位置 RMSE。单位米。views 为对应首次任务内搬移后的目标观测数。summary.csv 按策略平均，成功与可见列为计数。paired.csv 为 a 减 b，按场景种子配对，未校正双侧符号检验。ablation.csv 为离线消融。图优化器来自 Study26，车体、消息与世界构造沿用 Study27。数值复算不含物理重跑。额外开发试跑不计入正式统计。
