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
c=Canvas('../output/pdf/Study16-多源故障辨识与自主恢复.pdf',pagesize=(596,842))
c.setTitle('Study16｜多源故障辨识与自主恢复')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 16',9,teal);put(489,794,'2026-12-24',9,muted)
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
R=Path('runs/study16')
def strip(paths):
 global y
 w=498/len(paths)
 for i,f in enumerate(paths):
  im=Image.open(f);a=w*im.height/im.width
  c.drawImage(str(f),42+(w+5)*i,y-a,w,a)
 y-=a+22
import csv
def read(name):
 return list(csv.DictReader((R/(name+'.csv')).open()))
pages=[]
for name in ['study16_'+f+'.py' for f in ['imu','model','probe','online','turn','score','checks','replay','plot']]+['study16_wait.sh','study16_turn.sh','study16_run.sh','study16_score.sh','study16_repeat.sh','study10_orb.cc']:
 lines=[]
 for i,s in enumerate(Path(name).read_text().splitlines(),1):
  while len(s)>94:
   lines.append((i,s[:94]));s=s[94:];i=''
  lines.append((i,s))
 step=(len(lines)+1)//2 if 49<len(lines)<70 else 49
 for k in range(0,len(lines),step):pages.append((name,lines[k:k+step]))
total=12+len(pages)
def find(name,**args):
 return next(d for d in read(name) if all(d[k]==str(v) for k,v in args.items()))
