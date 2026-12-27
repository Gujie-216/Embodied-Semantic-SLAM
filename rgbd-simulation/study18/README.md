# Study18 复现实验
在解压目录运行 bash reproduce.sh。使用 Ubuntu 22.04、系统 Python 3.10、NumPy、SciPy、OpenCV、Pillow、ReportLab、DroidSansFallbackFull 和 DejaVu。生成 results/*.csv 和 Study18.pdf。复算读取保存的传感器与在线地图日志，不启动仿真。在线组从 history.jsonl 评分，不重新作控制决策。
重新采集请另建目录，把这里的 *.py、*.sh、corridor.world 和 runs 整个目录复制过去。ROS 2 Humble + Gazebo Classic 11、gazebo_ros_pkgs、cv_bridge、message_filters，需可用图形显示。先 bash run.sh，再 bash live.sh，最后 bash reproduce.sh。已完成的运行会跳过。若采集中断，移走相应未完成的子目录后再执行。仿真调度和噪声会变化。
raw 为12条采集，stay 和 reset 各3条在线运行。runs 下是 Study17 保存的三份地图输入。每个 k_watch 为激光触发检查，k_j 为评分帧。events.json 行依次为阶段、绿柱Y、黄柱Y、是否维持或启动复核、编码器航向、仿真时间、真值x/y/yaw。9代表移出实验区。原始深度单位为米。结果字段见 PDF，源码附录为 Study18 新增的采集、决策及统计脚本，继承依赖另随包提供。
