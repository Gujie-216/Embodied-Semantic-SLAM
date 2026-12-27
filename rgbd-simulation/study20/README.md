# Study20 无定位标柱的几何重定位与语义记忆
在解压根目录运行 bash replay.sh。使用 Ubuntu 22.04、系统 Python 3.10、NumPy、SciPy、OpenCV、Pillow、ReportLab、DroidSansFallbackFull、DejaVu。复算无需 ROS，evaluate.py 在临时目录从每次首图开始重新生成地图并核对保存的在线输出。数值断言依赖相同库版本。实验手册是本轮记录，重新采集请以新 CSV 为准。
新采集请将 *.py、*.sh 和 corridor.world 复制到空目录。在 ROS 2 Humble、Gazebo Classic 11、gazebo_ros_pkgs、cv_bridge、message_filters 及可用显示服务下，依次运行 bash run.sh、bash run.sh split 和 bash replay.sh。每批最多 6 个并发进程。若中断，将对应未完成的目录和下游会话移走后再运行。
data 是原始检测器，extra 是更换起点的深度分割验证。mIrR/K 表示布局、条件和会话。每个会话 0、1、2 目录为三个时刻。inputs.json 记录触发和编码器，map.npz 保存稀疏点云和对象，online.json 记录决定，truth.json 的 box 是正面中心，评分加 0.30 米转回箱体中心。所有长度单位为米，角度为弧度。
results/sessions.csv 中 pos 是三个时刻的平均平移误差，obj 是最终箱心误差，split_error 是旧日志的单会话重算。ablation.csv 只评价首帧。sectors.csv 的 selected 按最后一次配准的支持率统计。long.csv 中 ok 为候选达到容差，accept 为允许融合，bad 为错误放行。data 和 extra 的变化条件相同但起点不同，不能合并成单个独立随机样本集。