def fmt(x):return f'{float(x):.2f}'
def st(j,mode='active'):return find('stages',mode=mode,step=j)
def ab(v='full',s='online',j=0):return find('ablation',variant=v,scenario=s,step=j)
page(1,'三个传感器意见不一，该相信谁？','Study16   /   基于多源故障辨识与动态可信度分配的鲁棒语义 SLAM 及自主恢复')
strip([R/f'input/turn0_-1_{j}/final.png' for j in [0,1,3]])
p('同一台车，先正对红箱，再转离约 92 度，最后根据陀螺仪回转。中图不能在旧图上定位。','你将从这次失配出发，学习怎样保留旧目标、短时推算位姿，以及何时可以重新写入记忆。')
h('先分清三种实验')
tab(['实验|规模|验证问题','在线主动重试|36 条路线|错误视觉、轮滑、定位丢失','等时等待对照|18 条路线|短转向是否优于等待','无注入转向|6 条路线|失去旧视角后如何回来','离线回放|复用主动组|移除模块、模拟组合故障'],[152,112,248])
p('前两组在定位接口上人为设置故障。第三组完全保留原始视觉结果，实际改变相机视角。','核心目标是分清故障来源并保护记忆。即使保留的坐标仍然正确，也要单独检查是否完成复核。')
h('推荐阅读顺序')
p('第 2 至 5 页讲传感器、算法和评分。第 6 至 11 页对照实验数据，最后动手复算。','第 13 页起为源码附录。文件名与复现包一致，左侧数字是原始行号。')
end('适用范围    Gazebo 平面运动、指定旧图、停车后复核。三源估计在地图外部更新，不重写地图。')
page(2,'把 IMU 挂到车体上','study16_imu.py 在底盘 base 链接添加惯性传感器。加速度与角速度由模拟器生成。')
code('<sensor name="imu16" type="imu">\n  <always_on>true</always_on><update_rate>200</update_rate>\n  <plugin name="imu16_ros" filename="libgazebo_ros_imu_sensor.so">\n    <ros><remapping>~/out:=/imu16</remapping></ros>\n  </plugin>\n</sensor>')
h('识别传感器提供了什么')
p('加速度单位为米每二次方秒，角速度为弧度每秒。读取四元数的横滚、俯仰来补偿倾斜。','偏航由角速度积分取得。积分不读取仿真真值的平移或朝向，也不用轮式里程代替 IMU 位移。','不过两种传感器仍由同一个物理引擎驱动，视觉校准也用过首访轮式轨迹。三路误差可能相关。')
h('处理一个实际遇到的问题')
p('预跑发现 IMU 的消息头时间为零。正式采集记录每条消息到达时最近的关节消息时间。','按 200 Hz 的样本顺序建立时间轴，使用局部中位数对齐。0.01 秒是关节采样周期的一半。')
code('idx = np.arange(len(u)) * .005\noffset = np.median((u[:,0] + .01 - idx)[section])\ntime = idx + offset')
sync=sorted(float(d['sync_ms']) for d in read('online') if d['mode']=='active')
p(f'主动组各段时间拟合残差的第 95 百分位最大为 {max(sync):.1f} 毫秒。这一量不能证明真实同步精度。','时间重建依赖样本顺序与采样率。后续上车前要验证硬件时间戳、丢包、噪声与零偏。')
end('检查目录    worlds 中的 imu.csv 保存接收时间参考、三轴加速度、三轴角速度和四元数。')
page(3,'惯性航位推算，为什么需要停车？','从动作前约 0.1 秒开始积分，终点取停车后的拍摄时刻。每段重新以静止状态初始化。')
h('01    把加速度转到本段起点方向')
code("yaw = np.cumsum(u[:,6]*dt)\nangles = Rotation.from_quat(u[:,7:11]).as_euler('xyz')\nangles[:,2] = yaw\naccel = Rotation.from_euler('xyz',angles).apply(u[:,1:4])[:,:2]")
p('先对绕竖直轴的角速度积分，再结合横滚、俯仰旋转加速度，取水平分量。','只在近似平面运动下使用该简化公式。大幅度倾斜时需要完整三维姿态传播。')
h('02    加速度积分为速度，速度再积分为位移')
code('vel = np.cumsum(accel*dt[:,None],axis=0)\ndrift = vel[-1].copy()\nvel -= np.outer((u[:,0]-u[0,0])/(u[-1,0]-u[0,0]),drift)\nxy = np.sum(vel*dt[:,None],axis=0)')
p('停车后理论速度接近零。用末速度估计漂移，沿时间线性分摊并扣除，这里称为零速约束。','如果仍然在滑动，末速度可能包含真实运动。因此同时保存未校正增量，并在消融中比较。')
h('03    试算一个简单例子')
p('若 2 秒末估计速度为 0.10 米每秒，校正在第 1 秒减去 0.05 米每秒，到末尾减去全部漂移。','假设相同方向的漂移线性增长，扣除的位移约为 0.10 米。运动期间没有用未来数据控制小车。','位姿在停车得到完整片段后更新。这个实验不能说明连续高速行驶时也能保持相同精度。')
end('代码位置    integrate 计算增量，sample 同时保存校正与未校正版本。')
page(4,'三源一致性怎样决定权重','设 V 是当前校准视觉位姿，W 和 I 是从上一估计出发的轮式预测与惯性预测。')
code('d = delta(a,b)\nr = np.linalg.norm(d * [1,1,.8])')
p('delta 把偏航差归一化到主值范围。每弧度乘 0.8 米再计算欧氏范数。三个距离分别为 VW、','VI 和 WI。本轮以等效距离 0.16 米作为一致性门限。视觉分数 q 取内点数除以 200，','再限制在 0.15 至 1 之间。下表中各权重在使用前除以它们的和。')
tab(['证据|状态|视觉、轮式、惯性|允许写入','三对一致|agree|4q、1、0.5|是','仅 WI 一致|vision|0、1、1|否','仅 VI 一致|wheel|4q、0、1|是','仅 VW 一致|imu|4q、1、0|是','其他分歧|uncertain|0、0、1|否','视觉丢失，WI 一致|lost|0、0.55、0.45|否','视觉丢失，WI 分歧|lost|0、0、1|否'],[160,95,165,92])
p('例如 q 为 1，只有视觉与惯性一致时，两者归一化权重为 0.8 和 0.2，轮式预测被隔离。','权重是工程启发式规则。两路共同偏移时，少数的正确来源也可能被排除。','三方无法形成可靠判断时，保守地暂停记忆写入。此时仍使用惯性位姿，无法保证定位正确。')
end('关键限制    W 和 I 共用上一估计。两者一致也可能是共同继承了错误的初始位置。')
page(5,'从故障注入到主动复核','每条主路线首次拍照初始化，随后执行四个动作。记录同时保存原始定位与实际传给滤波器的输入。')
tab(['动作|输入与故障|待验证的能力','1   直行|保留原始视觉|区分轮滑和正常行驶','2   弧线|原始视觉 Y 加 0.35 米|辨识错误视觉或多源冲突','3   倒车|屏蔽视觉位姿一次|短时推算，冻结目标','4   复核|恢复原始输入|重新定位并安全写入'],[100,206,206])
p('三张旧图 × 三档摩擦 × 两个镜像方向 × 两次启动，形成 36 条主动路线。','地面摩擦参数为 0.85、0.20 和 0.06。小车在动作 3 检测到丢失后，才追加复核命令。','主动组按反方向发出 0.20 弧度每秒的角速度指令，持续 0.78 秒。等待组同期发送零速度。','等待组只复现第一轮的 18 种条件。两组实际运行时刻可能不同，比较相同的动作预算。')
h('保留了旧坐标，算不算成功？')
p('每次识别三只红箱，选择地图横向居中的那只。允许写入且正好检测到三个候选时才更新。','位置误差不超过 150 毫米、偏航误差不超过 5 度，记为位姿通过。目标误差不超过 100 毫米，','记为记忆有效。联合通过要求两者同时成立。新写入通过还要求本次确实更新了目标。')
p('箱子相对首访发生过移动，单条路线内保持静止。这有利于冻结策略。需要另做持续移动实验，','才能判断旧坐标何时失效。屏蔽的只是定位接口，相机仍可提供目标检测。')
end('不能把 36 条路线中的 144 个动作后观察点当作 144 次独立实验。')
page(6,'主实验结果：定位与记忆分开看','36 条主动路线。左图比较每个动作的运动预测与真值，右图展示三个来源的平均权重。')
pic(R/'weights.png',500)
rows=['动作|位置 mm|位姿通过|记忆有效|新写入通过']
for j,name in enumerate(['直行','视觉偏移','视觉丢失','主动复核'],1):
 d=st(j);rows.append('|'.join([name,fmt(d['pos']),d['pose_ok'],d['valid'],d['fresh']]))
