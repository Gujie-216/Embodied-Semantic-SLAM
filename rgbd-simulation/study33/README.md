# Study 33 · 闭环重定位验证

[实验协议](protocol.txt)定义了故障场景、判定阈值和配对统计方法。地图参数在 maps 中。主实验与压力测试合计 372 个任务，该数字表示计划数量。

在本目录中用 Python 3 查看任务清单，无需 ROS。

~~~bash
python3 design.py 0 1 | wc -l
~~~

完成上级目录的 ROS 2 和 Gazebo 环境配置后，在空闲的仿真环境中运行以下命令。第一步并行采集 12 张地图的参考观测，第二步用一个工作进程执行批次。

~~~bash
bash survey.sh
WORKERS=1 bash run.sh
~~~

参考观测保存在 refs，逐轮输出在 raw，进程日志在 logs。脚本跳过已存在的参考文件和 run.json。独立复跑请使用新的工作副本。原始运行数据未包含在仓库中。
