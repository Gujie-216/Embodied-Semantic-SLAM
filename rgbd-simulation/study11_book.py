from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from pathlib import Path
from PIL import Image
import json,re
for f,p in [('zh','droid/DroidSansFallbackFull'),('en','dejavu/DejaVuSans'),('mono','dejavu/DejaVuSansMono')]:
 fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/'+p+'.ttf'))
out=Path('output/study05')
c=Canvas('../output/pdf/Study11-多场景泛化与主动重定位恢复.pdf',pagesize=(596,842))
c.setTitle('Study11｜多场景泛化与主动重定位恢复')
ink='#163143';teal='#006F69';muted='#496578';rust='#AC451D';light='#EBF5F3'
def box(x,y,w,h,color):
 c.setFillColor(C(color));c.rect(x,y,w,h,stroke=0,fill=1)
def put(x,y,s,z=11,col=ink,font='en'):
 c.setFillColor(C(col))
 for t in re.findall(r'[ -~]+|[^ -~]+',str(s)):
  f=font if t.isascii() else 'zh'
  c.setFont(f,z);c.drawString(x,y,t);x+=fm.stringWidth(t,f,z)
 assert x<=567,(x,s)
def page(n,title,sub):
 global y
 if n>1:c.showPage()
 c.bookmarkPage(str(n));c.addOutlineEntry(title,str(n))
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 11',9,teal);put(489,794,'2026-12-24',9,muted)
 put(42,747,title,23);put(42,718,sub,11,muted)
 box(42,52,512,1,'#C9DBDE');put(42,32,'Gazebo RGB-D    /    语义记忆实验手册',9,muted);put(508,32,f'{n:02} / {total:02}',9,teal)
 y=685
def h(s):
 global y
 put(42,y,s,14,teal);y-=24
def p(*ss):
 global y
 for s in ss:
  put(42,y,s,10.7);y-=18
 y-=9
def code(s):
 global y
 lines=s.splitlines();box(42,y-15*len(lines)+1,512,15*len(lines)+14,'#EAF0F5')
 for line in lines:
  put(52,y,line,9.4,ink,'mono');y-=15
 y-=23
def tab(rows,widths):
 global y
 for i,r in enumerate(rows):
  box(42,y-8,512,25,teal if not i else ('#EFF5F6' if i%2 else '#F9FBFB'))
  x=51
  for a,w in zip(r.split('|'),widths):
   put(x,y,a,10,'#FFFFFF' if not i else ink);x+=w
  y-=25
 y-=14
def pic(path,w):
 global y
 im=Image.open(path);height=w*im.height/im.width
 c.drawImage(str(path),(596-w)/2,y+7-height,w,height);y-=height+13
def end(s):
 global y
 print(c.getPageNumber(),round(y),s[:6])
 assert y>87
 box(42,63,512,31,light);put(52,74,s,10,teal)
import textwrap
R=Path('runs/study11')
def strip(paths):
 global y
 w=498/len(paths)
 for i,f in enumerate(paths):
  im=Image.open(f);a=w*im.height/im.width
  c.drawImage(str(f),42+(w+5)*i,y-a,w,a)
 y-=a+22
pages=[]
for name in 'scene.py map.py trial.py aligned.py eval.py analysis.py cross.py plots.py copy.py map.sh run.sh all.sh score.sh'.split():
 f=Path('study11_'+name)
 lines=[]
 for i,s in enumerate(f.read_text().splitlines(),1):
  while len(s)>95:
   lines.append((i,s[:95]));s=s[95:];i=''
  lines.append((i,s))
 for j in range(0,len(lines),49):pages.append((f.name,lines[j:j+49]))
