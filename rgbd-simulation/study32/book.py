from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor as C
from pathlib import Path
from PIL import Image
import json,re
for f,p in [('zh','droid/DroidSansFallbackFull'),('en','dejavu/DejaVuSans'),('mono','dejavu/DejaVuSansMono')]:
 fm.registerFont(TTFont(f,'/usr/share/fonts/truetype/'+p+'.ttf'))
c=Canvas('Study32.pdf',pagesize=(596,842))
c.setTitle('Study32｜面向长期感知失效的安全探索与多源证据驱动自主重定位恢复')
ink='#163143';teal='#006F69';muted='#496578';rust='#AC451D';light='#EBF5F3'
def box(x,y,w,h,color):
 c.setFillColor(C(color));c.rect(x,y,w,h,stroke=0,fill=1)
def put(x,y,s,z=11,col=ink,font='en'):
 c.setFillColor(C(col))
 for t in re.findall(r'[ -~”×π“·]+|[^ -~”×π“·]+',str(s)):
  f=font if ord(t[0])<1024 or t[0] in '“”' else 'zh'
  c.setFont(f,z);c.drawString(x,y,t);x+=fm.stringWidth(t,f,z)
 assert x<=567,(x,s)
def page(n,title,sub):
 global y
 if n>1:c.showPage()
 c.bookmarkPage(str(n));c.addOutlineEntry(title,str(n))
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 32',9,teal);put(489,794,'2026-12-27',9,muted)
 put(42,747,title,21);put(42,718,sub,11,muted)
 box(42,52,512,1,'#C9DBDE');put(42,32,'ROS 2 + Gazebo    /    语义记忆实验手册',9,muted);put(508,32,f'{n:02} / {total:02}',9,teal)
 y=685
def h(s):
 global y
 put(42,y,s,14,teal);y-=24
def p(*ss):
 global y
 for s in ss:
  put(42,y,s,11.1);y-=19.2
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
   if width(a,10)>w-8:print('WIDTH',a,width(a,10),w)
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
 return list(csv.DictReader(open(''+name+'.csv')))
def para(s):
 p(*textwrap.wrap(s,42))
pages=[]
from score import read
import numpy as np
from reportlab.lib.utils import simpleSplit
import hashlib
def width(s,z=11.1,font='en'):
 return sum(fm.stringWidth(t,font if ord(t[0])<1024 or t[0] in '“”' else 'zh',z) for t in re.findall(r'[ -~”×π“·]+|[^ -~”×π“·]+',str(s)))
def flow(s):
 lines=[];line=''
 for a in re.findall(r"[A-Za-z0-9_.()+/%=<>-]+|.",s):
  if width(line+a)>501 and a not in '。，、）》」“”！？”':
   lines.append(line);line=''
  line+=a
 if line:lines.append(line)
 p(*lines)
def caption(s):
 global y
 put(42,y,s,9.35,muted);y-=24
def strip(keys):
 global y
 for j,(k,label) in enumerate(keys):
  x=42+j*174;c.drawImage('raw/'+k+'.png',x,y-117,164,123)
  put(x,y-134,label,9.2,muted)
 y-=161
def fig(n,w=482):
 pic(next(Path('figures').glob(f'{n:02}_*.png')),w)
def source(name):
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 return lines
for files in [['belief.py'],['task.py','crosscheck.py'],['execute.py'],['bounds.py','batch.sh','env.sh'],
              ['score.py'],['world.py'],['base.py'],['car.py']]:
 lines=[]
 for name in files:
  if len(files)>1:lines.append(('','--- '+name+' ---'))
  lines.extend(source(name))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append(('  /  '.join(files),lines[j:j+step]))
total=15+len(pages)
S={(a['cohort'],a['mode']):a for a in rows('summary')}
T=rows('trials')
def get(k,m):return S[str(k),m]
def num(r,k,z=2):return format(float(r[k]),f'.{z}f') if r[k] else '-'
def result(k,m,name):
 r=get(k,m)
 return '|'.join([name,*[r[a] for a in ('recovered','wrong','refused','success')],num(r,'explore_s')])
