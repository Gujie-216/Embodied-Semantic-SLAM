# Study06 多视角语义记忆与位姿估计

在 rgbd-simulation 目录执行。当前结果位于 runs/study06/run1。已有数据可直接复算。

```bash
/usr/bin/python3 study06_eval.py runs/study06/run1
```

## 重新采集

单独终端加载 ROS 2 Humble 并运行 study03.py start。只启动一个专用仿真，箱子保持 A。另开终端执行下列命令，使用新目录避免覆盖。

```bash
source /opt/ros/humble/setup.bash
/usr/bin/python3 study06_collect.py runs/study06/run2
bash study06_replay.sh runs/study06/run2
/usr/bin/python3 study06_eval.py runs/study06/run2
```

回放需要本机 ORB_SLAM3 的无窗口 rgbd_tum、ORBvoc.txt、Pangolin 和 Study02 的相机配置。每侧单独初始化地图。对齐采用第一帧世界相机变换乘第一帧估计变换的逆，左乘后续估计位姿，不拟合整段轨迹。按微秒时间戳匹配，缺失位姿不插值。真值插值间隔上限 50 ms，和图像帧间隔分别记录。

## 读数据

- event.json 记录遮挡时的左右近物计数、决策帧和目标视角。小车由 Gazebo 位姿反馈控制，首帧红箱记忆在遮挡期间冻结。复核方向来自深度图，ORB-SLAM3 在采集结束后离线回放。
- frames.csv 记录相机平移、旋转误差及三组箱体误差。先用深度反投影求中心，再用相机旋转和平移将其变换到世界坐标。visible 表示检测通过矩形与正面面积筛选。
- results.csv 每条轨迹只在最后一帧计一次复核。fixed 始终使用首帧位姿，gt 使用逐帧真值，orb 使用对齐后的估计位姿。distance 是与首帧记忆的距离，error 是与箱子真值的距离。两项都不超过 100 mm 才算成功。
- gates.csv 只改变关联半径，正确定位标准保持 100 mm。QSR 分母为两次复核，拒绝和无回答都算失败。不能据此确定最优阈值。单目标颜色检测无法测试同色干扰下的误关联。

本轮目的是隔离位姿估计对语义关联的影响。下一阶段需要独立重复、干扰箱、遮挡宽度变化和更长轨迹，再评估身份切换与误接受。

## 06-C 至 06-E 双箱扩展（2026-12-23）

在解压目录执行以下命令复算。系统 Python 需有 OpenCV、NumPy、SciPy 和 Matplotlib。离线复算不需要 ROS 或 ORB 可执行程序。

```bash
/usr/bin/python3 study06_associate.py runs/study06/dual
/usr/bin/python3 study06_figures.py runs/study06/dual
```

重新采集需另行准备 ROS 2 Humble、Gazebo Classic 和本机 ORB-SLAM3 环境。先启动上文的 Study03 专用世界，再执行下面的命令。注意六个轨迹名必须作为同一个引号内的参数传入。

```bash
source /opt/ros/humble/setup.bash
D=runs/study06/repeat01
/usr/bin/python3 study06_dual.py "$D"
bash study06_replay.sh "$D" "left1 right1 left2 right2 left3 right3"
/usr/bin/python3 study06_associate.py "$D"
/usr/bin/python3 study06_figures.py "$D"
```

dual 目录中 quality.csv 为轨迹质量，decisions.csv 为各方法两阶段记录，ablation.csv 为汇总。synthetic.csv 是额外人工偏移，不能算作独立轨迹。六次双箱采集共 435 帧。未设置门限的最近邻在六次遮挡时均误认，固定 50 和 100 mm、自适应以及两个单项消融均完成六次拒绝与复核。该数据未显示自适应策略优于固定门限。完整方法和限制见教程。
