# Study10 跨会话重定位与动态语义记忆

在解压目录或项目 rgbd-simulation 目录运行。先阅读随包 PDF 第 1 至 10 页。附录收录主实验代码。压缩包另含复用的底盘、场景、检测模块和归档地图检查工具。

## 读取历史和复算（无需 ROS）

系统 Python 3 需 NumPy、OpenCV 和 Matplotlib。原始图像只保存关键帧截图与部分深度。离线评估使用保存的日志、位姿、决策图、SQLite 历史和末帧深度，不会重新生成每帧位姿。

```bash
R=runs/study10
/usr/bin/python3 study10_query.py "$R/chain0/history.sqlite" 6
/usr/bin/python3 study10_query.py "$R/chain0/history.sqlite" 7
/usr/bin/python3 study10_eval.py "$R"
/usr/bin/python3 study10_figures.py "$R"
/usr/bin/python3 study10_audit.py "$R"
```

sessions.csv 包含全部 42 次在线重访。replay.csv 为同批末帧上的三种记忆规则，非额外采集。summary.csv 含阶段得分，paired.csv 以六条序列为统计单位，readback.csv 来自独立进程查询。angles.csv 和 search.csv 是独立补测，搜索只评估是否找回位姿。运行记录中的时间使用仿真秒。搜索的 t 字段从首个编码器时间起算，与相机异步，首个样本可略小于零，不作为时延指标。

## 使用保存的地图检查一个已知视角

依赖本机 ORB-SLAM3 和编译环境。不要加载不受信任的二进制地图。

```bash
bash study10_build.sh
/usr/bin/python3 study10_check.py runs/study10
```

该命令读取归档 15 度图像并匹配原地图，未增加新样本。地图加载配置使用相对路径，请保持 runs/study10 目录名不变。

## 全部重跑

```bash
bash study10_all.sh runs/study10_repeat 81
```

选择新的相对路径和空闲 ROS 域。需要 ROS 2 Humble、Gazebo Classic、gazebo_ros、gazebo_plugins、cv_bridge、message_filters、SciPy、OpenCV、Eigen、GLEW、OpenGL 以及已编译的 ORB-SLAM3 与 Pangolin。本机 ORB-SLAM3 源码基准提交 4452a3c4ab75b1cde34e5505a36ec3f9edcdc4c4，已有本地构建配置与示例改动。库和词典分别位于 $HOME/ORB_SLAM3/lib 和 $HOME/ORB_SLAM3/Vocabulary/ORBvoc.txt。Pangolin 位于 $HOME/.local/slam-g0。本包不含这些第三方库和词典。study10_build.sh 使用 GCC -fno-access-control 访问该版本内部成员，换机前检查兼容性。study09_orb.cc 用于首访；study10_orb.cc 用于旧图定位。未修改第三方库源码。

六条序列轮换六个起点，分别在同一地图上重复相同七步条件。每次重启进程，只读取上一版记忆。地图不做增量合并。启动点在已知走廊通行区域，未测试全局路径规划。复跑中关键帧与图像时间可能变化；若建图失败或地图未生成，保留日志并使用全新目录。主实验没有用真值拟合地图。仿真覆盖多个会话，不能代表长期实地运行。报告中的两个补充搜索试验没有并入主实验，控制器只在空旷仿真起点搜索，不能直接部署到实车。