total=9+len(pages)
page(1,'多场景泛化与主动重定位恢复','Study11   /   从第一次匹配失败，到机器人重新找到红箱子')
strip([R/f'm{i}/map/door.png' for i in range(3)])
p('从左到右为三个环境的建图画面。每次重访都重新启动仿真，预先加载对应旧地图。')
h('先看一次任务怎样才算完成')
p('机器人先确定自己在旧地图中的位置，再穿门到达记忆中的观察点，最后判断物体状态。','目标可见时还要检查位置。只要其中一步不合格，本次联合任务就记为失败。')
tab(['修正版的检查点|通过|如何读这个数字','初始视角定位|8 / 24|只看第一次尝试','允许主动旋转后定位|24 / 24|其中 16 次由失败恢复','导航并正确判断状态|24 / 24|含遮挡和原位置已空','联合任务|21 / 24|三次可见目标误差超限'],[195,95,222])
h('本次能回答什么')
p('在三个同类布局、已知旧地图的条件下，转向能恢复本轮全部初始定位失败。','另外 18 次离线测试发现，错误地图也会接受匹配。未知环境的选图问题仍然开放。')
end('阅读路线    第 2 页复算数据，第 4 页回放恢复，第 5 页理解修正，第 10 页起查源码。')
page(2,'先复算，再亲手重跑','解压复现包，在含 Study11.md 的目录打开终端。两种操作需要的依赖不同。')
h('01    用保存的记录检查成绩')
code('bash study11_score.sh runs/study11\ncd runs/study11\nhead -2 aligned/summary.csv\nawk -F, \'$14==0\' aligned/sessions.csv\ncd ../..')
p('复算用系统 Python 3、NumPy 和 Matplotlib。第一个命令重新读取日志、轨迹和真值。','检查汇总表第一行是否有 24 次任务、8 次首试通过和 21 次联合通过。','awk 选出第 14 列 joint 为零的行。试着用第 13 列 object_mm 解释每一次失败。')
h('02    在配置好仿真环境的主机上重新采集')
code('bash study11_all.sh runs/study11_repeat 75')
p('需要 ROS 2 Humble、Gazebo Classic、ORB-SLAM3 和编译依赖，具体路径见说明文件。','第二个参数为起始使用的域编号。选空闲域和全新相对目录，已有目录会被拒绝。','脚本先编译两个跟踪程序，再逐场景建图和运行初版，复制首访数据后执行修正版。','最后执行交叉地图检查和评分。原采集采用隔离环境并发运行，串行复跑可能有差异。')
h('03    学会定位原始证据')
p('m0/map/result.json 存放首访目标坐标。aligned/m0/v0_180 是修正版的一次重访。','try0/orb.log 记录首次匹配，trajectory.csv 记录移动，truth.csv 只用于离线评价。','包内保存关键图像和日志，未保存完整视频。重新评分无需重新启动 Gazebo。')
end('所有报告数字对应随包记录。自己重新采集时，请以新目录的统计结果为准。')
page(3,'控制变量与场景设计','每版 3 张地图 × 2 种布置 × 4 个初始方向，共 24 次。两版共 48 次在线重访。')
tab(['场景|首道门位置 / 宽度|变化特征|修正版联合通过','M0|3.05 / 1.80 m|单门通道|8 / 8','M1|3.85 / 2.40 m|宽门与货架|5 / 8','M2|3.35 / 1.60 m|侧障碍与第二道门|8 / 8'],[85,145,155,127])
pic(R/'routes.png',505)
h('同一张图怎样形成配对')
p('首访分别保存地图与目标记录。重访保持起点相同，初始偏航取 0、45、90、180 度。','v0 保留原布置。v1 移除 90 块纹理中的一半并加入障碍物，仍加载 v0 的地图。','每种布置包含原位、移动、遮挡、消失各一次。plan 用固定种子分配事件和执行顺序。','同一地图和角度的事件保持一致，因此能配对比较布置变化。角度和事件未完全交叉。')
h('怎样理解泛化')
p('三张图分别建图，复用同一套参数。它们共享走廊拓扑和部分纹理，也参与了开发排查。','这检验了相近布局间的表现。每次从首访快照恢复，不评估长期连续写入造成的累积误差。')
end('练习    在 aligned/sessions.csv 里筛选 scene=1，比较 changed=0 与 1 的相同角度。')
page(4,'回放一次背向目标的启动','打开 aligned/m0/v0_180。四幅图按 try0 到 try3 排列，机器人在原地寻找旧视角。')
strip([R/f'aligned/m0/v0_180/try{i}/view.png' for i in range(4)])
tab(['尝试|仿真时刻 / 秒|实际朝向|匹配数|结果','0|0.500|180.00°|0|失败','1|7.625|123.98°|0|失败','2|14.875|69.54°|0|失败','3|22.000|14.54°|237|通过'],[75,125,115,85,112])
h('读懂 study11_trial.py 中的循环')
code('for i in range(5):\n    if i: node.move(turn=-np.pi/3)\n    f=out/f"try{i}"\n    tr=open_tracker(f,root)')
p('i 为 0 时不动，之后每次请求顺时针转 60 度，最多四次。实际角度由运动反馈决定。','每次重新加载旧图尝试定位。找到后退出循环，根据视觉朝向调整车头，再启动导航跟踪。','从首试到第 3 次转向相隔 21.5 秒。此时平面误差 8.25 毫米，偏航误差约 0.038 度。')
p('评分检查旧图日志、跟踪状态 2、位置误差不超过 150 毫米、偏航误差不超过 5 度。','控制程序看不到这些真值误差。它靠视觉匹配决定何时停止搜索。')
end('练习    在 aligned/attempts.csv 中找这四行，比较命令角度与实际转角。')
page(5,'为什么定位成功，小车却停了','初版中有三次导航报 jump。先用同一段轨迹排查，再独立重跑所有条件。')
h('把两个方向不同的坐标系放到一起')
p('假设轮式里程计报告沿自己的 X 轴前进 0.4 米，而地图中的前进方向是正 Y 轴。','同一步运动分别写成 (0.4, 0) 和 (0, 0.4)。直接相减，残差约 0.566 米，','超过 0.45 米的跳变门限。先将轮式增量旋转 90 度，两者便能对齐。')
h('读 study11_aligned.py 第 80 至 89 行，拆成四步')
code('R = rot(anchor[2] - wheel0[2])\ndw = self.pose[:2] - wheel0[:2]\nshifted = anchor[:2] + R @ dw\nx = .30*x + .70*shifted[0]')
p('anchor 和 wheel0 是同一时刻视觉与轮式初始位姿。第 2 个下标存放偏航角。','前两维是平面位置。@ 表示矩阵乘法。先旋转相对位移，再加地图起点，得到地图位置。','融合只修正纵向 X。跳变检查也要对相邻两帧轮式增量使用同一旋转。')
tab(['初版 90° 轨迹|原最大残差|旋转后残差','M0 原布置|564 mm|22 mm','M0 改动后|528 mm|19 mm','M1 原布置|512 mm|45 mm'],[210,150,152])
p('表中两列来自同一轨迹的离线重算。在线效果要看重新执行的 24 次实验。')
end('不要通过放宽跳变门限来掩盖坐标系错误。先检查方向、单位和时间是否一致。')
page(6,'从旧坐标驶向观察点','读 Navigator.navigate 和 observe，分清控制门限、对象关联门限与评价容差。')
strip([R/f'aligned/m0/v0_{i}/final.png' for i in [90,0,180]])
p('从左到右依次为原位、移动、遮挡的末帧。每次都从首访同一条记录开始查询。')
h('01    行驶和停车')
p('车沿通道接近目标记忆 X 减去 3.55 米的位置。角速度同时修正偏航与横向偏差。','前方中央深度中位数小于 0.65 米时中止前进。停车后等待 0.8 秒，再开始复核。','评分还要检查重新跟踪、穿过规定门口、门侧余量 0.25 米和停车误差不超过 0.25 米。')
h('02    在地图里关联候选箱子')
code('points = [pose[:2] + rot(pose[2]) @ p for p in detect(rgb,z)]\ncandidate = min(points, key=lambda p: np.linalg.norm(p-prior))')
p('先把检测坐标变到地图中。有候选时选离 prior 最近的点。距离不超过 0.15 米判原位，','超过 0.15 米且不超过 0.60 米判移动。这种最近邻规则仍可能被更近的同色物体干扰。')
h('03    没找到候选时，沿旧位置检查深度')
p('旧目标投影窗口有效深度不足八成时返回未知。相对预期表面，近超过 0.20 米判遮挡，','远超过 0.20 米判原位已空。最多观察十帧，连续三帧状态一致且非未知才确认。','有坐标时取三次均值。原位已空只说明旧处的观测结果，无法排除物体已移到远处。')
end('0.15 米用于判断是否移动，0.10 米用于评价输出位置，两者用途不同。')
page(7,'把定位、导航与任务成功分开','同场景、布置、朝向和事件逐项配对。两版均允许搜索，区别是轮式增量的坐标处理。')
pic(R/'stages.png',502)
tab(['评价指标|初版|修正版','首次定位通过|8 / 24|8 / 24','搜索结束后定位通过|24 / 24|24 / 24','导航通过|21 / 24|24 / 24','联合通过|16 / 24|21 / 24','初始失败后最终联合通过|9 / 16|14 / 16'],[270,121,121])
h('主动搜索付出了多少代价')
p('修正版平均转动 1.21 次，全任务平均用时 30.69 仿真秒。0 度组平均用时 20.14 秒，','180 度组平均用时 44.20 秒。各组事件构成不同，时间差包含任务其他阶段。','初版记录若只保留前 0、1、2、3、4 次转动预算，定位通过数为 8、18、18、24、24。','这是对既有轨迹的截断分析，不能等同于独立运行的静止等待对照。')
end('定位恢复率为 16/16。恢复后联合通过率为 14/16。两个问题的分母相同，分子不同。')
page(8,'追查三次失败，检查统计证据','修正版的 12 次可见任务中有 9 次位置达标。其余 12 次遮挡或消失按状态评分。')
tab(['M1 条件|状态|目标误差|停车误差','原布置 180°|原位|100.351 mm|111.1 mm','原布置 45°|移动|115.573 mm|142.6 mm','改动后 45°|移动|117.097 mm|144.2 mm'],[160,100,126,126])
p('第一行若四舍五入为整毫米会显示 100。程序先用原值比较，再格式化显示。','误差集中在 M1，优先检查首访地图偏差、停车位姿和检测深度。现有数据无法确定主因。')
h('更换评价容差后，结论是否稳定')
tab(['容差 / mm|50|75|100|125|150','初版通过数|13|13|16|21|21','修正版通过数|15|16|21|24|24'],[152,72,72,72,72,72])
p('每列分母为 24，包含无需输出坐标的任务。主结果保持 100 毫米，其他列只作敏感性分析。')
h('亲手检验联合通过率差异')
p('修正版比初版多通过 5 次，反向变化 0 次，19 对相同。提升为 5/24，即 20.83 个百分点。','若五个不一致对独立且胜负等概率，双侧精确 McNemar 检验得到 2 × (1/2)⁵ = 0.0625。','同地图内多次运行相关，且做了多项比较。这个探索性结果不足以宣称统计显著。','修正版原布置为 10/12，改动后为 11/12。只有一对改变，不能推断增加障碍提升性能。')
end('复算入口    tests.csv 查看胜负和配对检验，sensitivity.csv 检查评价容差。')
page(9,'错误地图也能匹配，论文怎么写','额外负对照使用 6 张 RGB-D 观测，每张依次加载三张候选地图，共 18 次单帧测试。')
pic(R/'maps.png',500)
h('为什么还要检查地图身份')
p('三张图来自建图末帧，另三张来自改动布置下的 0 度重访末帧。12 次加载错误地图时，','跟踪器全部报告匹配。共享纹理和相似结构可能引发混淆。单张地图内部的编号无法区分环境。','事后按内点数最高选择，6 张均选中来源地图。其中半数图像来自建图阶段，样本也很少。','因此该排序只能作为下一轮候选策略。在线实验始终预先指定旧地图。')
h('可用于大创阶段报告的结果段')
p('在三个同类 Gazebo 场景的 24 次指定地图重访中，初始视角定位通过 8 次。引入有限次数','的原地转向后，其余 16 次均通过定位检查。对齐视觉与轮式位移坐标后，联合任务通过率','由 66.67% 升至 87.50%。三次剩余失败均发生于宽门货架环境，目标误差超过 100 毫米。','错误地图测试表明，视觉匹配成功仍不足以确认场景身份。')
h('投稿前还缺哪组证据')
p('冻结参数并留出新拓扑，增加独立建图和不同起点。对照静止等待、固定旋转和按信息选视角。','让机器人在未知地图集合中选择或拒绝，再统计误接受率、定位耗时和联合通过率。')
end('附录按文件列出 Study11 源码。左侧为原行号，长行续排。继承模块与编译脚本见复现包。')
for n,(name,lines) in enumerate(pages,10):
 page(n,name,'源代码   /   用行号对照复现包中的同名文件。空白行号表示接续上一行。')
 for i,s in lines:
  put(42,y,str(i),8,teal,'mono');put(69,y,s,8.35,ink,'mono');y-=11.7
 end('Study11    /    '+name)
c.save()
