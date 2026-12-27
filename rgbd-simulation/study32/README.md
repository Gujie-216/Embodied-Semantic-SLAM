# Study32 面向长期感知失效的安全探索与多源证据驱动自主重定位恢复

先打开 Study32.pdf 第 2 页看地图，第 12 页跟着做。教程原始版对应包里的 300 轮仿真与另行记录的 2 轮停车诊断。第 16 页起为核心控制、仿真与评分源码，完整可执行文件都在本目录。没有实车试验。

## 只看一轮

在解压根目录运行下列命令，使用 Python 3、NumPy、SciPy，无需启动 ROS。

```bash
python3 inspect_run.py 0 active
python3 inspect_run.py 0 pulse
python3 inspect_run.py 12 repair
python3 inspect_run.py 12 common
```

分别看正常换位、单次错误、短墙过期后纠正和参照物也过期的失败样本。输出中的 q(A) 表示 A 端权重。第 0 号 active 依次为 0.5000、0.9002、0.9862，最终到达并看到高红柱。第 12 号 repair 将暂定坐标约 (8.005, 0.174) 改为 (1.995, -0.174) 米。common 可打印 arrived 但目标核验失败。

## 完整离线回放

原环境为 Ubuntu 22.04.5、Python 3.10、NumPy 1.21.5、SciPy 1.8.0、Matplotlib 3.5.1、ReportLab 3.6.8 和 Pillow。原版 PDF 使用系统字体 fonts-droid-fallback、fonts-dejavu-core。可在具有相同库的环境中执行下列命令。若只检验数据，可止于 drift.py，跳过成图与生成教材。

```bash
bash replay.sh
```

- verify.py 以保存的轮式快照、RGB-D 检测结果及点云重新拟合，核对起点、输入筛选、票数、权重、探索动作、接受分支和转向后路径检查。参考输出为 300 轮、929 个视角、629 次探索动作、1,075 次路径检查、348 帧等待扫描。静止位移超过 10 毫米的告警有 1 条，原样保留。回放未重放连续电机控制和制动物理，也未从原始深度流重跑检测器。
- score.py 重建 trials.csv、summary.csv 和 paired.csv。每个模式单独统计，both 行只合并 active、turn、fixed 和 stride 的两个起点批次，不要把它们再次加到总数里。同一地图配对差先取平均，然后对 12 张地图做 10,000 次有放回重采样。p 为忽略平局的双侧符号检验，未作多重比较校正。
- diagnostics.py 生成 prefix.csv、guard.csv、six_geometry.csv。分别是既有轨迹上的 2×2 停止规则回放、只在离线去除点云约束与净距偏好的首步分析，以及按 6 种几何重新聚类的敏感性检查。轨迹末尾没有决策记作 unresolved。没有执行未经安全筛查的在线动作。
- drift.py 重算 stationary.csv。raw 为原 12 轮持续失效测试，probe 为 2 轮额外复测。仅复测保存了逐次速度发布记录，原组指令列留空。第 18 号在 29 次零速度指令下仍有最大约 59.85 毫米的实际位移，不能据此断定具体物理原因。
- figures.py 以 PNG、SVG 输出六张图。book.py 生成中文 PDF，叙述和示例针对原始试验。replay.sh 只在参考输入清单存在且匹配时重建教材。新试验输出表格和图，不会把原有结论套用到新数据。

## 在线重跑

需要 ROS 2 Humble、Gazebo Classic 11.10.2、gazebo_ros_pkgs、cv_bridge、message_filters、OpenCV 和可用的 X 显示。先在解压目录单独跑一轮。不要将仿真话题接到实体底盘。

```bash
source env.sh
ROS_DOMAIN_ID=79 /usr/bin/python3 execute.py 0 active demo
python3 inspect_run.py 0 active --root demo
```

在新目录完整重跑，保留原始数据。各脚本按顺序运行，需空闲 ROS 域 81 至 86、91 至 96，诊断复跑使用 73 和 74。主批次六个进程并行，每轮使用独立 gzserver。单个脚本会跳过已有 run.json 的主实验。若残缺轮次仅保留部分文件，先把该目录移出 raw，确认原因后再运行对应批次。probe.sh 使用新目录执行一次。仿真调度、雷达噪声和数值库会影响动作与秒数。

```bash
mkdir repeat
cp -r *.py *.sh maps corridor.world repeat/
cd repeat
bash run.sh && bash stress.sh && bash additional.sh && bash follow.sh && bash controls.sh
bash probe.sh
bash replay.sh
```

| 批次 | 轮数 | 内容 |
| --- | ---: | --- |
| run.sh | 72 | 第一批主动、原地、小步、单帧、正常、偏移 |
| stress.sh | 72 | 稀疏、前向、阻塞、完全对称、短墙过期、语义延后 |
| additional.sh | 60 | 第一批单次错票两组，第二批主动、小步、原地 |
| follow.sh | 36 | 第二批正确地图复核、过期不复核和过期复核 |
| controls.sh | 60 | 两批固定大步，第二批长时失效、柱体消失及共同变化 |
| probe.sh | 另 2 | 带指令日志的第 18、19 号停车复测，不加入主表 |

地图来自 Study28 留存的联合优化输出，经 Study31 沿用。沿用之前的差速运动、场景生成和 RGB-D 检测代码。初始位姿仅在两端附近变化，门墙几何、参考柱半径等为先验。起点序号 i 决定地图 i%12，扰动种子为 3200+i，i%4 等于 1 或 2 时翻转到对称端。开发试验与调试输出不计入结果，不随包发布。前期曾观察到规划耗时导致缓存扫描过旧，采集正式数据前已在转向前刷新激光，并保留过期停车逻辑。protocol.txt 记录实验顺序和后续探索性扩展，未作外部预注册。

## 字段与边界

- raw/起点编号/模式/ 包含 scene.world、run.json、truth.csv、关键帧 PNG、点云 NPY 和服务器日志。truth 每行依次为仿真秒、x 米、y 米、偏航弧度。run.json 中 events 的 obs 是检测值，used 是定位看到的输入，q 是 A 的权重，action 是局部地图航向与步长，checks 是转向后检查。首个视角编号为 0。hold、scan、guard、route 分别对应等待、定位、探索检查和导航检查。
- trials.csv 中 recovered、wrong、refused 三者互斥且和为 1。正确接受要求误差不超过 0.15 米和 5 度。err 和 yaw 是接受时的位置米数和偏航度数，拒绝时留空。recovery_s 只计正确恢复，explore_s 是至接受或拒绝的仿真时间，hold_s 为定时保持段，post_s 是正确恢复回合扣除等待后的时间。explore_m、total_m 使用采样真值轨迹。total_s 到任务结束。success 独立要求到达、车体到目标中心 0.8 至 1.3 米且终点识别高红柱。min_free 和 explore_free 为已扣除 0.31 米包络半径的采样最小净距。
- 实验没有断开相机插件。大多数模式在定位阶段屏蔽所有语义输入。normal、late、bias 使用非目标地标。每轮仍有终点视觉计分能力。prolonged 在至少 60 秒内限制定位激光至前半平面，然后脚本恢复全周。避障持续使用完整扫描。柱体与门洞属于同一激光源，若它们共同换端，复核仍可错误放行。
- 主动选点和固定小步均正确恢复 24/24，主动组快 4.66 秒、多走 0.49 米。事后增加的固定大步也恢复 24/24，比主动组快 0.71 秒。过期短墙复核、固定大步、持续故障及共同变化均按探索性证据解释，不能外推为任意地图或真实机器人安全结论。
