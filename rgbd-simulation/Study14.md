# Study14 视觉与轮式里程计一致性校正

在解压目录内使用终端。教学 PDF 的数字对应原始采集，重新仿真会出现波动。复算与重跑的区别如下。

## 用日志复算

    bash study14_score.sh

需要 /usr/bin/python3、NumPy、OpenCV 和 Matplotlib。程序从每次单帧 ORB 返回的位姿、轮式位移、RGB-D 重新计算五种估计及下一步指令，并与在线 output.json 核对。使用仿真真值打分，重建 CSV 与图。此操作不重跑 ORB 或仿真，不会改动原始采集。若其他机器的 OpenCV 或浮点实现不同，精确比对可能触发断言，请保留原始记录并检查数值差异。

## 从已保存地图重新启动全部实验

    bash study14_repeat.sh repeat14

使用尚不存在的目录。三个控制组依次执行，每组 6 个并发仿真使用 ROS 2 域 70 到 75。每个进程组执行三个不同初始位姿，单次任务独立启动 Gazebo，停车后每次重启 ORB 旧图定位。默认每个控制组约 18 次启动。最后调用评分脚本。地图和参考轨迹来自 Study11，本轮复用，未重新建图。每次运行需确保相应域空闲、图形显示可用、CPU 和内存足够。本机为 16 逻辑核、约 16 GB 内存。

依赖 ROS 2 Humble、Gazebo Classic、gazebo_ros、gazebo_plugins、cv_bridge、message_filters、SciPy、OpenCV、g++、Eigen、GLEW、Pangolin、兼容旧 atlas 的 ORB-SLAM3 和 ORBvoc.txt。默认安装目录 ~/ORB_SLAM3 与 ~/.local/slam-g0，见 study10_build.sh 和 study14_probe.py。未包含第三方库、系统环境或词典。重定位接口沿用 Study10 对 ORB 内部状态的访问，其他构建版本可能不兼容。

## 目录与指标

- runs/study11/m*/atlas.osa 与 map/trajectory.csv 为旧地图和校准输入。按时间、跟踪状态、视觉 X、Y、偏航、高度、轮式 X、Y、偏航排列。位置米、角度弧度。模型只读取状态和两列 X。
- runs/study14/worlds 下含 world、仿真真值、轮速日志、物体真值。input 下为逐点的 final.png、depth.npy、output.json。log 下为候选地图的 ORB 日志、结果 JSON、配置文件。无前缀为 fusion 组，其余以 raw_ 或 scale_ 开头。m 是地图，c 是环境布置，r 是起点，最后一位是停靠序号。
- frames.csv 为所有估计记录。ctrl 是实际控制方法，method 是在该帧上计算的估计。x、y、yaw 为真值，dx_mm 为有符号纵向偏差，pos_mm 为平面距离误差，deg 为绝对偏航误差，box_mm 为中间红箱中心平面误差。command 为下一段轮式行程，单位米。
- summary.csv 按控制组分别汇总前四个点。pos 和 box 为有输出样本的均值，p95 为位置误差第 95 百分位。pose_ok、joint、strict 是通过数量，缺失也计入分母。阈值见 PDF。stops.csv 的 stop_mm 只衡量末点 X 与 6.50 米的绝对差。joint_stop 还要求末点的位姿和物体通过。
- paired.csv 中五种方法列为融合控制组内同一路线四点的平均定位误差，后缀 stop 的列为三组各自实测停车误差。tests.csv 记录双侧符号检验，差值为参考减测试，正数表示改善。三张共用旧图会引入相关，未做多重检验校正。统计仅作探索。
- stress.csv 是缩放轮式平面位移的离线重算。prior 只缩放旧轨迹 X，revisit 只缩放重访轮式平面位移，both 同时缩放。under50 只看小车平面误差。没有重跑驱动或修改物理轮胎参数。
- 附带 PDF 生成器需要 ReportLab、Pillow、DroidSansFallbackFull 和 DejaVu。重建前请创建 ../output/pdf。报告中的文字针对实测数据，不能将其直接套用于新实验。

## 研究限制

控制器预先知道地图编号，不做陌生场景拒识。红箱识别假定三个箱子都被检出且目标横向顺序居中。没有实现任意目标 ID 跟踪。首访和重访处于同一条直线通道，目标停车只调纵向距离。模型在旧图外部调整位姿，不重写 atlas。三组运行顺序为融合、原始、比例，比例控制组在查看融合组的五方法结果后增补。

## 补充校准检查

transfer.csv 用相同融合组前四站记录检查比例系数是否可以跨图共用。identity 不调整，own 用本图全轨迹，other_two 用另两图系数均值，binned 在每 0.25 米轮式里程区间只取第一条，first4 仅用首访前 4 米内的样本。探测仍加载正确旧图。脚本使用保存的原始视觉输出离线重算。比例系数的求解不使用真值。
