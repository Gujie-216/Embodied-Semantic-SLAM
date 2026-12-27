# Study30
在解压目录执行 bash replay.sh。从保存的事件、激光点云和真值复算任务指标、视场压力测试、配对统计和中文教材。Ubuntu 22.04、Python 3.10、NumPy、SciPy、ReportLab、Pillow 和系统字体 DroidSansFallbackFull、DejaVu。教材文字和图片为原始运行的解读。复算不启动 Gazebo，不包含逐帧原始深度。

在线复现需要 ROS 2 Humble、Gazebo Classic 11、gazebo_ros_pkgs、cv_bridge、message_filters、OpenCV、可用 X 显示、空闲 ROS 域 71–76 与 81–86。建议新目录重跑，脚本会跳过已有 run.json 的任务。
```bash
mkdir rerun
cp -r *.py *.sh maps corridor.world rerun/
cd rerun
bash run.sh
bash moving.sh
bash replay.sh
```
单轮可以 source env.sh 后执行 ROS_DOMAIN_ID=79 /usr/bin/python3 navigate.py 0 fusion demo 。每个任务独立启动 gzserver，物理调度、传感器噪声与耗时有波动。若模型查询中断，保留对应目录和日志移到别处再重试。debug 记录最初移动障碍测试的六次脚本中断，修正环境变量传递后按原种子重跑，不计入正式结果。

maps 来自 Study28 正面采图后的联合优化地图。Study29 提供车体、检测器、场景和基础绕行实现。raw/编号/组名 下 start.npy、retry.npy、waypoint.npy、second.npy 是各次实际采集的二维雷达点坐标，只有触发对应步骤时才保存。run.json 含原始相机检测、估计值和评分索引。idx 为最近一次收到的真值行号，truth.csv 列为仿真秒、x、y、偏航弧度。change.json 是测试脚本移动障碍后的中心，仅供核对。测试脚本通过模拟真值布设障碍，未向导航函数返回位置。未部署实际碰撞传感器，不得将到达率作为无碰撞率。

trials.csv 逐轮记录，summary.csv 按组汇总，paired.csv 为同种子的双侧精确检验，fov.csv 为裁剪视场的离线实验。err 是发车阶段位置误差（米），angle 是航向误差（度），obs_error 是起始障碍估计映射到世界系后的中心误差（米），不是局部测距误差。seconds 包括场景改变的等待时间，path 以米计算。via、replan、changed、blocked、detour 依次表示创建初始绕行点、航点处重新计算目标向量、移动障碍、判定受阻、生成二次绕行点。direct 指微调前，final 指微调并确认后。视觉组只用视觉定位，仍用雷达探障。激光组只用激光定位，仍用相机确认目标。
