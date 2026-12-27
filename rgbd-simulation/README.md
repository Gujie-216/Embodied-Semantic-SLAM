# Gazebo RGB-D 走廊仿真

场景使用 Gazebo Classic 和 ROS 2 Humble。虚拟 RGB-D 相机以 0.35 m/s 前进，
同时以 0.035 rad/s 转向。相机发布 640×480 图像，目标频率为 10 Hz。
走廊内的箱子和柜子固定，适合先验证图像、深度和轨迹的导出流程。

## 运行

在本目录打开终端并运行。需要已安装 Gazebo Classic、ROS 2 Humble 的 Gazebo
插件、cv_bridge，以及 Python 的 OpenCV、NumPy 和 SciPy。Gazebo Classic
的相机渲染需要可用的 X11 显示，运行时只启动服务器。请为每次录制使用一个新的输出目录。

    source /opt/ros/humble/setup.bash
    /usr/bin/python3 -B record_rgbd.py runs/run04

如需缩短试跑，可传入 --frames 20。脚本默认在本机 ROS 域 73 内通信，
可用 --domain-id 指定空闲域。

## 输出

- rgb/ 和 depth/ 保存按仿真时间戳命名的 PNG，associations.txt 保存时间戳完全相同的 RGB-D 配对。
- groundtruth.txt 每行对应一对图像。姿态为相机光学坐标系（右、下、前）到 Gazebo 世界坐标系的变换。位移单位为米，四元数顺序为 qx qy qz qw。
- 深度是相机前向 Z 深度。PNG 用 uint16 保存，5000 表示 1 米，0 表示无有效深度。
- summary.json 记录相机内参、帧数、位移和深度有效比例。preview.png 左侧为 RGB，右侧为伪彩深度，颜色范围对应 0–8 米。
- gazebo.log 用于诊断启动和录制问题。

接入 ORB-SLAM3 时，使用 summary.json 中的相机内参、分辨率和深度比例建立对应的相机配置，并使用 associations.txt 回放。用 groundtruth.txt 评估估计轨迹。
