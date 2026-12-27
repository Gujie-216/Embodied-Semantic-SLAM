# Study26
解压后在本目录执行 bash run.sh，覆盖 results 和 PDF。Ubuntu 22.04，Python 3.10，numpy scipy python3-opencv Pillow reportlab，系统字体 DroidSansFallbackFull 和 DejaVu。每条轨迹独立进程。脚本离线复算，不下载图像。PDF 中结论针对原始参数，修改后请复核。
 
输入复用 Study25 缓存。TUM RGB-D，Sturm 等，IROS 2012，https://webshare.cvg.cit.tum.de/g/rgbd/dataset/ 。fr1 对应 freiburg1_xyz，sitting 与 walking 对应 freiburg3 的 xyz，其余为 freiburg3 同名序列。npz 含 poses、truth（时间、位置和 xyzw 四元数）、loops（i,j,相对平移、旋转向量、内点数），npy 为 ORB 匹配与人像标记。box0 至 box2 来自 Study23 的 Gazebo 记录，经 Study25 提取，含 p A E O T B（位置、方向、边、红箱子局部观测、二维轨迹和箱子真值）。无原始图像、模型或前端重跑环境。各输入生成过程见 Study25。多目标数据是虚拟观测，无视野遮挡筛选，末帧仅留出语义观测，位姿图仍使用末帧。单箱回放用全部记录。

逐次 CSV 以轨迹命名，trial 0–9 开发，10–19 评估。单箱 clean 仅一次并单独汇总。mm 是平均目标误差，first 为目标 0，ate 为轨迹误差，均为毫米。success 是误差不超过 150 毫米的比例。hit 为移动目标触发更新，false 为被更新的静止目标数，changes 为目标编号与新段起点。iterations 为两次求解中较大的迭代次数。summary 为评估汇总，paired 为混合条件配对差。若复算单条可执行 python3 study.py walking_rpy。solver.py 为 Study25 求解器扩展，旧版 adaptive.py 和 tum.py 仅作为导入依赖，不单独运行。
