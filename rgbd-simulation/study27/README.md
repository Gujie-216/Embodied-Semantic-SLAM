# Study27
在解压目录运行 bash replay.sh，依赖 Python 3.10、NumPy、SciPy、ReportLab、Pillow、系统字体 DroidSansFallbackFull 与 DejaVu。重新生成 trials.csv、summary.csv、paired.csv 和 Study27.pdf。评分读取真实运行记录，不启动 Gazebo。PDF 的文字与示例针对随包数据。

重新进行物理仿真请另建副本，使用 Ubuntu 22.04、Gazebo Classic 11、ROS 2 Humble、gazebo_ros_pkgs、cv_bridge、message_filters、OpenCV、可用的 X 显示器，空闲 ROS 域 81–93。当前目录 raw 与 blind 内有完整记录，脚本自动跳过已有 episode.json。可按下面命令在新目录测试。
```bash
mkdir rerun
cp *.py *.sh corridor.world rerun/
cd rerun
bash run.sh
bash blind.sh
python3 score.py
```
单次演示可运行 source env.sh 后执行 ROS_DOMAIN_ID=94 /usr/bin/python3 live.py 0 occupied demo 。输出目录必须全新。若 gz model 查询超时，保留失败目录并移到结果目录之外再重跑对应 seed。并发调度和 ROS 消息时序会导致路径、耗时与判定波动。aborted 保存本次运动开始前因位置查询超时的一次中断，不计入评分。
 
raw 是完整方法，blind 为移除身份筛选。episode.json 中 obs 为相机平面坐标，idx 关联 truth.csv 的零基行号，列为仿真秒、x、y、yaw。map.json 和 updated.json 为轮式里程计地图下的各色箱子中心。PNG 为在线相机关键帧。未保存逐帧深度，重算图像识别需要新仿真。路径按真值采样点逐段累加，时间按事件仿真时间戳，恢复时间包括从到达旧位置到最后复核的所有动作。stop 是在旧位置停止并检查身份的同轨迹前缀。盲选组在末次复核前首次看到任意完整色块时选择最近者。蓝绿红颜色各仅对应一个目标。仿真模型、车轮控制和摄像头环境配置沿用 Study23。