def res_table(conditions):
 tab(['条件与程序模式|恢复|错收|拒绝|寻物成功|决策秒']+[result(*x) for x in conditions],
    [205,52,52,52,81,70])

page(1,'长期感知失效后，机器人怎样找回位置？','面向长期感知失效的安全探索与多源证据驱动自主重定位恢复    /    大创实验与论文复现手册')
h('先想一个问题')
flow('小车知道自己在走廊的一端，却分不清是哪一端。彩色地标暂时不能用于定位，门后有一截短墙。它应该原地转、向前试探，还是先停下？我们把这三个选择放进同一个仿真环境。')
strip([('0/active/view0','01    起点，两个位置都有可能'),('0/active/view2','02    换位，门洞证据累积'),('0/active/arrival','03    到达，检查高红柱')])
h('读完之后，你可以独立回答三个问题')
tab(['问题|本次观察|去哪里复现','多走一步值得吗？|与固定小步相比，快 4.66 秒，多走 0.49 米。|第 5 至 7 页',
     '重复观察能纠错吗？|单次错票可以纠正，过期地图会让错票重复。|第 8 至 10 页',
     '停车等于静止吗？|一轮零速指令复测中，车体仍偏移约 6 厘米。|第 3、11 页'],[125,280,107])
flow('本册记录 300 轮 ROS 2 与 Gazebo 在线仿真，另有 2 轮带指令日志的诊断复跑。所有数字均来自保存的记录。研究对象是已知走廊内的两候选恢复，未进行实车或任意场景的验证。')
flow('第一次学习建议先看第 2 页的地图，再照第 12 页回放一个样本。第 13 页讲在线复跑，第 14 至 15 页讲论文写法与局限，第 16 页起提供带行号的核心源码。')
end('本册的“失效”指定位算法失去部分有效观测。避障通道始终保留全周激光。')

page(2,'从两张相似的地图位置开始','01    /    任务设置    ·    请先在图中找到门后的橙色短墙和右侧的灰色叉号')
fig(1,480)
caption('图 1    第 0 号起点的真值轨迹。绿线为探索，蓝虚线为寻物，右侧叉号是另一个候选。')
h('先定位，再读取寻物目标的位置')
flow('沿用 Study28 优化后的对象地图与 Study31 的双候选思路。已知走廊几何和端部朝向范围，A 的局部位姿写成 (x, y, a)，B 为 (10-x, -y, a+π)，角度绕回正负 π。两端先验权重各为 0.5。')
flow('两侧门洞按 180 度对称，只有一端多一截 0.48 × 0.13 米的短墙。起点隔着门垛看不清，平移后部分激光束可穿过门洞。高红柱是寻物目标，低红柱、绿柱和蓝柱是可复核的参照物。')
h('哪些信息进入控制器')
flow('轮编码器预测位移，激光拟合后墙与侧墙。只有指定对照组输入 RGB-D 地标检测。定位模块先移除高红柱，多数模式连其余语义标签也屏蔽。接受位姿后，才用高红柱坐标生成路线。')
flow('仿真真值只用于记录与事后计分。近端直达，远端经两个预设走廊点，并沿途重拟合墙面。路径检查不通过就停车。这里没有通用全局规划器。')
end('练习    把 A 的 (0.2, -0.1, 0) 代入公式，B 为 (9.8, 0.1, π)，朝向相反。')

page(3,'感知受限一分钟，小车做了什么？','02    /    持续故障    ·    prolonged，第二批 12 个起点，时间均为仿真秒')
h('故障从哪一层注入')
flow('常规失效组在整个定位阶段屏蔽语义身份。持续故障组再把定位输入裁到前方 180 度，保留独立的全周避障输入。每隔约 2 秒发布一次零速度并复测。满 60 秒后实验脚本恢复全视场，定位控制器再自主选点。')
tab(['复测次数|平均等待|恢复视场后用时|开始至恢复|正确恢复|寻物成功',
     '每轮 29 次|61.11 秒|10.79 秒|71.90 秒|12 / 12|12 / 12'],[86,84,111,90,72,69])
