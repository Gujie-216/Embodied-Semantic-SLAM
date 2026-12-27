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
c=Canvas('Study29.pdf',pagesize=(596,842))
c.setTitle('Study29｜随机初始位姿重定位与长期语义寻物')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 29',9,teal);put(489,794,'2026-12-27',9,muted)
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
for name in ["navigate.py","geometry.py","base.py","car.py","score.py","run.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
total=8+len(pages)
data=list(csv.DictReader(open('summary.csv')))
def strip(keys):
 global y
 for j,(k,label) in enumerate(keys):
  x=42+j*174;c.drawImage('raw/'+k+'.png',x,y-117,164,123);put(x,y-135,label,9)
 y-=163
page(1,'换个起点，小车还能找到旧地图里的红柱吗？','Study29    /    面向跨会话随机初始位姿的自主重定位与长期语义寻物导航')
strip([('0/consensus/look0','起点观察，识别固定物体'),('0/consensus/look1','转动相机，重新估计位姿'),('0/consensus/final','绕行后确认高红柱')])
h('同样的共同偏移，持续时间改变了结果')
for label,j in [('单帧检查，短时偏移',4),('跨视角复核，短时偏移',5),('跨视角复核，持续偏移',7)]:
 n=int(data[j]['success']);put(42,y,label,10);box(188,y-2,260,12,light);box(188,y-2,260*n/12,12,teal);put(464,y,f'{n} / 12');y-=29
y-=8
para('如果所有地标看上去一起向右移动，机器人可能以为自己向左走了。只错一帧时，转向重新观察能提供新的判断依据。错误在多个方向保持一致时，重复观察仍会确认错误位置。')
h('如何读这份实验手册')
p('第 2–4 页    从随机起点出发，估计位姿并绕过障碍。','第 5–7 页    对照八组实验，检查失败轨迹和统计证据。','第 8 页    亲手复算，再启动一轮 Gazebo。第 9 页起为核心源码。')
end('范围    /    Gazebo Classic 仿真。沿用 Study28 的 12 张地图，测试跨进程复用和短时故障。')
page(2,'一张旧地图，十二组随机起点','实验问题    /    地图坐标已知，但车体原点和朝向发生了变化')
h('第一步    读取上一阶段的地图')
para('每轮启动新的 ROS 2 节点和 gzserver。maps 目录来自 Study28 正面采图的联合优化结果。蓝柱、绿柱、矮红柱提供定位，高红柱是寻物目标。即使相机看到高柱，也不让它参与重定位。')
code("M = json.loads(Path(f'maps/{i}.json').read_text())['landmarks']")
h('第二步    把机器人放到不同位置')
para('按种子 2900 至 2911 抽取起点。横坐标在 −0.45 至 0.42 米，纵坐标在 −0.65 至 0.65 米，偏航角在 −0.70 至 0.70 弧度。每个种子配一张地图与一个障碍布局。全部方法复用对应设置。')
h('第三步    建立评分规则')
tab(['指标|成功条件或计算方法','重定位合格|平面误差不超过 15 厘米且航向误差不超过 5 度','首次到达|在 arrival 帧检出高柱，真实中心距 0.8 至 1.3 米','最终成功|视觉微调后的 final 帧仍满足同一判据','任务时间|从发车到末次观测，包含转向与消息等待','路径长度|位置真值采样点间的平面距离之和'],[120,392])
para('相同颜色依靠已知高度差区分。控制器使用视觉观测、编码器、旧地图和预先给定的障碍位置。真值用于布景核查与事后评分。')
end('设计限制    /    这是有限范围的随机起点。未验证陌生地图、跨日变化或无标记自然场景。')
page(3,'如何从两个物体算出车的位置？','geometry.py    /    将车体系的点 X 与旧地图的点 Y 一一配对')
h('先用一个简单例子建立直觉')
para('假设机器人朝向与地图一致。地图里蓝柱在 (4, 1)，相机测到它在 (3, 1)，两者相减得到车在 (1, 0)。如果朝向未知，一个点无法区分平移和旋转，因此至少要两个不同位置的地标。')
code('u, _, v = np.linalg.svd((X-X.mean(0)).T @ (Y-Y.mean(0)))\nR = v.T @ np.diag([1, np.linalg.det(v.T@u.T)]) @ u.T\nt = Y.mean(0) - R @ X.mean(0)')
para('先减质心去掉平移，再用奇异值分解求二维旋转。行列式项避免镜像。最后把观测质心旋转到地图方向，两质心之差就是 t。所有地标等权。')
h('再看为什么残差会骗人')
code('residual = np.linalg.norm(X @ R.T + t - Y, axis=1).max()')
para('最大残差小于 0.10 米时通过单帧检查。如果所有观测同时加上偏移 b，把 t 改为 t − Rb 就能抵消它，点间几何关系不变。残差很小也可能整体定位错误。')
h('让机器人转向再看')
para('小车原地转动，记录最近一次通过单帧检查的位置。新旧位置差不超过 0.18 米才接受。若差异过大，用新估计替换参考继续观察。最多尝试八个方向。没有检查两次航向是否相符。')
end('复核依据    /    原地转向时车体中心应近似不动。检查的量是两次地图位置之差。')
page(4,'从重定位到绕行和停车','navigate.py    /    将目标和已知障碍投回当前车体系')
code("g = R.T @ (M['tall'] - t)\nc = R.T @ (obstacle - t)")
para('g 是高柱相对于小车的方向和距离。c 是低矮圆柱障碍的中心。已知障碍半径 0.22 米，算法检查的是线段与圆心的距离。')
h('同一场景的实际轨迹    /    种子 0，俯视图')
for j,(mode,label) in enumerate([('common','单帧检查'),('consensus','跨视角复核')]):
 d=Path('raw/0')/mode;r=json.loads((d/'run.json').read_text())
 xy=np.loadtxt(d/'truth.csv',delimiter=',')[r['start'][0]:r['events'][-1]['idx']+1,1:3]
 x0=82+j*258;y0=y-137
 box(42+j*258,y-181,247,183,'#F0F5F6')
 def dot(v,rad,col):
  c.setFillColor(C(col));c.circle(x0+v[0]*47,y0+v[1]*47,rad,fill=1,stroke=0)
 dot(r['obstacle'],.22*47,rust);dot(r['goal'],7,teal)
 c.setStrokeColor(C(ink));c.setLineWidth(1.5)
 c.lines([(x0+x*47,y0+v*47,x0+u*47,y0+w*47) for (x,v),(u,w) in zip(xy[:-1],xy[1:])])
 dot(xy[0],3,ink);dot(xy[-1],4,'#DA9C22');put(52+j*258,y-15,label,10)
y-=204
p('深蓝线为真值轨迹，橙红圆为障碍，绿色为目标，黄色为停车点。')
para('直线净距大于 0.77 米时直接前进。否则沿目标方向的法线，在障碍两侧尝试 0.94、1.12 和 1.30 米三个偏移。保留两段圆心距均大于 0.75 米的候选，选择总路程最短的一条。')
para('按编码器分段执行，预定停车距离为 1.10 米。看到高柱才会转向并前后微调，平移限幅 0.40 米。没有在线避障或碰撞传感器，规划净距不保证实际执行净距。')
end('曲线来自 truth.csv。障碍按实际半径绘制，起点、终点和目标符号为方便阅读而设置。')
page(5,'八组实验，九十六次在线运行','每组 12 次    /    位置误差为厘米，角度为度。三个计数列分别为合格或成功次数。')
labels=['默认原点','无故障单帧','单点不检查','单点复核','共同偏移单帧','共同偏移复核','无故障复核','持续偏移复核']
tab(['条件|位置误差|角误差|定位|首达|最终|超时']+[f"{l}|{float(z['err'])*100:.2f}|{float(z['angle']):.2f}|{z['located']}|{z['direct']}|{z['success']}|{z['timeout']}" for l,z in zip(labels,data)],[119,83,70,57,57,57,69])
h('第一对    小车是否需要重新定位？')
para('直接假定车在原点时只有 1 次成功。无故障单帧组先找到至少两个地标，位置误差降至 3.23 厘米，最终成功 11 次。单帧指只需一次合格解，地标不足时仍会转向。')
h('第二对    单点错误能否被拒绝？')
para('在首个可解视图中沿两个地标连线推移一个地标 1.10 米。不检查时首次仅 2 次到达，视觉微调挽回 3 次。检查最大残差并换向后，12 次都拒绝了注入错误，11 次最终到达。')
h('第三对    多点共同偏移')
para('首个可解视图整体加 (0.60, 0.45) 米。单帧组全部失败，跨视角复核组全部成功。最后两行为查看初步结果后追加的边界测试。')
end('单点复核靠单帧残差拒绝并重试。共同偏移复核还要求两次位置一致。两者判据不同。')
page(6,'恢复能力的代价与边界','包含失败和超时    /    观察数统计定位画面，路程为米，耗时为仿真秒')
tab(['条件|观察数|路程|总耗时|停车中心距 m']+[l+'|'+'|'.join(f'{float(z[k]):.2f}' for k in ['looks','path','seconds','gap']) for l,z in zip(labels,data)],[128,83,85,90,126])
para('没有故障时，跨视角复核的平均时间增加约 5.60 秒，定位均差虽降至 1.91 厘米，最终成功次数从 11 降到 10。小车执行更多转向，不能据此认定转向是失败的唯一原因。')
h('追加压力测试    如果每一帧都错呢？')
para('把偏移按编码器航向反向旋转后加入每个可解视图，使偏移在起始坐标系中近似固定。两次估计可以互相吻合，但都偏离真值。12 次均未通过定位评分，最终成功 0 次。')
para('共同偏移单帧组有 3 次运动超时，持续偏移组有 1 次，均计为失败。超时轮使用已保存的最后有效注入观测重新计算位姿。首次调试中另有两次超时未写完整记录，保留中断日志并按原种子重跑。')
end('注意    /    短时共同偏移只影响第一个可解视图，不能外推到持续漂移或所有传感器故障。')
page(7,'复盘失败，再写进大创报告','检查种子 6    /    重定位合格，仍然没有完成寻物')
strip([('6/clean/look0','定位时看到蓝柱和矮红柱'),('6/clean/arrival','停车时未检出指定高柱'),('0/consensus/final','成功案例，末帧检出高柱')])
para('种子 6 的无故障单帧组位置误差约 2.75 厘米，航向误差 0.43 度。停车时离目标仅 1.03 米，但相机只检出绿柱。若只检查到达半径，这一轮会被错误计为成功。')
h('配对统计怎样读？')
para('以相同地图和起点为一对，仅对结局不同的配对做双侧精确二项检验。无故障单帧对默认原点为 10 胜 0 负，p = 0.00195。单点复核对不检查最终为 7 胜 1 负，p = 0.0703。不能仅用成功率差宣称显著。')
para('短时共同偏移下，跨视角对单帧为 12 胜 0 负，p = 0.00049。所有 p 值均未作多重比较校正。独立条件只有 12 组起点与地图，96 次运行不能当作 96 个不同环境。')
h('阶段报告参考表述')
para('在固定物体可识别、单障碍位置已知的模拟场景中，跨视角位置复核能拒绝短时一致性偏移，但面对持续系统偏差仍会接受错误位置。后续应引入独立于当前视觉测量的几何参考，并验证跨场地泛化。')
end('证据来自颜色和高度可区分的模拟物体。未测试无标记自然特征定位或实物机器人。')
page(8,'跟着代码复现一次','完整工程    /    环境依赖、数据列和批处理方法见 README.md')
h('先复算已有记录')
code('bash replay.sh\nhead -9 summary.csv\ncat paired.csv')
para('在解压目录执行。脚本读取历史观测、真值和事件，重新生成表格及教材。请在副本中修改参数。复算不启动 Gazebo，也不会重新检测深度图。')
h('再亲手完成一轮主动复核')
code('source env.sh\nexport ROS_DOMAIN_ID=80\n/usr/bin/python3 navigate.py 0 consensus demo')
para('使用空闲 ROS 域及可用 X 显示器。在 demo/0/consensus 中查看 look、arrival 和 final 图像。将 run.json 中的 obs 与 injected 对比，区分原始检测和程序注入的偏移。')
h('最后重跑八组实验')
code('mkdir repeat\ncp -r *.py *.sh maps corridor.world repeat/\ncd repeat\nbash run.sh && bash extra.sh && bash boundary.sh\nbash replay.sh')
para('按顺序运行，每批同时启动六个模拟器。run.sh 运行基础四组，extra.sh 注入一次共同偏移，boundary.sh 测试无故障和持续偏移。程序会跳过已有 run.json 的任务。物理调度会导致新运行结果波动。')
para('源码阅读顺序为 navigate.py 的 locate、plan、navigate，再看 geometry.py 的 fit，最后用 score.py 核查每一项判定。')
end('附录    /    左侧数字为文件行号，+ 表示续行。完整场景和其余依赖见压缩包。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'核心源码    /    对照复现包内的同名文件')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study29    /    '+name)
c.save()
