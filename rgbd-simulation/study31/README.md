# Study31
在解压目录执行 bash replay.sh，读取 132 轮正式记录，按保存的实际扫描及有效观测重算候选，重新运行 Study30 历史对照、消融及统计，生成 CSV 与教材。Python 3.10、NumPy、SciPy、Pillow、ReportLab，系统字体 DroidSansFallbackFull 与 DejaVu。教材文字与图片针对原始结果。不同数值库在候选并列时可能改变排序。保留原始副本。离线验证未重新执行图像检测或物理仿真。

在线运行使用 Ubuntu 22.04，ROS 2 Humble，Gazebo Classic 11，gazebo_ros_pkgs、cv_bridge、message_filters、OpenCV、可用 X 显示和空闲 ROS 域 70–75、80–85、91–96。每批启动六个模拟器，会跳过已有记录。在新目录执行：
```bash
mkdir repeat
cp -r *.py *.sh maps archive corridor.world repeat/
cd repeat
bash run.sh && bash screen.sh && bash mirror.sh
bash replay.sh
```
单轮可先 source env.sh 再 ROS_DOMAIN_ID=79 /usr/bin/python3 navigate.py 8 screen demo 。每次使用新目录。物理调度与雷达噪声会改变结果。构造场景、控制小车、处理 RGB-D 继承自 Study28–30。archive 来自 Study30 激光组；maps 来自 Study28 的联合优化输出。debug 下 12 次镜像开发运行未正确变换起点，已排除，修正后按相同种子重跑。verify.py 用实际真值检查每个镜像位姿。

raw/编号/模式 包含 SDF、事件、RGB 关键帧和点云。scan*.npy 保存完整局部点云，使用前裁剪，视场外数据不参与导航。run.json 中 obs 为原始检测，used 为移除目标和施加故障后的定位输入，C 为候选，idx 对应 truth.csv 行号。真值列为仿真秒、米、米、偏航弧度。拒绝表示停止前进，允许原地转动。trials.csv 逐轮，summary.csv 汇总，paired.csv 按种子配对，archive.csv 为旧扫描回放，risk.csv 为旧扫描的规则消融。err 单位米、angle 单位度，均只在接受位姿中计算；loc_time 是开始至末次定位 RGB 帧的仿真秒数，不是 CPU 时间。time 至末次任务图像，path 为真值轨迹平移长度。first_top 仅事后评估首选候选。直接到达与末次确认按真实中心距 0.8–1.3 米和可见高柱共同判定。地图、障碍参数与局限见 PDF。