tab(rows,[115,97,96,96,108])
p('动作 2 的视觉位置被平移，动作 3 整次屏蔽定位输入。两步都暂停了全部目标写入。','此时 36 条旧记忆仍有效，仅说明目标没有再次移动。动作 4 有 34 条重新写入并同时满足精度要求。','直行中，24 个动作的轮式预测相对真值偏差超过等效 0.16 米，系统识别其中 23 个。','剩下 1 个动作中惯性预测也偏差过大，系统给出不确定。请对照 diagnosis.csv 与 by_surface.csv。')
end('权重用于位姿估计，是否允许写入另有判断。即使当前位姿不可用，也可以保留上一次可靠坐标。')
page(7,'视觉丢失后，主动短转是否优于等待？','只取主动组第一轮和等待组的相同 18 种条件。第 4 步定位接口都已恢复。')
rows=['重试策略|平均转角|位置 mm|联合通过|新写入通过']
for mode,title in [('paired_active','主动短转'),('wait','等时等待')]:
 d=st(4,mode)
 rows.append('|'.join([title,fmt(d['turn'])+'°',fmt(d['pos']),d['joint']+' / 18',d['fresh']+' / 18']))
tab(rows,[114,97,97,95,109])
p('这里以主动与等待两种方式重新取帧。屏蔽只持续一个观察点，即使原地不动，视觉也能重新输入。','同一条件分别启动仿真，接触运动会有差异。这个对照检验短转的额外价值，不能单凭成功率归因。')
h('连续丢失多个观察点会怎样')
pic(R/'ablation.png',495)
p('右图用相同记录分别屏蔽最初 1、2、3 个动作的定位输入，不叠加主实验的视觉平移。','连续丢失三次时，位置误差均值依次为 22.86、31.08、45.69 毫米。第 4 步恢复到 25.82 毫米。','这里按动作计数，每段停车重置速度，不能把它换算为连续无视觉行驶的安全时长。')
end('左图中 No ZUPT 移除末速度校正，Equal 对所有可用来源等权。详细消融见第 10 页。')
page(8,'让相机真的离开旧视角','独立补充实验。三张图各取左右两个方向，地面摩擦 0.85。整个测试不屏蔽或修改视觉返回值。')
strip([R/f'input/turn0_-1_{j}/final.png' for j in range(4)])
p('从左到右为首次定位、转离旧视角、原地再试与回转复核。每一次都重新加载对应旧图。')
h('观察失败后，用陀螺仪找回原朝向')
code('found = observe(1)\nif not found and not observe(2):\n    spin(0.)\n    observe(3)')
p('首次成功后转向约 1.62 弧度。控制器积分角速度，用目标角减去累计转角来调节角速度。','连续两次失败才执行回转。回到起始朝向后，用新的 RGB-D 观测重新定位，并独立检测三个箱子。')
rows=['地图与方向|回转后朝向|位置误差 mm|红箱误差 mm']
for d in read('turns'):
 if d['step']=='3':rows.append('|'.join([d['tag'],fmt(d['truth_deg'])+'°',fmt(d['pos']),fmt(d['box'])]))
