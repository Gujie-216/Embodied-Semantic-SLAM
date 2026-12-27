# Study17 环境几何与语义记忆复核

在解压根目录打开终端。随包 PDF 对应本次采集，复跑时以新的 CSV 为准。

## 直接复算

    bash study17_score.sh

需要 /usr/bin/python3、NumPy、SciPy、OpenCV 和 Matplotlib。脚本用已保存的 ORB 输出、IMU 与轮式数据重建三源决定，并使用原始激光、RGB-D，重新配准、复算地标和目标位置、核对在线记录，再进行消融、参数扫描和统计。不会重新运行 ORB 或启动 ROS。特定图像处理版本可能造成细微数值差异，若断言失败请保留记录排查。

## 从旧图重新采集

    bash study17_repeat.sh repeat17

目标目录必须不存在。复用 Study11 三张 atlas 及其视觉、轮式轨迹。先编译定位器，随后建立三份历史激光与彩色地标参考，再执行 48 条主路线和 12 条追加路线。主路线分两轮，本次跨会话中断后保留完整的第一轮，将未完成的启动移出评分目录，重新执行第二轮。脚本跳过已有 result.json；中断的残留目录须单独保留，不可当成成功记录。六个并发实例需要空闲 ROS 2 域 50 至 55，建参考图使用 40 至 42。

需要可用图形显示、ROS 2 Humble、Gazebo Classic、gazebo_ros、gazebo_plugins（IMU、ray、state）、gazebo_msgs、cv_bridge、message_filters、SciPy、NumPy、OpenCV、Eigen、Pangolin、GLEW、g++ 和旧图兼容的 ORB-SLAM3 与 ORBvoc.txt。默认 ~/ORB_SLAM3 和 ~/.local/slam-g0，见 study10_build.sh 和 study17_probe.py。第三方环境未打包。仿真时序和多线程定位存在波动。脚本对运行条件和完整性有断言，复跑出现新失败应单独记录。

## 日志

- runs/study17/ref 是已知停靠原点处的历史扫描与两块地标的 RGB-D 观测。旧图编号预先指定。参考图生成以激光配准修正转向后的方位；本次由 study17_rebuild.py 从参考帧重新计算，重跑入口 study17_ref.py 内置同样步骤。
- trials 的 m 是场景，c 是条件（0 正常、1 漂移、2 移箱与遮挡、3 二者都有），s 为横向起点符号并绑定注入方向，r 为重复轮次且起始 X 相差 6 厘米。yaw_ 是看到主实验失败后追加的搜索组。每个目录都有 start、query，告警后还有 1、可选的 -1 和 return，分别代表绿色地标、蓝色地标和回正后的观察。log 存原始 ORB 返回。IMU 消息头时间为零，按该动作内接收参考时间拟合采样间隔。轮式反馈控制旋转，IMU 只参与三源预测。
- events.csv 记录三源决定、告警、地标确认及回滚前后误差。memory_log.csv 是由路线输出重建的逻辑版本记录，initial 的误差也相对当前目标。回滚仅针对本次任务的语义记录，没有修改旧 atlas 或生产数据库。动态目标通过仿真状态服务在两帧间移动 0.38 米，评价依据为服务成功后设定的静态中心，非独立动作捕捉。遮挡物与移箱条件同时改变。
- methods.csv 和 summary.csv 的 pos、box 是毫米，deg 是度；good 要求箱子平面误差不超过 100 毫米，joint 再要求位置不超过 150 毫米、偏航不超过 5 度。各方法在自身输出时间评分。geometry 和 one_anchor 为同帧反事实消融，未单独开车。对拒绝修正的路线保留三源原估计与旧记忆。paired.csv 采用双侧符号检验，正 gain 表示完整策略更好。共享地图且未校正多重比较，统计只作探索。
- subsets.csv、sweep.csv 拆分配准使用的点集与告警门限。alerts.csv 对照仅查看目标位移的规则。anchors.csv 记录主动寻找地标的实际尝试。stress.csv 只改变保存的地标复核坐标，geometry 表示只偏移几何解，shared 表示历史地标也等量偏移。followup.csv 是 12 条新采集数据，yaw_replay.csv 是原失败条件换算法重放。
- PDF 生成器需 ReportLab、Pillow、DroidSansFallbackFull、DejaVu 并提前建立 ../output/pdf。说明文字只对应归档记录。
