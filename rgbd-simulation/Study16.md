# Study16 三源定位故障辨识与主动恢复

解压后在包含本文件的目录执行。PDF 的数字对应本次归档数据。

## 重算

    bash study16_score.sh

需要 /usr/bin/python3、NumPy、SciPy、OpenCV 和 Matplotlib。程序重新积分 IMU，重建故障输入、估计、写入与消融，核对在线 JSON，重建 CSV 和图片。它只复用已返回的 ORB 单帧结果。精确核对若因平台差异触发，请对照保存的 JSON 检查浮点或检测差异。不要改动原始日志。

## 从 Study11 地图重新采集

    bash study16_repeat.sh repeat16

新目录必须不存在。依次编译定位程序、运行 36 次主动重试、18 次等待和 6 次真实视角变化实验，再评分。现场为节约时间，转向实验在另两个域并行执行，复跑脚本采用串行分组。需要可用图形显示、空闲 ROS 域 90 至 95、107、109。依赖 ROS 2 Humble、Gazebo Classic、gazebo_ros、gazebo_plugins（含 libgazebo_ros_imu_sensor.so）、cv_bridge、message_filters、SciPy、OpenCV、g++、Eigen、GLEW、Pangolin、兼容原 atlas 的 ORB-SLAM3 及 ORBvoc.txt。默认 ~/ORB_SLAM3 和 ~/.local/slam-g0，路径见 study10_build.sh 与 study16_probe.py。第三方库和词典未打包。仿真时序、主机负载和多线程跟踪可使结果波动。

## 记录、单位与真值

- runs/study11/m*/atlas.osa 及 map/trajectory.csv 是旧图和参考轨迹。沿用 Study15 的过原点平面相似变换。三源中的视觉分支在首访使用轮式参考校准，因此不假设各路误差独立。
- runs/study16/worlds 每个目录是一条主路线，wait_ 前缀为等待对照。m 是地图，f0、f1、f2 的地面摩擦分别为 0.85、0.06、0.20，s 是镜像方向，r 是启动轮次。turns 保存无故障注入的转向验证。input 的末尾编号表示时序，含 RGB-D 和在线输出。log 保存每次旧图定位日志及原始位姿。初始化不进入主成绩。
- 预跑中 IMU 消息头时间为零，正式 imu.csv 首列记录接收时最近的关节消息仿真秒数，接下去为加速度 XYZ、角速度 XYZ、四元数 XYZW。按 200 Hz 重建时间，sync_ms 为局部时间拟合残差的第 95 百分位，不是真实同步误差。转向实验按陀螺样本顺序积分。未额外加入真实硬件偏置噪声。encoder.csv 为秒、左右轮累计米数、轮式 X、Y、偏航；truth.csv 为秒、真值 X、Y、偏航。真值只用于离线评分。仿真 IMU 的横滚与俯仰参与重力方向补偿。
- online.csv 含每条主路线的 4 个动作。pos、mem_mm、wheel_mm、imu_mm 为毫米，deg、turn 为度。wv、ww、wi 为视觉、轮式、惯性权重。wheel_gap、imu_gap 为等效米。表中故障标签依赖真值评估，不能作为运行输入。state 是规则判定。stages.csv 的 paired_active 只取 r0，与 wait 的 18 条条件对应。recovery.csv 为逐条配对。turns.csv 为无注入实测。stages 的 dt 是两个观察时刻间的仿真秒，包含仿真继续运行的探测期间。
- valid 表示记忆误差不超过 100 毫米，pose_ok 表示位置不超过 150 毫米且偏航不超过 5 度。joint 要求二者成立，fresh 还要求本次写入。bad 是写入时目标超差。场景内箱子位置在每条路线中固定，冻结旧记录有利于该指标，不能推断动态目标下也能保持有效。目标为三个红箱中横向居中的候选。
- ablation.csv 中 step=0 合并四个动作。online 重放主路线注入，clean 不注入，loss1 至 loss3 从动作 1 起连续屏蔽对应次数。故障只作用于定位接口，保留 RGB-D 检测。vision 将动作 2 的视觉 Y 增大 0.35 米，imu 改变惯性横向增量，wheel 从动作 2 起改变轮式累计 Y。vi_same、vi_opposite 和 all_same 组合上述同号或反号偏移。各路原始坐标系不同，同号不保证在地图方向上完全一致。confusion.csv 只看高摩擦下的动作 2。by_surface 和 isolation 按摩擦、实际运动偏差分层，diagnosis 只看无注入的动作 1。paired.csv 为按路线汇总的双侧符号检验，正改善量表示完整组较好。相同地图内样本相关，未做多重校正。
- study16_book.py 是针对已归档数据的教学排版脚本，另需 ReportLab、Pillow、DejaVu 和 DroidSansFallbackFull。重建前创建 ../output/pdf。复跑请使用新的 CSV，避免把原始数据结论套到新数据。