tab(rows,[130,120,134,128])
p('转离后 6 次全部失配，原地再试 6 次仍失配，回转后 6 次均通过位姿和红箱检查。','这验证了已知参考朝向下的短时恢复。没有测试任意起始朝向、长期漂移或未知地图。')
end('这是旧图单帧重定位失败，不能等同于连续建图过程中跟踪器的所有丢失情形。')
page(9,'什么情况下会把正确来源隔离？','固定高摩擦条件，取动作 2 的 12 个观测。保留真实传感器输入，逐组添加 0.35 米横向偏移。')
rows=['注入方式|一致|视觉错|轮式错|惯性错|不确定|误写']
for k,label in [('clean','无注入'),('vision','仅视觉'),('wheel','仅轮式'),('imu','仅惯性'),('vi_same','视觉与惯性同向'),('vi_opposite','视觉与惯性反向'),('all_same','三路同向')]:
 d=find('confusion',scenario=k)
 rows.append('|'.join([label]+[d[x] for x in ('agree','vision','wheel','imu','uncertain','bad')]))
tab(rows,[151,56,64,64,64,65,48])
h('读一行最容易误解的结果')
p('当视觉和惯性都向同一侧偏移时，两者彼此接近，轮式反而成为唯一分歧者。','系统把轮式隔离，12 次都错误写入目标。这是共同偏差导致的误判，单纯多数表决无法消除。','若两者向相反方向偏移，系统给出不确定并冻结写入。虽然避免了误写，当步的联合通过数仍为零。')
h('为什么单源结果不能代表真实检出率')
p('这 12 个高摩擦片段上，每种单独注入都被正确分类。注入幅度固定，且明显大于 0.16 米门限。','测试复用相同片段，各路坐标轴也未完全重合。这是可控故障试验，不能推广为任意误差下都能辨识。','进一步验证需要独立环境特征、时间连续性或其他外部约束，检查两路共同漂移的情况。')
end('表中“视觉错”等列代表算法报告的状态。真实故障由左侧的注入方式定义。')
page(10,'模块消融：保护记忆需要付出什么？','重放 36 条主动路线的四个动作。每种方法评价 144 次，动作与 RGB-D 观测不变。')
rows=['规则|位置 mm|记忆 mm|写入|误写|联合通过']
for k,name in [('full','完整策略'),('no_imu','去掉 IMU'),('no_wheel','去掉轮式'),('equal','等权融合'),('no_gate','允许每次写入'),('no_zupt','去掉零速约束')]:
 d=ab(k);rows.append('|'.join([name,fmt(d['pos']),fmt(d['mem']),d['write'],d['bad'],d['joint']]))
