# Study19 跨会话语义地图实验
解压后在本目录执行 bash replay.sh。Ubuntu 22.04 系统 Python 3.10，依赖 numpy scipy opencv-python Pillow reportlab 和 DroidSansFallbackFull、DejaVu 字体。复算不需要 ROS。evaluate 在临时目录从原始观测重建各版本，检查在线决策及保存的地图数组完全一致。复算需与采集时的库版本一致。PDF 正文是原始实验记录，重采以 results 为准。
重新采集请将 *.py、*.sh 和 corridor.world 复制到新目录。在 ROS 2 Humble、Gazebo Classic 11、gazebo_ros_pkgs、cv_bridge、message_filters 和图形显示可用时，先 bash run.sh，再 bash replay.sh。脚本跳过已有 online.json 的会话。中断时移走未完成的会话目录，并同时移走其下游会话后再重采。
data/mIrR/K 对应布局 I、条件 R、会话 K。0 至 4 子目录保存 RGB、深度、激光与时间戳。truth.json 含评分真值与实验注入量。online.json 为运行中记录，map.npz 含 cloud 和 obj。results 中 sessions 为每次启动，methods、summary 是第一次重访的配对分析，faults 为参考压力测试，repair 记录双向筛查，adaptive 使用激光实测和错误注入，drift 为共同漂移，long 为合成序列。不要把重复回放当成新的物理实验。
