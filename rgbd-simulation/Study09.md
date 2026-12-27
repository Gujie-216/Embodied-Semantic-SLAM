# Study09 在线视觉 SLAM 与持久化语义记忆

在本目录运行。建议先阅读随包 PDF 的前九页，按第 2 页查询基线和快照。附录为新增主要代码，压缩包另含复用的底盘、测量模块和编译配置。

## 离线复查（无需 ROS）

系统 Python 3 需 NumPy、OpenCV、Matplotlib 和 sqlite3。以下命令只更新派生结果，不覆盖采集数据。

```bash
R=runs/study09
/usr/bin/python3 study09_query.py "$R/v2/c1/memory.sqlite"
/usr/bin/python3 study09_query.py "$R/v2/c1/hidden/after.sqlite"
/usr/bin/python3 study09_eval.py "$R/data"
/usr/bin/python3 study09_eval.py "$R/v2"
/usr/bin/python3 study09_report.py "$R"
```

data 是初版。c5 初次建档失败，四个后续条件未执行，audit.csv 保留失败分母，sessions.csv 和 comparison.csv 仅统计建档成功的组。v2 是完整重跑。test 是前期定位跳变试跑，不参与两轮汇总。readback.csv 为每次运行后另开进程读取数据库的记录。末帧离线对照统一使用修正版检测器。重新建图必须重跑仿真，因仅保存若干关键图像，未保存全部 RGB-D 输入。

## 在线重跑

本机依赖 ROS 2 Humble、Gazebo Classic、gazebo_ros、gazebo_plugins、cv_bridge、message_filters、SciPy、C++14、Eigen、OpenCV、GLEW 和 OpenGL。需已有 $HOME/ORB_SLAM3 的头文件、编译好的 lib/libORB_SLAM3.so 和 Vocabulary/ORBvoc.txt，以及 $HOME/.local/slam-g0 下的 Pangolin。第三方 ORB-SLAM3、词典和库文件未打包。异机运行要检查 study09_build.sh 与 study09_live.py 中路径。运行域号需空闲。

```bash
bash study09_build.sh
R=runs/study09_new
for i in 1 2 3 4 5 6; do
  bash study09_run.sh "$R/data" 73 "$i" || echo "Check logs in $R/data/c$i"
  bash study09_batch.sh "$R/v2" 73 "$i" || echo "Check logs in $R/v2/c$i"
done
/usr/bin/python3 study09_eval.py "$R/data"
/usr/bin/python3 study09_eval.py "$R/v2"
/usr/bin/python3 study09_report.py "$R"
```

每次使用新的根目录。先检查每条失败日志，勿当作成功。统计脚本假设每组至少有建档结果，若出现基础设施异常应先排查。study09_run.sh 在未设置 STUDY09_V2 时运行初版，study09_batch.sh 显式启用修正版。ROS 仿真时序与 ORB 多线程调度可影响重跑结果。

## 数据约定

trajectory.csv 无表头，依次为模拟时间、ORB 状态、视觉 X、Y、偏航、高度、轮式 X、Y、偏航。truth.csv 为模拟时间、真值 X、Y、偏航。位置米、角度弧度。truth 只评分，不作为导航观测。depth.npy 为末帧浮点深度米。每个条件的 result.json 含各次投票、输出状态和事后评分用真值。SQLite 基线保留首访，重访按独立分支保存。clear 表示旧位置视线已空出，occluded 表示被遮挡，均不能返回当前位置。没有跨会话保存 ORB 地图，没有异起点重定位、自由空间全局规划或实车验证。

修正版 6 个建档、24 个查询共 30 次运行。24 次查询均通过预设状态、定位及导航条件。初版和修正版切换了两个模块，六组共享场景结构，统计只用于探索。离线末帧轮式位姿比融合更准，详见 PDF 和 comparison.csv。