tab(rows,[132,81,81,63,56,99])
h('不要只数错误，还要数正常写入')
p('取消写入限制，写入从 69 增至 138 次，出现 11 次目标超差。完整组避免了这些错误，也放弃了','部分本可成功的更新。静态目标有利于保留原值，需要另测目标移动后旧记忆失效的代价。')
h('两项没有按预期改善的结果')
p('去掉轮式分支后平均位置误差更低。去掉零速约束也由 26.69 降至 17.17 毫米。','停车假设与采样时间误差值得排查，现有结果不能确定哪种因素导致差异。不要据此宣称模块必需。','双源消融同时改变决策规则。无 IMU 时靠视觉和轮式，无轮式时比较视觉与惯性，详见 model。')
p('按路线配对，完整策略比等权融合在 35 条路线上位置误差更低。相对无轮式组则为 17 胜、','19 负。符号检验仅为探索，同图内结果相关，且未对多项比较进行校正。')
end('可复核表    ablation.csv、paired.csv、sweep.csv。参数扫描没有替换主实验的预设门限。')
page(11,'把恢复失败也写进研究结论','追踪一条具体记录，再决定哪些结论能写进大创报告。')
h('失败示例    M2、中等摩擦、正向首转、第一轮')
rows=['阶段|状态|位置误差 mm|目标误差 mm|本次写入']
for d in read('online'):
 if d['tag']=='m2_f2_s1_r0':
  rows.append('|'.join([d['step'],d['state'],fmt(d['pos']),fmt(d['mem_mm']),d['write']]))
tab(rows,[65,111,118,118,100])
p('第一段运动中三源判断不确定，系统采用惯性推算。后续轮式和惯性都从这个有偏的位置出发。','即使最后视觉重新提供观测，另外两路也可能互相支持，拒绝正确视觉。请对照该目录的原始记录。','保留旧记忆避免了错误写入，却没有修复当前位姿。下一轮可用独立地标核验历史锚点。')
h('大创报告或论文结果段示例')
p('在三个已建图环境、三档地面摩擦及两种镜像动作下，开展 36 条主动复核路线。三源策略在','144 个动作后观察点的平均位置误差为 26.69 毫米，等权融合为 142.52 毫米。完整策略','写入 69 次，未出现目标超差写入。关闭写入限制后写入 138 次，其中 11 次超差。','在 18 个配对条件中，短转和等待各有 17 次完成合格的新写入。另在 6 次真实视角失配中，','按陀螺仪回转后均通过重定位和目标复核。视觉与惯性同向偏移仍可能造成共同误判。')
p('本实验没有拟合真实硬件噪声。对外报告应注明注入位置、模拟器版本、时间重建方式及旧图复用。')
end('后续验证建议    持续移动的箱子、惯性偏置、共同漂移、从未见过的布局及实车独立重复。')
page(12,'亲手复算和阅读源码','第 1 遍核对记录，第 2 遍读决策，第 3 遍才重新启动仿真。')
h('01    在解压根目录复算')
code("bash study16_score.sh\ncd runs/study16\ncat diagnosis.csv\ncat confusion.csv\ngrep '^m2_f2_s1_r0,' online.csv\ncd ../..")
p('系统 Python 3 需要 NumPy、SciPy、OpenCV 和 Matplotlib。评分会重新积分 IMU，','用 ORB 原始输出重建在线故障与结果，再生成消融、表格和图。不会启动仿真。','打开 online.csv 核对三项权重相加是否为 1。找一个 valid 为 1 但 fresh 为 0 的观察点。')
h('02    用失败案例读代码')
p('imu 文件看积分，model 文件看状态判定。online 文件对第二步和第三步的输入作受控修改。','turn 文件不改定位结果。score 负责真值评分，replay 做消融，checks 核对回转和分层诊断。','在 replay 中比较 vi_same 与 vi_opposite，解释为什么偏移方向能决定会不会错误写入。')
h('03    全部重新采集')
code('bash study16_repeat.sh repeat16')
p('使用全新目录，保留本轮原始日志。脚本复用旧图，编译探测器，运行三组仿真并评分。','需要 ROS 2 Humble、Gazebo Classic、IMU 插件、兼容的 ORB-SLAM3 与图形显示。','请按 Study16.md 核对环境。仿真和多线程调度可能改变结果，新实验以新生成的表格为准。')
end('下一页起按文件标行号。长行续排不重复行号，运行时请使用压缩包内的原文件。')
for n,(name,lines) in enumerate(pages,13):
 page(n,name,'源码附录   /   对照复现包的同名文件阅读，继承的场景与视觉模块也在包内。')
 for i,s in lines:
  put(42,y,str(i),8,teal,'mono');put(69,y,s,8.35,ink,'mono');y-=11.7
 end('Study16    /    '+name)
c.save()