fig(2,475)
caption('图 2    第 18 号原始轨迹与带指令记录的复跑几乎重合。纵轴为相对等待起点的位移。')
h('一条需要保留的告警')
flow('12 轮里有 1 轮超过事后设置的 10 毫米静止检查线。第 18 号最大偏移 59.85 毫米，首个正式视角的轮式位移估计仅约 2.53 毫米。另 11 轮各自的最大偏移均小于 0.43 毫米。')
flow('对第 18、19 号各复跑一次，等待期均记录 29 条零速度指令，最大位移分别为 59.85 和 0.24 毫米。结果与被动滑移相容，现有日志不足以确定接触求解器或轮地摩擦的具体成因。')
end('边界    传感器恢复由仿真脚本定时触发。机器人自主完成的是恢复后的重新定位与寻物。')

page(4,'从编码器和激光得到两种位姿解释','03    /    读代码    ·    task.py 的 advance 与 belief.py 的 track、rays、measure')
h('第一步    用轮子预测局部位姿')
flow('左右轮转角乘 0.1 米得到弧长。平均弧长是前进量，两轮弧长之差除以轮距 0.43 米得到转角。先把编码器增量转回上一时刻车体系，再按上次墙面拟合的朝向投回地图。')
code('delta = rot(old[2]).T @ (new[:2] - old[:2])\nxy = pred[:2] + rot(pred[2]) @ delta\nyaw = wrap(pred[2] + new[2] - old[2])')
h('第二步    用可见墙面消除局部误差')
flow('track 从点云局部线段提取方向，用四倍角均值处理水平、垂直墙面的等价方向。接着按 0.52、0.10 米两档带宽选墙点，用 soft_l1 损失拟合。后墙与侧墙各至少 6 点，最终残差中位数不超过 0.04 米。')
flow('前向视场通常缺后墙。返回 None 时停止探索或按持续故障协议等待。这个条件由当前拟合器决定，不能从中推出所有前向定位算法都必然失败。')
h('第三步    只给能区分两端的激光束投票')
code('valid = (abs(a-b) > .24) & (np.minimum(a,b) < 4.5)\nsupport = [int(np.sum(valid & (abs(r-h) < .085)))\n           for h in (a,b)]')
flow('a、b 是两候选的预测量程，r 是实测值，单位均为米。支持票差乘角分辨率得到角跨度。最高票少于 3 或跨度不足 1.4 度时弃权，达到 5 度后强度封顶为 1，正负号表示支持哪一端。')
flow('视觉分支要求至少两个有效参照物。对每个候选，把相机点投到地图，取最差的地标误差。较优候选的最差误差小于 0.17 米才投票。')
end('自检    两端预测量程相同，即使实测非常准，也没有区分这两个候选的证据。')

page(5,'下一步往哪走，什么时候必须停？','04    /    主动决策    ·    belief.py 第 95 行起，execute.py 第 19 行起')
h('先排除不可行的动作')
flow('在局部地图里采样 7 个航向和 4 个步长，共 28 个候选。步长为 0.40、0.78、1.12、1.47 米。最多观察 6 次，命令平移总预算 2.85 米。禁止落到距已访问点 0.28 米以内的位置。')
flow('给定车体坐标中的终点向量 v，把每个激光点 X 投影到运动线段。参数限制到 0 至 1，便可同时照顾线段中间和两端。最小距离小于 0.52 米就排除该候选。')
code('t = np.clip(X @ v / max(v @ v, 1e-9), 0, 1)\nfree = np.min(np.linalg.norm(X - t[:,None]*v, axis=1))')
h('再估计这次移动能消除多少歧义')
flow('在每个终点按 1 度间隔模拟两组量程，统计预测差异足够大的方向数 C。令 a = 0.5 + 0.4 min(C/9, 1)，充当简化二元传感器的判对率。该映射是人为设置的近似，未经实测标定。')
code('H(p) = -p log2(p) - (1-p) log2(1-p)\nI = H(q*a + (1-q)*(1-a)) - H(a)\nscore = I - 0.075*length - 0.025*abs(turn) + 0.004*min(free,1)')
flow('q 是 A 的当前权重。两端各半且 C 至少为 9 时，I 约 0.531 比特。优先选择得分最高的动作。若其增益低于 0.008 比特、路径不通或预算耗尽，保持未确认状态并停车。')
h('最后还要在执行过程中重新检查')
flow('转向后重新读取点云，前方线段净距小于 0.43 米就停止。发速度前检查扫描是否超过 0.40 秒、有效点是否少于 100，以及前方按速度延伸的制动区内是否有距离小于 0.38 米的点。')
end('注意    0.52、0.43、0.38 米均按车体中心线计算。第 11 页的净距已另减机器人包络半径。')

