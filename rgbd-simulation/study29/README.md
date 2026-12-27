# Study29
运行 bash replay.sh 从 96 轮保存记录复算 CSV 与教程，需 Python 3.10、NumPy、SciPy、ReportLab、Pillow、系统字体 DroidSansFallbackFull 与 DejaVu。文字和示例对应原始记录。识别器只保存关键帧和检测坐标，没有保存连续深度，前端重跑需要物理仿真。

在线复现环境为 Ubuntu 22.04、ROS 2 Humble、Gazebo Classic 11、gazebo_ros_pkgs、cv_bridge、message_filters、OpenCV、X 显示器，需空闲 ROS 域 65–70、72–77、110–115。可修改各脚本的域起点。避免跳过已有记录，在新目录运行。
```bash
mkdir repeat
cp -r *.py *.sh maps corridor.world repeat/
cd repeat
bash run.sh
bash extra.sh
bash boundary.sh
bash replay.sh
```
各批次并行启动六个 gzserver，受机器负载、时序和轮滑影响，重复值会有波动。单轮示例 source env.sh 后执行 ROS_DOMAIN_ID=80 /usr/bin/python3 navigate.py 0 consensus demo 。场景文件、地图和数字来自本项目，maps 是 Study28 的 raw/编号/first/memory.json，使用相同目标配置。车体、RGB-D 与控制依赖源自 Study28。基于三种固定物体的身份对应，不是无先验自然特征检测。障碍位置预先给定，未测在线障碍识别。

raw/编号/方案/run.json 含世界坐标目标、障碍、事件、局部坐标观测、故障注入值与仿真时间。truth.csv 的四列为秒、x、y、yaw。idx 是最近接收的真值行号。trials.csv 逐轮记录，err 单位米、angle 单位度、seconds 为仿真秒、path 为米。summary.csv 汇总计数与均值，injected 以视图计，rejected 只统计单帧超阈，via 是保存了中间航点的记录数。超时未保存航点，若有已接受的注入观测，从最后一组有效观测重算位姿。无解轮计为失败且不纳入位姿误差平均。paired.csv 为两个组在相同种子下的精确双侧配对二项检验，未做多重校正。
 
interrupted 保留最初两条运动超时中断，分别为 origin 0 和 unchecked 2。补充超时评分逻辑后原种子重跑并保留正式记录，后续运动超时一律计为失败。额外两组是观察初始结果后追加的边界测试。不要把回放复算等同于再运行物理引擎。
