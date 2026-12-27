# Study12 多地图竞争、置信度与拒识

在解压根目录中运行。附带的 PDF 对应本次数据，重新采集请以新输出为准。

## 复算统计与图表

使用带 OpenCV、NumPy、Matplotlib 的系统 Python 3。以下命令保留全部观测与 ORB 日志，覆盖派生统计和图。

    /usr/bin/python3 study12_score.py
    /usr/bin/python3 study12_plot.py

## 重做采集及匹配

    bash study12_repeat.sh repeat12

脚本需新目录。复用三张旧 atlas、首访参考图及 Study11 的 24 个重访末帧，重新生成 12 个三视角 Gazebo 序列，运行 180 次独立的 ORB-SLAM3 单帧探测并评分。Study12 不重新建旧图。要只重做视觉匹配，可解压到另一新目录，把 runs/study12/log 改名备份，执行 bash study10_build.sh 和 /usr/bin/python3 study12_probe.py 后复算。探测脚本会跳过已有 result.json，换输入后不可沿用旧日志。

仿真使用 ROS 2 Humble、Gazebo Classic、gazebo_ros、gazebo_plugins、cv_bridge、message_filters、SciPy 和可用显示，ROS 域 80 至 85。编译依赖 g++、Eigen、OpenCV、GLEW、Pangolin、与旧地图兼容的 ORB-SLAM3 和词典。路径见 study10_build.sh 及 study12_probe.py，默认使用 ~/ORB_SLAM3 和 ~/.local/slam-g0。第三方库与词典未打包。并发启动五个匹配进程，需要足够内存。仿真时序和 ORB 线程可能产生差异。study12_prepare.py 仅供原仓库从 Study11 完整日志重新整理输入，解压版已有对应数据，无需执行。

## 记录

runs/study12/input 中 m0 到 m2 对应在库环境，m3 到 m5 是未入库的相似场景。v0 校准，v1 配对压力测试，g 为本轮采集。g 后数字为布置，末位为视角顺序。worlds 下有仿真世界和轨迹。ref 为三张旧图的建图末帧，log 下按观测和候选编号存放匹配日志。probes.csv 是逐次探测，decisions.csv 含移除真图的反事实条件，空列表示候选被移除，0 表示无有效支持。预测 -1 表示拒绝，真值 -1 表示未知。episodes.csv 每行是一种策略对一段序列的回放，views 是所需视角数。summary.csv 每行分别统计已知与未知结果，sweep.csv 的 method 列为扫描门限。脚本评估的是地图身份，未评估位姿精度或导航安全。

## 在线补充

另有六个 on 开头的闭环任务。每次先拍图，再并行匹配三张旧图。通过即停，拒绝则最多转动两次。使用与离线相同的 188 门限。运行 /usr/bin/python3 study12_audit.py 可核对日志与控制选择，重建 online.csv。时间为图像仿真时间，朝向取最近的真值采样，仅用于审计。study12_repeat.sh 最后自动重跑这组实验。仿真操作需要空闲的 ROS 域和正常图形显示。