page(6,'主动选点的收益来自哪里？','05    /    主对照    ·    每种策略对应 24 个相同起点，均屏蔽定位用语义身份')
h('四种策略使用相同的位姿门限与安全检查')
labels=[('turn','原地转向'),('fixed','固定小步'),('active','主动选点'),('stride','固定大步')]
rr=['策略|恢复|错收|寻物成功|视角数|决策秒|探索米|全程秒']
for m,name in labels:
 r=get('both',m)
 rr.append('|'.join([name,r['recovered'],r['wrong'],r['success']]+[num(r,k) for k in ['views','explore_s','explore_m','total_s']]))
tab(rr,[89,47,46,77,61,63,59,70])
fig(4,486)
caption('图 3    灰细线连接同一起点，深色线连接组均值。左图为决策耗时，右图为探索平移路程。')
flow('原地转向最多观察 6 次，24 轮均未确认位置。全周激光原地旋转难以改变门垛的遮挡。表中的 17.17 秒是等到终止的时间，不能计成恢复耗时。平移中的三种策略都完成了 24 次寻物。')
flow('主动组 24 轮中有 18 轮选择沿局部纵轴先走 1.47 米，再走 0.40 米，另 6 轮改了方向。因此追加固定大步对照，优先沿纵轴复用这两个步长。它的平均决策耗时还少了 0.71 秒。')
end('论文结论    本场景支持“换位有用”。现有结果不足以证明信息增益选点比固定大步更快。')

page(7,'怎样做配对统计，避免把重复当成新场景？','06    /    实验设计    ·    score.py 生成 paired.csv，diagnostics.py 生成 six_geometry.csv')
h('300 轮的组成')
flow('第一批包含 0 至 11 号起点，每个起点运行 15 种模式。第二批包含 12 至 23 号起点，每个运行 10 种模式。合计 180 + 120 轮。程序每轮重新启动 Gazebo，开发调试和两轮停车诊断单列。')
flow('地图编号为 i 对 12 取余。同一地图用两个起点扰动，随机种子为 3200+i。A 端初始 x、y 和偏航分别在 [-0.24, 0.23] 米、[-0.25, 0.25] 米和正负 0.31 弧度内抽样，B 端使用对称变换。每批各有 6 个 A 端和 6 个 B 端。')
h('先逐起点相减，再把同一张地图的差值平均')
code('diff = np.array([x[k]-y[k] for x,y in zip(g,h)])\nby_map = diff.reshape(-1,12).mean(0)\nmeans = rng.choice(by_map, (10000,12)).mean(1)\nlo, hi = np.percentile(means, [2.5,97.5])')
tab(['主动组减对照|平均差|95% 配对区间|正 / 负地图|符号检验 p',
     '决策秒，减小步|-4.657|[-5.875, -3.431]|0 / 12|0.00049',
     '探索米，减小步|+0.489|[+0.388, +0.588]|12 / 0|0.00049',
     '决策秒，减大步|+0.711|[+0.353, +1.202]|11 / 1|0.00635'],[122,70,121,99,100])
