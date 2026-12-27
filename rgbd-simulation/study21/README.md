# Study21 复现
解压到空目录，进入解压根目录运行 bash replay.sh。使用 Ubuntu 22.04 系统 Python 3.10、NumPy、SciPy、OpenCV、Pillow、ReportLab、DroidSansFallbackFull、DejaVu。脚本不启动 ROS，将覆盖 results 内同名输出及手册。PDF 记录本次实验，重采成绩以新 CSV 为准。
若重新采集，请复制所有 py、sh、corridor.world、source20.csv 和 data 到新目录。ROS 2 Humble、Gazebo Classic 11、gazebo_ros_pkgs、cv_bridge、message_filters 和可用显示服务下先 bash run.sh 再 bash replay.sh。并发六个仿真进程。已保存 odo.json 的路线自动跳过，中断后先移走对应的未完成目录。
raw 是 12 条新轨迹，m 表示布局，r 表示起点及条件编号。0 到 8 为相机图像、深度米、激光米和时刻。gt.json 是评分真值，odo.json 为编码器读数。data 是 Study20 复现两条序列所需的最小输入，source20.csv 是旧日志。
results/cases.csv 复现 40 次访问，alerts.csv 为候选闭环检测，anomaly.csv 为单项传感器诊断，scores.csv 为逐路线指标，stats.csv 为均值及配对统计，trace.csv 为延迟检查前后轨迹误差，long.csv 为合成长期试验。长度单位米，角度弧度，dirty 是比例。versions 内每条路线保存六份图和投影快照，HEAD 指向当前文件名（不含扩展名）。原始约束由观测重算。仅离线回放后端，不含在线 ROS 图优化节点。
