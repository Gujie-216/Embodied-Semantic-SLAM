# Study11 多场景泛化与主动重定位恢复

本目录中的 study11_book.py 生成本次教学 PDF，报告内的实验叙述对应随包数据。复算新实验时以实际日志和统计表为准。主程序使用三个各自建图的 Gazebo 环境，每个环境有四个朝向和两种布置。每次都重新启动仿真与 SLAM，使用首访的同一条对象记录，隔离上一次查询的影响。Study10 的连续记忆序列不并入本次结果。

## 用现成记录复算

在解压目录执行。需要 Python 3、NumPy、Matplotlib。下面的命令重算初版和修正版、配对结果、地图匹配矩阵与图，不需要打开仿真。它不会重算每帧 RGB-D 输入。只有试探图、关键帧、末帧与深度、轨迹、数据库外的 JSON 记忆快照及日志随包保存。

```bash
bash study11_score.sh runs/study11
```

m0、m1、m2 分别为单门、宽门带货架、双门带侧障碍。每个 map 子目录保留建图证据，atlas.osa 为对应地图。v0_90 表示原布局 90 度，v1_90 为环境改变后的配对条件。aligned 使用相同地图与首访坐标，独立执行全部 24 次。cross 为额外 18 次离线单帧地图匹配，每张图投给三张图，仅作地图特异性分析。

## 全部重新建图、导航和评分

```bash
bash study11_all.sh runs/study11_repeat 75
```

选择不存在的相对目录和空闲的 ROS 2 域。脚本串行执行。现场为隔离域并发采集，模拟调度、ORB 线程会造成数值和失败次数变化。不要覆盖也不要删除失败样本。若中途中断，查看对应的 server.log、orb.log 和 try*/orb.log。

依赖系统 ROS 2 Humble、Gazebo Classic、gazebo_ros、gazebo_plugins、cv_bridge、message_filters、SciPy、OpenCV、NumPy、Matplotlib、GCC、Eigen、GLEW、OpenGL。第三方库和词典需另外安装。编译假设 ORB-SLAM3 在 $HOME/ORB_SLAM3，包含 lib/libORB_SLAM3.so、Vocabulary/ORBvoc.txt；Pangolin 位于 $HOME/.local/slam-g0。源码基准为 4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4，本机有构建配置及示例改动。study10_build.sh 使用 -fno-access-control 访问当前版本内部成员；迁移环境时要核对兼容性。仅加载可信来源的地图。study09_orb.cc 建图，study10_orb.cc 重定位，study10_core.py 为原版，study11_aligned.py 为对齐版。两者的跳变检查仅差一个轮式位移旋转。

## 如何读表

- sessions.csv 每行一次运行。first 为首视角，locked 含搜索，reacquired 是转正后再次定位，nav 含门口与停车约束，state_ok 为状态命中，joint 再要求可见目标误差不超过 100 mm。
- attempts.csv 为逐次试探，step=0 是初始画面。budget.csv 在既有搜索前缀上截断，不是新的物理试验。
- summary.csv 按场景、改动、角度与事件分组。事件按固定种子排列，不是四个因素全交叉。paired.csv 以地图和角度为键做改动配对。
- tests.csv 的差值为测试条件减参照，p 是探索性双侧精确 McNemar 值。同图观测有关联，未校正多重检验。motion_check.csv 只用跟踪状态 2 的相邻记录。sensitivity.csv 不同评估容差仅用于解释，不修改在线控制门限。
- cross.csv 中 source 是图像来源，destination 是加载地图，matched 为 ORB 旧图匹配标志。rank.csv 按每张图像最高内点数做事后排序。每张图像只有一个源地图，其他地图虽与源图共用布景，其返回匹配成功不证明场景身份正确。map 图来自建图末帧，v1_0 为初版改动场景、0 度重访的末帧，只有后者独立于建图采集。
- 轨迹列为仿真时间、状态、视觉 X、Y、偏航、高度、轮式 X、Y、偏航。truth.csv 为时间与真实 X、Y、偏航，仿真真值只进入评分。时间秒、距离米、姿态弧度，带单位的字段以列名为准。