flow('按地图有放回重抽 10,000 次，报告百分位区间。双侧符号检验忽略零差值，未做多重比较校正。12 张对象地图只有 6 种门墙几何，再按几何合并，时间差的区间分别为 [-5.71, -3.53] 和 [0.34, 1.14] 秒。')
flow('固定大步是看到轨迹后才追加的对照，属于探索性分析。仿真时钟包含调度和等待时间，策略分批运行。差值可受批次影响，不能解释为 CPU 加速。')
end('统计单位    同一回合的多个视角高度相关。929 个视角不能当作 929 个独立样本。')

page(8,'一次看错和连续看错，为什么结果不同？','07    /    时序消融    ·    样本 0 位于 A 端，曲线越靠上越支持正确位置')
fig(3,478)
caption('图 4    曲线在作出决策时终止。上下虚线是 0.97 和 0.03。蓝线和橙线的第一个错票重合。')
h('拿出计算器，手算两次更新')
code('L = 0.94*log(q/(1-q)) + 2.2*structure + 2.2*vision\nq = 1 / (1 + exp(-clip(L, -8, 8)))')
flow('从 q=0.5 出发。第 0 帧两端各 0 票。第 1 帧为 19 比 0，激光强度为 1，得到 q=0.9002，未到 0.97。第 2 帧为 21 比 0，得到 q=0.9862，确认 A。q 是滤波权重，不能直接解释成实测正确率。')
flow('pulse 只翻转第一次绝对强度大于 0.8 的结构票，保留原始激光。权重依次为 0.500、0.100、0.533、0.911、0.988。单帧策略清空历史，并把门限降到 0.88，因而在第一次强错票时就错收。')
tab(['离线重放 12 条错票轨迹|正确|错误|截至记录末尾未决',
     '无历史，门限 0.88|0|12|0','有历史，门限 0.88|0|12|0',
     '无历史，门限 0.97|0|0|12','有历史，门限 0.97|12|0|0'],[203,76,76,157])
end('只替换停止规则，沿用已记录轨迹。单帧强度上限使 0.97 无法单靠一次结构票达到。')

page(9,'门后短墙搬走了，怎么发现地图过期？','08    /    追加实验    ·    第 12 号起点，读取 repair 的索引为 2 的第 3 个视角')
h('把暂定位置交给另一类几何证据复核')
flow('将短墙移到对称端，先验地图保持不变。短墙投票连续支持 B，A 的权重降到 0.0138。若立即放行，位置就会错到走廊另一端。此时先检查没有用于门洞预测的绿柱、蓝柱和低红柱。')
fig(5,485)
caption('图 5    同一帧点云分别投到两个候选地图位姿。圆为地图里的柱体轮廓，数字为落在轮廓带内的点数。')
code('pts = X @ rot(z[2]).T + z[:2]\nr = np.linalg.norm(pts - M[k], axis=1)\nhits = int(np.sum(abs(r - .17) < .055))')
flow('半径为 0.17 米，容差为 0.055 米。单柱至少命中 4 点才算支持。若连续两帧中同一候选均获至少两柱支持，另一候选每帧都没有达标柱，就选前者。证据不完整时拒绝。')
flow('第 1 帧 A 命中 [14, 13, 20]，第 2 帧为 [15, 14, 22]，B 两帧均为零。程序把暂定位置 (8.005, 0.174) 切换到 (1.995, -0.174) 米，最终在距高红柱 1.104 米处完成复核。')
end('证据边界    门洞与柱体使用同一台雷达，几何对象不同，但观测误差和地图错误可能相关。')

