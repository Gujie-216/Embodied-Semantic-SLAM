# Study22 复现实验
解压进入本目录，先复制保存原版 results，再执行 bash replay.sh。使用 Ubuntu 22.04 系统 Python 3.10、NumPy、SciPy、OpenCV、Pillow、ReportLab、DroidSansFallbackFull 和 DejaVu。无需 ROS 即可复算。耗时依机器负载变化，PDF 正文记录原始实验，重跑数据请读新 CSV。
要重新采集，把脚本、corridor.world 和 previous.csv 复制到空目录，执行 bash run.sh，再执行 bash replay.sh。需 ROS 2 Humble、Gazebo Classic 11、gazebo_ros_pkgs、cv_bridge、message_filters 和可用图形显示。最多六个并发仿真。若采集意外中断，移走未完成的子目录后再启动。
raw/mIrR 是布局 I 路线 R 的原始观测，0 到 16 保存 RGB、深度、扫描和时间。odo 是编码器，gt 仅供评价。previous.csv 是 Study21 的原有统计日志，未作为本次算法输入。results/measurements.csv 为 48 个真实仿真回访窗口。trials 为各随机种子的压力测试，events 仅保存种子 0 的检测过程，summary 为按种子平均，paired 按底层路线聚类。benchmark 比较固定故障区间下的局部与全量重算，v20、wrong、restored 对应第一条路线的快照。
位置、误差为米，角度为弧度，时间字段以 ms 为单位。dirty 为箱心投影误差超过 10 厘米的窗口比例，与 Study21 激光点污染率分母不同。无正例时召回率留空。未检测到时 delay 置为 -1，汇总延迟排除未检测序列。参考代码是独立短图按顺序复合的离线原型，不是在线全局图优化器。
追加实验 release.py 使用 23000 至 23029 的随机种子，在同一批底层路线重新抽取扰动，results/release.csv 中 reset=1 表示增加解除报警规则。它不改变主试验。评估计时请保留原始 benchmark.csv，机器负载会影响结果。
