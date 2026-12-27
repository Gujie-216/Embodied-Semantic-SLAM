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
c=Canvas('Study28.pdf',pagesize=(596,842))
c.setTitle('Study28｜多视角语义地图精化与重复导航验证')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 28',9,teal);put(489,794,'2026-12-27',9,muted)
 put(42,747,title,23);put(42,718,sub,11,muted)
 box(42,52,512,1,'#C9DBDE');put(42,32,'ROS 2 + Gazebo    /    语义记忆实验手册',9,muted);put(508,32,f'{n:02} / {total:02}',9,teal)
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
import csv,textwrap
def rows(name):
 return list(csv.DictReader(open('results/'+name+'.csv')))
def para(s):
 p(*textwrap.wrap(s,42))
pages=[]
for name in ["mission.py","fusion.py","solver.py","score.py","ablate.py","run.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
total=8+len(pages)
a=list(csv.DictReader(open('summary.csv')))
def strip(keys):
 global y
 for j,(k,label) in enumerate(keys):
  x=42+j*174
  c.drawImage(k+'.png',x,y-117,164,123)
  put(x,y-135,label,9)
 y-=163
page(1,'重启小车后，还能直达搬走的目标吗？','Study28    /    面向长期自主寻物的多视角语义地图精化与重复导航验证')
strip([('raw/1/first/initial','01   同色的高、矮红柱'),('raw/1/first/scan1','02   首次找到搬走的高柱'),('raw/1/joint/arrival','03   重启后直达新位置')])
h('换一张地图，停车结果会怎样？')
para('同一批 12 个场景，小车分别读取不同版本的地图。第二次出发只转向一次、前进一次，停车后才拍照，不能在途中靠搜索补救。')
for label,z in zip(['最后一帧','三帧坐标均值','联合优化','主动侧移＋联合'],a[1:4]+a[5:]):
 n=int(z['success']);put(42,y,label,10);box(165,y-2,300,12,light);box(165,y-2,n*25,12,teal);put(480,y,f'{n} / 12');y-=28
y-=12
para('单帧地图让机器人每次都看到了高柱，但有五次停车超出指定距离。联合优化后，12 次都符合到达条件。主动侧移进一步降低地图误差，但未增加成功次数。')
end('本轮验证同一原点下的跨进程持久化。没有测试任意起点重定位、长期跨日变化或实体车。')
page(2,'拆开一次首次寻物和三次重复导航','实验协议    /    Gazebo Classic 11、ROS 2 Humble、差速车、同步 RGB-D')
h('首次任务    先记住，再搬移')
para('种子 2800 至 2811 控制高红柱的新位置。红柱原本在 (3.20, 0) 米，拍下初始画面后，仿真脚本将它移动到左侧或右侧。程序核对模型位置，控制器只获得旧观测向量。矮红柱及蓝绿两柱保持静止。')
para('机器人到旧位后转向搜索高柱，再从不同位置观察它。求解器保存三组目标坐标到 memory.json。首次任务结束后，机器人节点和 gzserver 均退出。')
h('重复任务    重新启动，先读文件再出发')
tab(['运行目录|任务与输入|次数','raw / first|正面接近，记录新地图|12','raw / single|读取最后一帧的里程计投影|12','raw / mean|读取三次投影的平均坐标|12','raw / joint|读取联合优化坐标|12','active / first|主动侧移采图|12','active / joint|读取侧移采图后的联合地图|12'],[140,300,72])
para('每轮重建同样的环境和出发位姿，高柱停留在新位置。目标坐标真值用于场景构造和评分。导航函数用磁盘读出的坐标。六组共 72 次物理仿真，统计配对单位为 12 个种子。')
end('数据索引    /    raw/1/first/events.json 记录每个观察点。truth.csv 的行号从 0 开始。')
page(3,'两根红柱怎样得到不同的 ID？','mission.py 第 21–35 行    /    用颜色筛选像素，再用深度和轮廓估算高度')
strip([('raw/1/first/arrival','旧位置只剩背景地标'),('raw/1/first/scan0','先看到矮柱，继续找'),('raw/1/first/final','近距离复核高柱')])
h('先分开相同颜色的连通区域')
code('n, lab = cv2.connectedComponents(mask.astype("uint8"))\ndepth = float(np.percentile(z[v,u],5))\ntop = 1 + ((h-1)/2 - v.min())*depth/f')
para('相机离地约 1 米。柱顶在图像中心行上方时，第二项为正。v.min() 是柱顶像素行。用深度低分位估计靠近相机的一侧，再按已知半径 0.17 米近似补偿中心。')
para('红色分量高度估计超过 1.02 米记为 tall，否则为 short。两根柱子实际高度分别是 1.23 米和 0.82 米。种子 1 首次左转看见 short，机器人继续转向才看见 tall。')
para('24 次首次任务的初始帧都检测到两个 ID。场景中只有一高一矮，颜色和高度相同、轮廓相连或严重遮挡的目标仍需要其他关联线索。')
end('练习    /    在副本中把阈值提高至 1.30 米，先预测哪个检查会失败，再运行单轮。')
page(4,'多视角怎样校正轮式里程计？','fusion.py 与 solver.py    /    复用 Study26 的鲁棒语义残差和稀疏联合求解器')
h('第一步    选择观察位置')
para('常规组看到高柱后沿视线接近至约 1.48 米，再到 1.10 米。主动组在目标前方 1.45 米处构造左右各偏 0.32 米的候选位。根据可见蓝绿柱到候选位的距离倒数和选取较高分，侧移后再转向高柱。')
code('waypoint = v - 1.45*ray + side*.32*normal')
para('ray 是目标方向，normal 与它垂直。该策略偏好接近固定地标，属于启发式选点。两组都采集了三次搬移后的目标观测。')
h('第二步    把旧位置移出新目标约束')
code("if j == 0 and key == 'tall': continue\nO.append([j, keys.index(key), *v, 0])")
para('程序知道首次拍摄后允许目标搬移，因此直接排除初始高柱。其他地标仍能跨帧共享位置。这里没有自动判断搬移时刻。每行依次记录位姿号、地标号和局部三维坐标，平面实验的高度项为零。')
h('第三步    联合优化关键帧与地标')
para('固定首位姿，相邻帧使用编码器相对运动，平移与角度尺度为 0.025 米和 0.085 弧度。用估计姿态将地标反投影到车体系，与观测相减。语义尺度为 0.04 米，采用鲁棒损失。此处没有额外闭环开关边。')
para('优化结果在首次任务结束后写盘，校正历史关键帧和地图。下一次行驶仍使用轮式里程计，未实时替换底盘位姿。')
end('代码细节    /    plain 指位姿边模式，语义项仍使用求解器默认的 robust=True。')
page(5,'分别评价地图、行驶和停车','每行 12 次    /    误差单位为厘米，路径为米，时间为仿真秒')
labels=['首次正面','重启单帧','重启均值','重启联合','首次侧移','侧移后重启']
tab(['组别|成功|出发误差|停车偏差|路径|时间']+[f"{label}|{r['success']}/12|{100*float(r['input_error']):.2f}|{100*float(r['stop_error']):.2f}|{float(r['path']):.2f}|{float(r['seconds']):.2f}" for label,r in zip(labels,a)],[111,67,95,91,73,75])
h('三个指标分别说明什么？')
para('出发误差是指令目的坐标与新目标真值的距离。首次使用旧位置，重启使用更新坐标。停车偏差取车体到目标中心距离与 1.10 米之差的绝对值。成功要求最后一帧看见高柱，且真实距离在 0.80 至 1.30 米内。')
para('首次正面任务平均耗时 24.64 秒，重启联合组为 7.43 秒，平均少走约 0.56 米。计时从发车到最后图像，不含建场、重启与后端写盘。首次任务含额外搜索和近距离视觉调整，两者任务量不同。')
h('为什么重启后停车偏差反而变大？')
para('首次可以反复看目标，最后按局部观测微调。重启组必须单段直达，执行时产生的转向误差也进入最终成绩。正面联合组停车偏差由首次的 0.43 厘米升到 3.31 厘米，但仍满足全部 12 次距离要求。')
end('边界    /    这批场景为开阔场地，未测路径规划、动态避障或任意方向出发。')
page(6,'消融实验，地标和多帧各贡献多少？','在相同的首次观测上重新求解    /    以下为平均目标坐标误差，厘米')
ab=list(csv.DictReader(open('ablation.csv')))
def avg(root,m):
 return 100*np.mean([float(z['error']) for z in ab if z['root']==root and z['mode']==m])
tab(['保留的证据|正面采图|主动侧移']+[label+'|'+ '|'.join(f'{avg(root,m):.2f}' for root in ['raw','active']) for label,m in [('去掉固定地标','no_fixed'),('目标只保留末帧，保留固定地标','last_only'),('完整联合优化','original')]],[264,121,127])
para('这里的末帧组仍有地标约束，与第 5 页不做优化的单帧导航组不同。移除静止地标后，目标观测难以独自纠正全局坐标偏差。72 次离线求解包含原始复算，未计入在线仿真次数。')
h('再看车体关键帧的定位误差')
para('对每条首次轨迹，比较相同事件时刻的估计位置与真值，先计算平面均方根误差，再跨种子平均。正面组从 8.13 降至 2.57 厘米。主动组从 4.55 降至 1.44 厘米。真值由事件时最近收到的消息索引关联。')
h('主动侧移值得吗？')
para('侧移使首次任务平均增加约 2.18 秒，联合地图误差平均少 0.85 厘米。12 对中有 10 对改善。按场景有放回抽样 10,000 次，平均差的 95% 分位区间为 −1.34 至 −0.38 厘米。双侧符号检验 p 约为 0.039，未作多重校正。')
para('侧移后的重启停车偏差却平均增加 0.29 厘米，两组成功数相同。样本只覆盖当前布局族，区间不能解释为新环境的性能保证。')
end('统计文件    /    paired.csv 采用前组减后组，wins 指前组指标更小的配对数量。')
page(7,'手算一轮，再写进大创报告','复盘种子 1    /    raw/1/first/memory.json 和 raw/1/joint/events.json')
h('在首次记录中读取三个坐标')
code("import json, numpy as np\nm = json.load(open('raw/1/first/memory.json'))\ne = json.load(open('raw/1/joint/events.json'))\nassert np.allclose(e['dest'], m['joint'])\nfor k in ['single','mean','joint']:\n    print(k, np.linalg.norm(np.array(m[k])-e['goal']))")
m=json.load(open('raw/1/first/memory.json'));goal=np.array(json.load(open('raw/1/joint/events.json'))['goal'])
tab(['读取方式|X / 米|Y / 米|目标误差 / 厘米']+[f"{k}|{m[k][0]:.3f}|{m[k][1]:.3f}|{100*np.linalg.norm(goal-m[k]):.2f}" for k in ['single','mean','joint']],[125,110,110,167])
para('本轮真值约为 (3.260, −1.873) 米。求解器没有读取这个真值。比较新进程记录的 dest 与旧进程保存的 joint，可以核实第二次导航确实使用了磁盘地图。')
h('阶段报告参考段落')
para('在 12 个配对搬移场景中，联合优化将单帧投影的平均地图误差从 29.93 厘米降低至 3.93 厘米，重启后直接到达次数从 7 次增加到 12 次。加入主动侧移后地图误差降至 3.09 厘米，直接到达次数维持不变。')
para('由于各轮复用同一出发坐标系，当前结果支持地图持久化与重复导航的可行性。后续需要随机化出发位姿，并单独评估跨会话重定位。')
end('避免过度推断    /    三个地图版本使用同一首次观测，但重启后的实际控制轨迹分别运行。')
page(8,'从记录复算到重新驾驶','解压后进入项目目录    /    依赖、目录含义和批处理方法见 README.md')
h('第一步    不启动 Gazebo 也能验证数字')
code('bash replay.sh\nhead -7 summary.csv')
para('脚本读取 72 条任务记录，核对重启目的坐标，复算 24 张联合地图并生成消融表。原始图像保留关键帧 PNG，重新测试深度检测需要再次运行仿真。')
h('第二步    亲手跑首次寻物和重启直达')
code('source env.sh\nexport ROS_DOMAIN_ID=109\nunset ACTIVE\n/usr/bin/python3 mission.py 1 first demo\n/usr/bin/python3 mission.py 1 joint demo')
para('需要可用的 X 显示和空闲 ROS 域。使用新目录。第一条 Python 命令结束后，打开 demo/1/first/memory.json，再执行第二条。检查第二轮只有 arrival 图像，没有扫描图像。')
h('第三步    对照主动侧移')
code('export ACTIVE=1\n/usr/bin/python3 mission.py 1 first side_demo\n/usr/bin/python3 mission.py 1 joint side_demo\nunset ACTIVE')
para('对照两个目录的 mid.png、memory.json 和真值轨迹。物理调度会带来数值波动。完整批处理使用 run.sh 与 active.sh，请在新的副本中运行，避免跳过已有结果。')
end('附录    /    文件行号在左侧，+ 为续行。其余环境与底盘源码随复现包提供。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'核心源码    /    对照复现包内的同名文件')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study28    /    '+name)
c.save()
