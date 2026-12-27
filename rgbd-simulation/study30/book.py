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
c=Canvas('Study30.pdf',pagesize=(596,842))
c.setTitle('Study30｜独立环境几何与持续错误重定位恢复')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 30',9,teal);put(489,794,'2026-12-27',9,muted)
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
for name in ["lidar.py","navigate.py","geometry.py","score.py","run.sh","moving.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
from score import read,walls
total=8+len(pages)
data=list(csv.DictReader(open('summary.csv')))
labels=['正常融合','视觉定位','激光定位','直接平均','冻结航点更新','几何复核','遇阻停车','遇阻重规划']
def strip(keys):
 global y
 for j,(k,label) in enumerate(keys):
  x=42+j*174;c.drawImage('raw/0/'+k+'.png',x,y-117,164,123);put(x,y-135,label,9)
 y-=163
page(1,'视觉一直出错，小车怎么找回自己的位置？','Study30    /    基于独立环境几何证据的持续错误重定位检测与自主导航恢复')
strip([('fusion/look0','01   相机看到固定物体'),('halt/stopped','02   搬移障碍后停车组'),('moved/final','03   重新绕行后确认目标')])
h('本次回答两个问题')
para('第一，视觉地标整体错位但彼此仍然一致时，能否利用墙面独立判断车在哪里？第二，原定路线被新障碍挡住后，小车能否修改路线并找到高红柱？')
for j in [1,2,5,6,7]:
 n=int(data[j]['final']);put(42,y,labels[j],10);box(162,y-2,285,12,light);box(162,y-2,285*n/12,12,teal);put(465,y,f'{n} / 12');y-=24
y-=10
para('柱长表示最终到达次数。前三行是固定障碍，末两行是途中搬移。单独使用激光定位也能全部到达。当前证据支持几何参考有用，不能据此断言融合一定更优。')
end('实验范围    /    96 次 Gazebo 在线任务，另有 48 次离线视场裁剪。图片取自种子 0 的不同组。')
page(2,'先复现 Study29 的失败条件','设计    /    沿用 12 张历史地图与 12 个随机初始位姿，每个种子对应八组任务')
h('传感器与地图')
para('ROS 2 差速车配同步 RGB-D 和独立的二维激光传感器。雷达安装高度约 0.31 米，以 10 Hz 覆盖一周，每圈 720 束，量程 0.12 至 15 米，模拟距离噪声标准差 5 毫米。')
para('相机凭颜色和高度识别蓝、绿、矮红柱，拟合二维刚体变换。高红柱是寻物目标，不参与定位。雷达只按墙面定位，已知矩形房间内壁 x 为 −2.35 与 12.35 米，y 为正负 3.35 米。')
h('让视觉位置持续发生共同偏移')
code('bias = rot(-b.pose[2]) @ np.array([.60, .45])\ntrial = {k: (v+bias).tolist() for k,v in obs.items()}')
para('共同偏移长度为 0.75 米。在每次出发重定位观测中，按编码器航向把它转到当前车体系。相对几何保持不变，单帧残差仍可能很小。正常融合组关闭注入。')
para('故障只作用于视觉重定位输入。激光组不采用视觉位姿。所有组到达后均使用未注入偏移的原始局部目标观测微调。未测试相机全程失效或两种传感器同时出错。')
h('怎么判分')
para('定位合格要求位置误差不超过 15 厘米、航向误差不超过 5 度。到达要求相机检出高柱且真值中心距为 0.80 至 1.30 米。分别在微调前与微调后判定。')
end('种子固定为 2900–2911。每轮独立启动仿真，但统计上的配对单位仍是 12 个场景种子。')
page(3,'从激光点云中找出四面墙','lidar.py 第 5–30 行    /    walls(X) 返回平移、旋转及墙面支持比例')
h('第一步    从平直片段估计朝向')
code('d = X[12:] - X[:-12]\na = -np.angle(np.mean(np.exp(4j*np.arctan2(v[:,1],v[:,0]))))/4')
para('用间隔 12 个采样点的连线估计方向，优先保留较长且中点靠近线段中心的片段 v。矩形墙的方向相差 90 度，角度乘四后它们投向相同方向。除以四后仍有四个可能的航向。')
h('第二步    枚举四种方向并优化位置')
para('将点云按候选角旋转，用后墙和两侧墙的坐标差做直方图投票。在 9 厘米范围内吻合点最多的候选进入优化。每个点到最近墙面的距离作为残差，使用 Cauchy 损失减弱柱子和障碍的影响。')
code("z = least_squares(residual,[tx,ty,yaw],\n                  loss='cauchy',f_scale=.035).x\nsupport = np.mean(residual(z) < .05)")
para('至少 42% 的点落在墙面 5 厘米范围内才返回位姿。若没有可接受的解，控制器会换向观察。此门限只衡量吻合程度，不能保证解唯一。')
h('第三步    不把地图真值当成机器人位姿')
para('墙面坐标作为已知先验，定位输入是扫描点。位置真值用于评分。移动障碍脚本另用真值设置阻挡位置，不向控制器返回该坐标。激光与视觉仍共享同一个仿真世界。')
end('读源码提示    /    这里的独立性指测量通道不同，并不代表所有误差在统计上相互独立。')
page(4,'怎样识别错误位置并自主恢复？','navigate.py 的 locate 函数    /    以 raw/0/fusion 中的记录为例')
h('检查两种定位给出的地图位置')
r=read(Path('raw/0/fusion/run.json'))
tab(['估计来源|X / 米|Y / 米']+[f"{l}|{r[k][0]:.4f}|{r[k][1]:.4f}" for l,k in [('视觉','vision'),('首次雷达','laser'),('转向复扫','pos')]],[212,150,150])
code('gap = np.linalg.norm(t-p)\nif gap > .18:\n    b.move(turn=.32)\n    X = b.cloud("retry")\n    L = lidar.walls(X)')
para('视觉与首次雷达相差约 0.746 米，超过 0.18 米门限。机器人拒绝视觉位置，转动 0.32 弧度再扫一次。两次雷达位置差不超过 0.10 米才采纳复扫位姿，否则停止。')
para('两者一致时，位置按视觉 20%、雷达 80% 融合，航向用雷达。该实现以平移分歧判断故障，尚未对纯航向故障设置独立门限。')
h('亲手核对这一轮')
code("import json, numpy as np\na = json.load(open('raw/0/fusion/run.json'))\nprint(np.linalg.norm(np.subtract(a['vision'], a['laser'])))\nprint(np.linalg.norm(np.subtract(a['pos'], a['laser'])))")
para('分别对照 0.18 和 0.10 两个门限。正常组 12 次均未触发拒绝；持续偏移的几何复核组 12 次都触发并通过复扫。')
end('门限是针对当前仿真设置的经验值，不能直接作为实体机器人安全标准。')
page(5,'消融实验揭示了终点指标的局限','每组 12 次    /    误差为出发阶段位置均差，单位毫米。路程为米，时间为仿真秒。')
tab(['方法|误差|定位|首达|最终|路程|时间']+[f"{l}|{float(r['err'])*1000:.2f}|{r['located']}|{r['direct']}|{r['final']}|{float(r['path']):.2f}|{float(r['seconds']):.2f}" for l,r in zip(labels,data)],[116,75,57,55,55,74,80])
para('视觉组仅用视觉定位，局部避障仍读取雷达。激光组仅用墙面定位，末端仍用相机确认高柱。正常融合组没有故障，末两组途中改变障碍位置。')
h('为什么直接平均也能全部到达？')
para('直接平均组的起点误差约 38.42 厘米，12 次均未达到定位标准。但经过绕行航点后，它重新用激光算出目标方向，最终全部到达。若只看最终成绩，就会遗漏出发时的系统误差。')
h('哪些结论有统计支持？')
para('几何复核相对视觉定位，最终到达为 11 胜 0 负 1 平，精确双侧配对检验 p = 0.00098。相对单激光、直接平均和冻结航点更新，最终成绩均打平。比较未进行多重校正。')
para('约 0.30 毫米是已知矩形边界、密集模拟点云和理想外参下的平移均差。它不代表实际传感器精度，也不代表目标地图达到了亚毫米精度。')
end('冻结航点更新组仍保留出发复核。它在静态布局也全部成功，因此不能宣称每次都要重算。')
page(6,'第一次规划之后，路又被挡住了','在线变化    /    初始障碍中心没有传给控制器。两组都在首个航点后改变障碍位置。')
for j,(mode,label) in enumerate([('halt','检测后停车'),('moved','检测后生成绕行点')]):
 d=Path('raw/0')/mode;r=read(d/'run.json');xy=np.loadtxt(d/'truth.csv',delimiter=',')[r['start'][0]:r['events'][-1]['idx']+1,1:3]
 x0=67+j*258;y0=y-149
 box(42+j*258,y-188,247,190,'#F0F5F6')
 def dot(v,rad,col):
  c.setFillColor(C(col));c.circle(x0+v[0]*47,y0+v[1]*47,rad,fill=1,stroke=0)
 dot(r['obstacle'],10,muted);dot(read(d/'change.json'),10,rust);dot(r['goal'],7,teal)
 c.setStrokeColor(C(ink));c.setLineWidth(1.5)
 c.lines([(x0+x*47,y0+v*47,x0+u*47,y0+w*47) for (x,v),(u,w) in zip(xy[:-1],xy[1:])])
 dot(xy[-1],4,'#DA9C22');put(52+j*258,y-15,label,10)
y-=212
p('种子 0 真值轨迹。灰蓝为原障碍，橙红为搬移后的位置，绿色为目标，黄色为停车点。')
para('先在限定走廊内按相邻点间距分簇，拟合半径 0.22 米的圆柱。初始方案在障碍两侧生成候选点。抵达首个航点后，测试脚本将障碍放在剩余目标方向前方约 0.80 米处。')
para('小车复扫并计算障碍圆心到目标线段的距离。小于 0.59 米时，停车组停止。重规划组在障碍侧方选取靠房间中间的候选点，检查两段距离并绕行，再次定位。')
para('两组均识别 12 次阻挡。重规划组完成 12 次寻物，平均行驶 3.61 米，耗时 33.69 秒。停车组按设计不继续，不能由此证明新方法优于其他路径规划器。')
end('仅验证单个已知半径、未知位置的障碍。耗时含搬移等待。未安装接触传感器，不能报告无碰撞率。')
page(7,'失效案例    半圈点云也能给出错误的高分','离线压力测试    /    将同一批 12 份激光组起点扫描裁成不同水平视场')
fov=list(csv.DictReader(open('fov.csv')))
tab(['水平视场|返回位姿|定位合格']+[f"{f} 度|"+'|'.join(str(sum(int(z[k]) for z in fov if int(z['fov'])==f)) for k in ['accepted','ok']) for f in (360,270,180,120)],[192,160,160])
X=np.load('raw/0/laser/start.npy')
for j,f in enumerate([360,180]):
 Z=X[abs(np.arctan2(X[:,1],X[:,0]))<=np.radians(f/2)]
 box(42+258*j,y-141,248,146,light);put(50+258*j,y-10,f'{f}°',10)
 for u,v in Z:box(117+258*j+10*u,y-94+10*v,1.3,1.3,teal)
 box(115+258*j,y-96,4,4,rust)
y-=161
para('图中为种子 0 的传感器局部坐标，橙色为雷达。裁到前方 180 度后，这一轮航向误差接近 180 度，位置误差约 1.45 米，算法却仍返回了结果。')
para('矩形环境存在相似的平行墙面。当前求解器依赖后墙投票，缺失后方信息时可能选错朝向。还需分离视场缺失和候选生成策略的影响。')
para('48 次裁剪复算没有重新驾驶，不能与 96 次在线任务相加后宣称有 144 次独立仿真。下一步可在方向候选难以区分时拒绝输出，并主动寻找不对称墙角。')
end('注意    /    不完整点云下的反例说明，墙面支持率超过 42% 并不保证定位正确。')
page(8,'从一轮复核到完整复现','解压后在项目目录执行。安装依赖、运行环境与 CSV 字段见 README.md。')
h('第一步    复算保存的记录')
code('bash replay.sh\nhead -9 summary.csv\ncat paired.csv')
para('score.py 评分并生成视场裁剪结果。verify.py 用保存点云核对雷达位置与恢复门限。book.py 生成教材。文字和示例解释原始结果，修改参数后请重新分析。')
h('第二步    在 Gazebo 中运行单个任务')
code('source env.sh\nROS_DOMAIN_ID=79 /usr/bin/python3 navigate.py 0 fusion demo')
para('需要可用的 X 显示和空闲 ROS 域。对照 demo/0/fusion 中的 start.npy、retry.npy 和 waypoint.npy，区分首次定位、拒绝后复扫及航点重算。')
h('第三步    在新目录重跑全部任务')
code('mkdir rerun\ncp -r *.py *.sh maps corridor.world rerun/\ncd rerun\nbash run.sh && bash moving.sh && bash replay.sh')
para('批处理会跳过已保存的任务。移动障碍测试最初有六轮因环境变量传递错误中断，修复后按原种子重新运行。debug 保留中断日志。物理调度会使新运行略有波动。')
h('大创报告可采用的结论')
para('独立墙面约束能在本组持续视觉偏移条件下恢复定位，但单激光定位也达到相同到达率。受限视场实验表明，几何解仍须接受方向可辨性检查。')
end('第 9 页起为核心源码。左侧为文件行号，+ 表示续行。其余底盘和环境代码随包提供。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'核心源码    /    对照复现包内的同名文件')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study30    /    '+name)
c.save()