page(10,'看全量结果，哪些条件下应该拒绝？','09    /    压力测试    ·    每行 12 轮。恢复、错收和拒绝互斥，寻物成功单独判定。')
res_table([(1,'normal','正常语义 normal'),(1,'bias','语义坐标偏移 bias'),
 (1,'late','语义延后 late'),(1,'sparse','定位点云四取一 sparse'),(1,'front','仅前向视场 front'),
 (1,'symmetric','移除短墙 symmetric'),(1,'blocked','前方加障碍 blocked'),
 (1,'instant','单帧判定 instant'),(1,'pulse','一次错票 pulse'),
 (1,'pulse_single','错票加单帧 pulse_single'),(1,'alias','短墙过期，第一批 alias'),
 (2,'alias','短墙过期，第二批 alias'),(2,'audit','正确地图加复核 audit'),
 (2,'repair','过期地图加复核 repair'),(2,'missing','过期且参照柱消失 missing'),
 (2,'common','短墙和参照柱都换端 common')])
flow('bias 给参照物施加长度 0.75 米的系统偏移，所有视觉票被门限排除。late 在前两个视角屏蔽视觉，第 3 个视角允许使用。normal 先转向 0.20 弧度，定位正确后有 3 轮因路径保护停车。')
flow('第二批短墙过期时，复核将错误接受从 12 次降至 0 次。移除参照柱后全部拒绝。若三根参照柱也移到对称位置，复核仍错收 12 次，平均位置误差 6.52 米。')
end('第 6 页的四种策略各 24 轮，加本页 192 轮与第 3 页 12 轮，共 300 轮，无重复计数。')

page(11,'安全探索应当怎样评价？','10    /    两道检查    ·    动作下发前检查点云，运行结束后沿真值轨迹独立核算')
fig(6,435)
caption('图 6    前方有圆柱障碍时的实测扫描。橙色虚线为忽略障碍后的候选方向，绿箭头为实际首步。')
h('为什么有的起点绕行，有的起点停下')
flow('在 blocked 中，距端部名义原点 0.96 米处加入一个半径 0.22 米的障碍。第 0 号先转到局部航向 1.36 弧度，再走 0.40 米。第 1 号没有找到满足增益和安全条件的动作，于是停止。12 轮中 2 轮完成寻物，10 轮拒绝。')
flow('离线将选点器的障碍点替换为一个远点，再把候选放回实测扫描检查。这同时移除了净距偏好。12 条首步均低于 0.52 米门限。没有在线执行这些动作，不能把结果说成避免了 12 次碰撞。')
h('沿整条轨迹量车体离障碍还有多远')
flow('对每个真值采样点计算到边墙、门垛矩形和圆柱表面的最小距离，再减掉 0.31 米车体包络半径。记录所有采样值的最小值，单位为米。真值插件按 50 Hz 输出。')
tab(['数据范围|最小净距|记录位置','探索及拒绝阶段|0.242 米|第 10 号 blocked','完整任务，包括错收后的运动|0.097 米|第 4 号 pulse_single'],[222,107,183])
flow('300 轮共 9 次因转向后的路径检查而停车。采样净距均为正，只支持本次几何模型和采样时刻下的结论。未接入接触传感器，也未覆盖扫描间突然出现的行人。')
end('请区分    避障仍在工作、定位已恢复、目标已找到，这三个判断需要不同的证据。')

page(12,'跟着做一遍，不启动仿真也能学','11    /    离线复现    ·    解压复现包，在含 README.md 的目录打开终端')
h('练习一    找出机器人第一次决定继续走的原因')
code('python3 inspect_run.py 0 active\npython3 inspect_run.py 0 pulse\npython3 inspect_run.py 12 repair')
flow('先看第一条命令的 view1。rays 是能区分两端的有效票，votes 是归一化后的结构票和视觉票，q(A) 是 A 的权重，next 是下一步在局部地图里的航向和步长。')
tab(['第 0 号 active|有效票 A / B|q(A)|下一步',
     'view0|0 / 0|0.5000|朝 0 弧度走 1.47 米',
     'view1|19 / 0|0.9002|再走 0.40 米',
     'view2|21 / 0|0.9862|确认 A 后寻物'],[123,110,74,205])
