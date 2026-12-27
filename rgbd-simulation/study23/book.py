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
c=Canvas('Study23.pdf',pagesize=(596,842))
c.setTitle('Study23｜联合开关与全局位姿图')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 23',9,teal);put(489,794,'2026-12-26',9,muted)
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
import csv,textwrap
def rows(name):
 return list(csv.DictReader(open('results/'+name+'.csv')))
def para(s):
 p(*textwrap.wrap(s,42))
def strip(keys):
 global y
 for i,key in enumerate(keys):
  c.drawImage('raw/'+key+'/final.png',42+i*172,y-120,168,126)
 y-=145
def bars(data):
 global y
 for label,v in data:
  put(42,y,label,10);box(170,y-2,300,11,light);box(170,y-2,300*v,11,teal)
  put(483,y,f'{v:.1%}',10);y-=24
 y-=12
pages=[]
for name in ["solver.py","multi.py","extended.py","front.py","tum.py","report.py","sensitivity.py","verify.py","collect.py","run.sh","replay.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
total=9+len(pages)
def get(scene,m,key='ate',file='multi'):
 return float(next(r[key] for r in rows('summary') if r['file']==file and r['scene']==scene and r['mode']==m))
def trajectories():
 global y
 for j,name in enumerate(['plain','joint']):
  d=np.load('results/'+name+'.npz');x=42+260*j
  put(x,y,['普通最小二乘','联合开关'][j],11,teal)
  box(x,y-160,251,147,'#F2F6F7')
  for z,col in [(d['gt'],muted),(d['p'][:,:2],rust)]:
   c.setStrokeColor(C(col));c.setLineWidth(.8)
   for part in np.split(z,4):
    for a,b in zip(part,part[1:]):
     c.line(x+55+a[0]*158,y-89+a[1]*158,x+55+b[0]*158,y-89+b[1]*158)
 y-=184
page(1,'错误闭环能自己降低权重吗？','Study23    /    基于联合开关变量与全局位姿图优化的长期鲁棒语义 SLAM')
trajectories()
p('同一张图注入 5 条随机方向的错误闭环。灰线为参考轨迹，橙线为估计结果。')
h('先记住两件事')
para('第一，开关是未知数。求解器在移动机器人位姿和地标位置的同时，也能减小可疑闭环的影响。第二，开关只能衡量一致性。轨迹本身偏差很大时，能帮助纠错的约束也可能被压低。')
tab(['实验层次|输入|问题','仿真主实验|12 次 Gazebo 启动|多条错边会怎样影响地图','重复会话|每张图 204 个位姿|图扩大后结果怎样','公开序列|TUM RGB-D 的 3 条轨迹|方法能否迁移到真实观测'],[125,181,196])
para('第 2 至 4 页学习建图与求解，第 5 至 8 页核对实测结果，第 9 页亲手复算。第 10 页起附带行号的源码。')
end('研究范围为离线后端。仿真评估语义地标，公开数据组仅评估轨迹，二者使用不同观测。')
page(2,'把四次启动接成一张图','先读 collect.py 和 multi.py 的 build。每个布局独立建图，不跨房间混合坐标。')
strip(['m0r0/0','m0r1/2','m0r3/16'])
p('左到右为同一房间的不同会话。三个红箱中，取中间红箱作为共享静态地标。')
h('从原始观测数出图的规模')
para('每个布局有四次启动，每次 17 个关键帧，四轮往返。单图含 68 个位姿和一个共享箱心。每次会话有 16 段相对运动，每段各提供一条轮式边和一条激光边。')
tab(['连接类型|每张图数量|获得方式','相邻运动|128|轮编码器与激光配准','会话起点衔接|3|相邻会话首帧扫描匹配','会话内闭环|16|每四段返回后匹配该轮起点','跨会话闭环|9|后三次各取三帧匹配首次起点'],[146,117,239])
para('相邻会话首帧连接始终保留。其余 25 条闭环分别分配开关。仿真回访时刻由实验脚本指定，地标身份由已知左右顺序确定。机器人平面运动嵌入三维位姿求解。')
end('真值只用于评分。图内共享一个静态箱心，未验证箱子跨会话交换位置或运动时的身份管理。')
page(3,'从一条残差看懂联合开关','阅读 solver.py 的 solve 和 evaluate。位置单位米，旋转向量单位弧度。')
h('01    优化变量')
para('固定首个位姿以消除整图平移和旋转自由度。其余每个节点有三维平移和旋转增量，地标 L 有三个坐标。每条候选闭环有一个介于 0 和 1 之间的标量 s。')
code('r_t = R_i.T @ (p_j - p_i) - z_t\nr_R = Log(Z_R.T @ R_i.T @ R_j)\nr_L = (p_i + R_i @ local_box - L) / 0.04')
para('将平移和旋转分别除以观测尺度，合并为六维误差 r。开关只作用于候选闭环。相邻运动边、首帧衔接及箱心观测始终参与优化。')
h('02    在保留约束和抑制约束之间取舍')
code('q = r.T @ r\nloop_cost = s**2 * q + lambda_ * (1 - s)**2\ns_conditional = lambda_ / (lambda_ + q)')
para('最后一行是固定其他变量时的解析解。默认先验强度为 9。若 q 为 1，s 为 0.9；若 q 为 81，s 为 0.1。先验避免所有开关一起关闭。实际代码在同一线性系统求位姿、地标与开关的增量。')
para('开关乘的是残差，所以目标函数中的系数是 s 的平方。报告用 s 小于 0.5 统计强降权，解算时仍连续保留它的贡献。')
end('与 Study22 的区别    /    此处 s 会随位姿更新反复调整，前一阶段在求解前就确定了权重。')
page(4,'稀疏求解器到底做了什么？','从 solver.py 里的 add、spsolve 和 evaluate 三处开始阅读。')
h('01    每条观测只连接少数变量')
para('运动边只连接两个位姿。带开关的闭环多一列，地标观测连接一个位姿和一个箱心。代码按块填写稀疏雅可比矩阵，把固定节点对应列去掉。')
code('J_pose = s * J_raw\nJ_switch = r\nstep = solve(J.T @ J + 1e-6 * I, -J.T @ residual)')
para('这里是简写。程序对平移做加法，对旋转右乘指数映射，对开关截断到 0 至 1。若代价增加，就逐次减半步长。最多 240 轮。')
h('02    对照方法共享观测和初始化')
tab(['方法|处理闭环的方式','普通最小二乘|所有闭环完整参与','Huber|标准化残差范数超过 3 后降低影响','DCS|动态协方差缩放，残差乘 min(1, 18/(9+q))','联合开关|求解位姿、共享地标和所有闭环开关','局部更新|旧位姿冻结，仍允许共享地标和开关变化'],[139,368])
para('verify.py 用一个含三维错误闭环的五节点小图，与 SciPy 独立有限差分求解比较。两组结果最大分量差低于 0.0001。这个检查不保证所有非线性问题都能找到全局最优。')
end('全局指一次考虑全部历史位姿。局部更新仍构建旧约束，不能直接等同于增量式因子图求解器。')
page(5,'五条错误闭环叠加后，谁更稳定？','仿真组    /    以首帧固定的平移均方根误差评分，单位为毫米，越小越好。')
modes=['plain','huber','dcs','no_sem','local','joint']
labels=['普通最小二乘','Huber','DCS','联合去语义','局部联合','全局联合']
tab(['方法|无注入|单条|随机五条|同向五条|弱偏移五条']+
 [label+'|'+'|'.join(f'{get(s,m)*1000:.2f}' for s in ['clean','one','random','coherent','weak']) for label,m in zip(labels,modes)],[115,68,66,83,84,92])
para('单条、随机五条和同向五条的平移偏移均为 40 厘米。弱偏移为同向 8 厘米。无注入平均三张图，其他列各 30 次随机试验。相同种子使用相同的闭环索引与方向。')
h('值得写进实验分析的差异')
para('随机五条组，DCS 与全局联合的误差都约为 4.91 毫米。差异只有约 0.005 毫米。弱偏移组，全局联合为 13.36 毫米，DCS 为 25.39 毫米。150 条弱偏移边中，两者分别有 120 和 13 条残差乘数低于 0.5。')
para('弱偏移下，配对的 30 次注入中联合组均优于 DCS，平均差为 12.03 毫米。随机五条组只在 12 次中领先。仅有三张底图，随机扰动复用了观测，不能将种子数量当作独立场景数。')
end('结果文件    /    multi.csv 为逐次记录，summary.csv 为汇总，paired.csv 的检验只描述注入重复。')
page(6,'轨迹、地标和计算时间要分开评价','读 results/summary.csv 的 ate、box 和 scatter 三列。')
h('共享语义地标带来了什么')
para('把红箱观测用各自的优化位姿投影到地图，求投影均值距真值的误差，再算各次投影相对均值的均方根离散度。离散度小表示位置彼此一致，仍可能整体偏移。')
tab(['随机五条组|轨迹误差|箱心误差|投影离散度']+
 [label+'|'+'|'.join(f'{get("random",m,k)*1000:.2f} mm' for k in ['ate','box','scatter']) for label,m in zip(['去掉语义约束','加入共享箱心'],['no_sem','joint'])],[151,116,115,126])
para('移除语义约束后，红箱仍用于评分。加入共享箱心后，轨迹误差变化很小，跨帧投影更集中。弱偏移组的轨迹误差则从 29.58 降至 13.36 毫米。')
h('最后一次会话到来时，旧位姿需要全部重算吗？')
tab(['方式|可更新位姿数|中位时间|平均轨迹误差','只更新新会话|17|5.82 ms|4.63 mm','全局重算|67|9.93 ms|4.53 mm'],[141,122,105,139])
para('前三个会话先做相同的联合优化，再加入第四个会话，交替计时各六次。三张图合计每种方法 18 次。只计后端求解。这里和第 5 页逐会话依次冻结的策略不同。')
para('扩展试验将四个会话循环三次，得到 204 个位姿、81 条候选闭环。随机污染五条边，12 次注入下联合组平均误差 4.71 毫米。重复数据用于检查图规模，不能代表真实长期部署。')
end('时间取决于设备与负载。复算后请用 timing.csv 更新自己的计时记录。')
page(7,'公开 RGB-D 数据怎样接入后端？','TUM RGB-D    /    fr1/xyz、fr3/sitting_xyz、fr3/walking_xyz')
h('01    复用已有轨迹，重新估计候选闭环')
para('取本项目原有 ORB-SLAM3 轨迹，每隔 12 个记录抽取一个位姿。按时间匹配最近真值，间隔小于 20 毫秒才评分。相邻边来自已有轨迹之差，因此基线可能已包含原系统的闭环修正。')
para('在估计轨迹上每三个采样点查询一次历史近邻，排除最近十个点。用彩色图提取 SIFT 特征，做描述子比值筛选，再用深度反投影到三维。随机抽三对点求刚体变换，重复 140 次，至少 12 个内点才保留。')
tab(['序列|抽样位姿|候选闭环|原轨迹 ATE','fr1/xyz|66|18|11.24 mm','sitting_xyz|101|26|9.06 mm','walking_xyz|68|7|367.45 mm'],[155,112,110,125])
h('02    比较轨迹时禁止改变尺度')
para('将估计位置与匹配的真值进行三维刚体对齐，不缩放。计算对齐后的平移均方根误差 ATE。公开组没有共享红箱约束。原始序列用于新增闭环测量，未重新运行 ORB-SLAM3 前端。')
p('数据出处    Sturm 等，A Benchmark for the Evaluation of RGB-D SLAM Systems，','IROS 2012。数据入口与本项目使用的轨迹路径见 README.md。')
end('front.py 可从本地原始序列生成输入。复现包附已提取的位姿和闭环，不含原始图像库。')
page(8,'行人场景中的反例','表内为轨迹 ATE，单位毫米。加扰组每次随机选三条边，各加 35 厘米平移，重复十次。')
def tumval(n,m,noise):
 a=[float(r['ate']) for r in rows('tum') if r['name']==n and r['mode']==m and (int(r['trial'])>=0)==noise]
 return np.mean(a)*1000
tab(['序列与注入条件|普通优化|Huber|DCS|联合开关']+
 [label+(' 加扰' if noise else ' 原始')+'|'+'|'.join(f'{tumval(n,m,noise):.2f}' for m in ['plain','huber','dcs','joint'])
  for n,label in [('fr1','fr1/xyz'),('sitting','sitting'),('walking','walking')] for noise in [False,True]],[154,92,83,87,91])
para('加扰的前两条序列中联合开关误差最低。行人序列上，普通优化在无注入时达到 319.08 毫米，联合开关为 367.31 毫米，接近原始基线。即使压低了人工注入的错误边，也不能保证改善整条轨迹。')
h('为什么要看开关先验')
tab(['先验强度|1|9|25|100|400','低于 0.5 的边数|7|5|3|0|0','行人 ATE / mm|367.50|367.31|364.79|323.07|319.81'],[134,71,77,77,77,73])
para('无人工加扰时，默认强度 9 压低了 7 条中的 5 条。提高强度后，轨迹更靠近普通优化结果。这与过度降权的解释一致，但不能据此判定每条边的因果作用。此处为事后敏感性分析，主实验不改参数。')
end('三条序列都保留。最优方法随场景变化，不宜通过合并平均值掩盖行人组退化。')
page(9,'亲手复现并检查一个开关','在解压根目录打开终端。依赖和原始数据路径见 README.md。')
h('第一步    /    从保存的观测开始')
code('bash replay.sh\ngrep "^multi,weak" results/summary.csv\ngrep "^walking" results/sensitivity.csv')
para('先看 multi.py 如何连边，再到 solver.py 找 switches、raw、lam、spsolve。verify.py 交叉检查小图数值解。公开组由 tum.py 输出，trial 等于负一表示没有人为加扰。')
h('第二步    /    看随机五条组的开关编号')
code("""/usr/bin/python3 - <<'PY'
import numpy as np
a = np.load('results/joint.npz')
print('injected', sorted(a['bad']))
print('suppressed', np.where(a['s'] < .5)[0])
print('weights', np.round(a['s'], 3))
PY""")
para('编号针对候选闭环列表，从零开始。用 edges 最后一列选出闭环行后，再按这些编号查询起止位姿。开关数值接近零时，先检查测量来源，再决定是否需要人工审查。')
h('第三步    /    练习做一个公平对照')
para('在副本中把开关先验从 9 改为 25，仅修改联合方法。保留随机种子，同时报告未注入序列、弱偏移和强偏移。若只在行人序列上选参数，应另留序列验证。')
end('附录数字为源码行号，+ 为排版续行。图像处理与场景继承模块随包提供，正文数字对应本轮运行。')
for n,(name,lines) in enumerate(pages,10):
 page(n,name,'源码附录    /    Study23 后端、数据准备与复算')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study23    /    '+name)
c.save()
