# Study08 实验复现

本实验比较固定向左、视觉选边、限加速度和综合策略。32 次在线运行来自 8 个配对仿真场景。每组 4 次普通地面、4 次低摩擦地面。控制使用轮关节反馈、已知绿色地标与 RGB-D 目标检测，无需 ORB-SLAM3。车体真值仅用于评分。各场景保持固定几何布局，变化的是摩擦、蓝板方向与干扰箱间距。详见 23 页教程。

## 从 PNG、NPY 和轨迹复算

在本目录执行，使用 Python 3、NumPy、Matplotlib、OpenCV。

```bash
/usr/bin/python3 study08_eval.py runs/study08/data
/usr/bin/python3 study08_figures.py runs/study08/data
```

online.csv 是 32 条真实在线运行的记录。decisions.csv 是相同轨迹上重算位姿的 128 行结果，不能当成独立样本。truth.csv 依次为仿真时间、X、Y、航向，encoder.csv 为仿真时间、左右轮累计里程、估计 X、Y、航向，使用秒、米和弧度。深度 NPY 单位为米。每次保存决策点图像，没有保存连续视频。最终试验仅包含 data 目录，试运行不参与统计。

## 重新启动仿真

需要 ROS 2 Humble、Gazebo Classic、gazebo_ros、gazebo_plugins、cv_bridge、message_filters 和 SciPy。项目复用 corridor.world 的传感器定义与 record_rgbd.py 的本机仿真环境函数。检查 ROS 域 93 无其他控制器，在全新目录中运行。

```bash
D=runs/study08/repeat
for p in fixed active smooth robust; do
  bash study08_run.sh "$D" 93 "$p" 1 2 3 4 5 6 7 8 || break
done
/usr/bin/python3 study08_eval.py "$D"
/usr/bin/python3 study08_figures.py "$D"
```

每次启动新的 gzserver，避免模型残留。若出现消息超时，检查对应的 log 文件和插件。实际仿真调度会改变轨迹，尤其低摩擦场景。综合策略是在观察失败后加入的探索性变体，需要在独立场景中冻结参数验证。