flow('第二条命令保留有意注入的错误。把 view1 的有效票数与实际投票方向对照，解释为何出现相反符号。第三条命令再看 proposal 和 pose，检查 x 坐标是否由约 8 米切换到约 2 米。')
h('练习二    从原始记录重新算一次平均值')
code("import csv\nr = list(csv.DictReader(open('trials.csv')))\nx = [float(a['explore_s']) for a in r if a['mode']=='active']\nprint(len(x), round(sum(x)/len(x), 3))")
flow('把上面的四行放进 Python 解释器，预期得到 24 和 11.555。再把 active 换为 fixed，结果为 24 和 16.212。两者相减就能复核第 7 页的时间差。')
flow('运行 bash replay.sh 会重算控制决策、统计、诊断与图片。原始包中会出现第 18 号 HOLD ALERT。它是保留的静止偏移告警。若出现 Traceback，先看报错标记的轮次和文件。')
end('离线回放使用已保存的激光点、视觉检测与里程计快照，无法从 PNG 重新推算缺失的深度流。')

page(13,'亲自启动 Gazebo，跑一轮再跑整组','12    /    在线复现    ·    Ubuntu 22.04.5，ROS 2 Humble，Gazebo Classic 11.10.2')
h('单轮    先确认显示、插件与 Python 环境可用')
flow('使用已安装 gazebo_ros_pkgs、cv_bridge、message_filters、OpenCV、NumPy 和 SciPy 的 ROS 环境。需要可用的 X 显示。使用空闲 ROS 域，输出目录使用新名字，避免同名轮次冲突。')
code('source env.sh\nROS_DOMAIN_ID=79 /usr/bin/python3 execute.py 0 active demo\npython3 inspect_run.py 0 active --root demo')
flow('查看 demo/0/active 下的 view0.png、view2.png 和 arrival.png。若运行后出现 path_guard，表示路径检查要求停车，不能据此认定重定位错误。先看 recovered，再看 success。')
h('全量    保留原始数据，在新目录复跑')
code('mkdir repeat\ncp -r *.py *.sh maps corridor.world repeat/\ncd repeat\nbash run.sh && bash stress.sh && bash additional.sh\nbash follow.sh && bash controls.sh\nbash probe.sh\nbash replay.sh')
flow('前五个批次共 300 轮，每批最多并行启动六个独立仿真进程。probe.sh 另跑两轮。已存在 run.json 的主实验会自动跳过。若中断，请先移走只有残缺数据的那一个目录，然后重启相应批次。')
tab(['输出|学习时看什么','run.json、scan*.npy|视角、里程计、激光、投票和动作','truth.csv、trials.csv|真值时间与位姿，每轮恢复与终点结果','summary.csv、paired.csv|各组分母、成功计数、配对差值与区间','prefix.csv、guard.csv、stationary.csv|停止规则消融、首步排查、等待位移'],[242,270])
end('新跑的数据可能有变化。新目录只重建数据表与图片，保留原版教材作为对照。')

page(14,'写进论文之前，锁定分母和失败定义','13    /    论文实验段落示例    ·    按复现包中的结果撰写，保留追加对照的时间顺序')
h('建议在方法部分先给出三个判定')
flow('每轮从开始定位到接受位姿或拒绝为决策阶段。接受时，以最新一条仿真真值为参照，平面误差不超过 0.15 米且偏航误差不超过 5 度计为正确恢复。其余已接受位姿计为错误接受。未接受统一计为拒绝。')
flow('恢复率和错收率均以该条件全部轮次为分母。条件错误率只用已接受轮次做分母，全拒绝时无定义。平均恢复时间只对正确恢复计算。表中的决策时间包含拒绝时长，避免只展示成功轨迹。')
flow('寻物成功要求控制器完成路线、终点车体中心到目标中心距离为 0.8 至 1.3 米，且末帧 RGB-D 检测出高红柱。该判定独立于位姿标签。控制器到达错误地点也可能打印 arrived。')
h('可据此改写的结果段')
flow('在端部几何相似且禁用语义定位输入的仿真走廊中，原地转向策略在 24 个配对起点均未消除歧义。主动选点和固定小步均完成 24 次正确恢复及寻物。与固定小步相比，主动选点将平均决策时间由 16.21 秒缩短至 11.56 秒，同时使平均探索路程增加 0.49 米。追加的固定大步对照用时为 10.84 秒，提示步长与观测次数是解释耗时差异时需要控制的因素。')
flow('短墙先验失效后，连续结构观测在第二批 12 轮中均指向错误端部。加入两视角柱体复核后，12 轮均切换至正确位姿并完成寻物。移除参照柱时系统全部拒绝，而短墙与参照柱共同换端时系统再次全部错收。结果表明，在本实验构造的故障条件下，复核的有效性依赖参照物与地图的一致性。')
h('答辩时最容易追问的一点')
flow('为什么 12 次全对仍不能说可靠率是 100%？样本只覆盖有限几何和起点，系统也会在共同变化时失效。应同时报告分母、配对设计、拒绝行为和失败案例。')
end('建议将本研究定位为语义地图寻物中的恢复与拒绝实验。这里没有测试完整视觉 SLAM 建图精度。')

page(15,'这组结果能支持怎样的科研主张？','14    /    大创与论文衔接    ·    区分直接证据、机制解释与待做的外部验证')
h('对应大创的三个可演示环节')
tab(['演示内容|建议打开的样本|可现场核对的现象',
     '证据不足时停下|1 blocked|首个视角没有安全且有用的动作',
     '受到一次错误干扰|0 pulse|权重先降到 0.100，再回到 0.988',
     '过期地图与交叉复核|12 alias / repair|对比暂定位姿、校正位姿和终点',
     '共同变化的失败边界|12 common|两类证据同时支持错误端部'],[134,128,250])
flow('这套仿真增加了激光与轮式里程计，可用于验证可信对象地图的使用条件。若项目目标为单台 RGB-D 相机，需要在同一故障矩阵下另测深度几何和视觉里程计。不要把激光辅助结果写成单相机实测。')
h('适合继续检验的三个假设')
flow('第一，换到未参与设计的走廊、非轴对齐房间和不同门宽，固定大步还会占优吗？应先冻结策略，再按建筑分组留出测试集。第二，在传感器何时恢复未知时，能否用实际可观测性替代定时解除故障？第三，若所有静态参考一起变化，能否从另一会话或不同物理来源验证地图版本？')
flow('本轮未模拟相机驱动完全断流。snap 仍等待同步图像，故障注入作用于定位使用的观测。系统也未验证行人突然穿行、真实制动距离、数小时运行、地图自动重建或真机部署。')
h('方法背景    点击蓝绿色标题打开原始论文页面')
def link(s,url):
 global y
 put(42,y,s,10,teal)
 c.linkURL(url,(42,y-3,42+width(s,10),y+12),relative=0,thickness=0);y-=18
link('[1]  Fox, Burgard & Thrun. Active Markov Localization for Mobile Robots.', 'https://www.cs.cmu.edu/~dfox/abstracts/active-ras-special.abstract.html')
caption('Robotics and Autonomous Systems, 25, 195-207, 1998.    主动选择运动与观测方向。')
link('[2]  Jensfelt & Kristensen. Active Global Localisation for a Mobile Robot Using', 'https://www.csc.kth.se/~patric/publications/ijcai99.html')
link('      Multiple Hypothesis Tracking. IJCAI, 1999.', 'https://www.csc.kth.se/~patric/publications/ijcai99.html')
flow('上述工作为主动定位与多假设跟踪提供研究背景。本册的二候选权重、增益近似和阈值均为本实验的实现选择。')
end('附录阅读顺序    先看 execute.py 中的 mission，遇到函数名再回查 belief.py 和 task.py。')

for n,(name,lines) in enumerate(pages,16):
 page(n,name,'核心源码    /    左侧为原文件行号，+ 表示上一行的续行。可执行版本见复现包。')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study32    /    '+name)
c.save()
