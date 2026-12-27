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
c=Canvas('Study25.pdf',pagesize=(596,842))
c.setTitle('Study25｜六自由度运动与闭环恢复')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 25',9,teal);put(489,794,'2026-12-26',9,muted)
 put(42,747,title,23);put(42,718,sub,11,muted)
 box(42,52,512,1,'#C9DBDE');put(42,32,'TUM + Gazebo    /    语义记忆实验手册',9,muted);put(508,32,f'{n:02} / {total:02}',9,teal)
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
for name in ["experiment.py","boxes.py","calibration.py","solver.py","report.py","replay.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
from report import names,modes,scenes,read,group,mean
total=10+len(pages)
data=read('summary')
def val(n,m,s='native',k='mm'):
 return float(group(data,name=n,mode=m,scene=s)[0][k])
def table(ns,ms,s='native',k='mm'):
 tab(['序列|'+'|'.join(ms)]+[n+'|'+'|'.join(f'{val(n,m,s,k):.2f}' for m in ms) for n in ns],[146]+[366/len(ms)]*len(ms))
half,rpy=names[-2:]
page(1,'同一条闭环，能只相信它的旋转吗？','Study25    /    面向复杂六自由度运动的可观测性评估与自适应闭环约束恢复')
h('先看一个真实失败案例')
para('小车回到走廊时，系统认出了旧地点，但估计的距离错了。若平移和旋转共享一个开关，关掉错误距离的同时也会丢掉方向信息。本实验让两者分别接受复核。')
h('半球运动序列   /   无人工扰动的平移 ATE，毫米，越低越好')
for label,m in [('Study24','study24'),('Study25','proposed'),('无鲁棒核','plain')]:
 v=val(half,m)
 put(42,y,label,11);box(134,y-3,320,13,light);box(134,y-3,v*.96,13,teal if m=='proposed' else muted);put(471,y,f'{v:.2f}');y-=29
y-=12
para('新方案优于旧方案，但普通最小二乘在这条原始轨迹上仍然更准。遇到人为错边时，三者的排序还会改变。阅读时请同时看无扰动结果与故障表。')
h('这本手册怎么用')
tab(['页码|你要回答的问题','02–04|数据如何产生？几何可观测性如何变成开关先验？','05–07|哪些序列改善？哪条边恢复？扰动下结论稳定吗？','08–10|几何消融和红箱子实验能支持什么论文结论？','11 起|按文件行号对照核心源码，运行复现脚本。'],[95,417])
end('实验范围    /    真实 RGB-D 离线后端、合成几何标定、Gazebo 历史记录回放。')
page(2,'把真实运动与人为故障分开','数据协议    /    固定前端输入，所有方法使用相同的轨迹、闭环和随机扰动')
h('01    七条 TUM RGB-D 序列')
tab(['文件名|采样位姿|闭环数|角色']+[f"{n}|{len(d['poses'])}|{len(d['loops'])}|"+('新增测试' if n==rpy else '沿用 Study24') for n in names for d in [np.load('public/'+n+'.npz')]],[172,95,80,165])
para('fr1 对应 freiburg1_xyz，sitting 与 walking 对应 fr3 的 xyz 序列，其余为 fr3 同名序列。新增 walking_rpy 用 ORB-SLAM3 重新跟踪。每隔 12 个估计位姿抽样，关联时间差小于 20 毫秒的最近真值。')
h('02    每条轨迹生成 91 份输入')
para('保留一份原始输入。六种扰动各做 15 次，种子为 25000 至 25014。沿轨迹线性累积 0.60 米平移、25 度局部旋转或同时施加二者。另设三条错误平移边、三条错误旋转边，以及双漂移叠加三条分量交替出错的混合组。')
para('错边偏移为 0.35 米或 20 度。漂移后重建相邻位姿边，因此模拟的是累积里程计偏差。只改初值而保留正确里程计的情形需要另测。')
end('7 条序列 × 91 份输入 × 7 种方法 = 4,459 次评估。独立采集的轨迹数仍为 7。')
page(3,'为什么匹配点很多，方向仍会估错？','几何直觉    /    把一根细杆沿长轴旋转，杆上的点几乎没有移动')
h('亲手做一次几何标定')
para('构造 40 个三维点，长轴标准差固定为 0.4 米，另两轴的标准差都设为下表的宽度。复制点云并加入每轴 1 厘米标准差的高斯噪声。真实变换为单位阵，每档用相同的 60 个种子做配对比较。')
a=read('calibration')
tab(['横向宽度 / 米|最弱特征值 / 平方米|平均旋转误差 / 度']+[f"{w}|{mean(b,'weak'):.6f}|{mean(b,'deg'):.3f}" for w in ['0.005','0.02','0.05','0.1','0.2','0.4'] for b in [group(a,width=w)]],[142,188,182])
h('读 experiment.py 第 20–22 行')
code('X = x - x.mean(0)\nC = X.T @ X / len(x)\ne = np.linalg.eigvalsh(np.trace(C)*np.eye(3) - C)')
para('先去掉质心，让平移不再影响点云的空间分布。绕单位轴 u 微转时，平均平方位移与 u 转置乘以矩阵 trace(C)I−C 再乘 u 成正比。最小特征值对应最难辨认的旋转方向。')
para('这是点对点局部旋转信息的代理量。它按点数归一化，没有给出整张位姿图的秩或完整六维协方差。')
end('练习    /    将横向宽度从 5 毫米增至 20 毫米，观察角度误差为何明显下降。')
page(4,'从几何证据到两个开关','实现    /    experiment.py 第 4–43 行与 solver.py 联读')
h('第一步    用另一组特征检查闭环')
para('SIFT 提供候选，ORB 匹配点剔除人像区域后再做 128 次三点刚体拟合。距离小于 6.5 厘米计为内点。最佳集合须至少有 10 个点且占比达到 30%。两种特征来自同一相机，可能共同出错。')
h('第二步    给两个分量分配先验')
code('g = min(1, e[0] / .04)\nlam_T = 400 if dt < .13 else 2\nlam_R = 2 + 398*g if dr < .07 else 2')
para('dt 是两次估计的平移差，单位米。dr 是相对旋转角，单位弧度。无法复核时两个先验都取 2。0.04 平方米是几何权重饱和门限。400 沿用 Study24 的探索设置，这些均为经验参数。')
h('第三步    与全部位姿一起求解')
code('cost = sT**2 * qT + lam_T * (1-sT)**2\n     + sR**2 * qR + lam_R * (1-sR)**2')
para('q 是标准化残差平方和，闭环平移和旋转尺度分别为 0.025 米与 0.018 弧度。固定姿态时 s = λ / (λ + q)。若 q = 36，λ 从 9 提至 400，开关便由 0.20 升至 0.92。')
para('split 把每条边复制两次，各把另一分量的标准差设为无穷大。残差除以无穷大得到零。先排列所有平移边，再排列旋转边，W.T.ravel() 保持同一顺序。')
end('注意    /    两个开关各管三个自由度。当前实现没有为六个坐标轴分别设置开关。')
page(5,'原始输入上，哪种方法最准确？','主结果    /    平移 ATE，毫米。各序列只运行一次，不能从单个数值给出置信区间。')
table(names,['plain','fixed','study24','proposed'])
h('先看参照方法，再看改善幅度')
para('plain 直接最小化平方残差。fixed 是先验 9 的单开关。study24 复用上一阶段的选择性恢复策略。proposed 是本阶段的双开关与几何先验。平移 ATE 为刚体对齐后各采样点位置误差的均方根，不调整尺度。')
para('半球序列相对上一阶段降低约 35.5%，但仍落后 plain。新增 walking_rpy 仅降低约 5 毫米，绝对误差仍超过 0.6 米。sitting 则从 11.16 增至 15.55 毫米，说明恢复策略也会牺牲部分低误差轨迹。')
h('再看相邻采样位姿间的旋转误差')
table([half,rpy],['plain','fixed','study24','proposed'],k='deg')
para('将真实相对旋转的逆乘以估计相对旋转，取旋转角的均方根，单位度。采样间隔会随跟踪状态变化，未换算成每秒误差。')
end('读表提醒    /    这批轨迹已用于方法开发，新增的 walking_rpy 仅是一个未参与调参的序列。')
page(6,'复盘半球序列的第 6 号闭环','逐边诊断    /    下表从 0 开始编号，T 和 R 分别是新方案的平移与旋转开关。')
edge=read(half+'_edges')
tab(['编号|内点|平移差 cm|角差 °|旧开关|T|R']+[f"{a['k']}|{a['n']}|{100*float(a['dt']):.1f}|"+'|'.join(f'{float(a[k]):.3f}' for k in ['dr_deg','old','T','R']) for a in edge],[50,55,92,82,82,74,77])
h('为什么第 5 号仍然关闭，第 6 号重新开启？')
para('第 5 号的两路平移差为 17.7 厘米，角差约 4.03 度，略高于 0.07 弧度。两个分量均取弱先验。第 6 号的差值都在门限内，23 个匹配内点足以复核。')
code('g = 0.02552534 / 0.04       # 0.6381\nlambda_R = 2 + 398*g        # 255.98\nlambda_T = 400')
para('第 6 号原先开关约 0.04，现在两个分量均超过 0.94。位姿图中的边彼此耦合，不能将整条轨迹的改善都归给这一条边。')
end('自己验证    /    打开 results/walking_halfsphere_edges.csv，比较第 5、6 号的 dt 与 dr_deg。')
page(7,'混合故障下，改善能否重复？','配对分析    /    每个点是新方案减去 Study24 的平均 ATE 差，负值表示改善。')
a=group(read('paired'),scene='mixed',reference='study24')
h('均差与 95% 配对自助法区间   /   毫米')
def axis(v):return 458+1.62*v
box(axis(0),y-171,1,183,muted)
for z in a:
 put(42,y,z['name'],10)
 u,v,d=[float(z[k]) for k in ('low','high','delta_mm')]
 box(axis(u),y+2,1.62*(v-u),1.5,teal)
 box(axis(d)-3,y,6,6,rust);put(490,y,f"{z['wins']} / 15",10)
 y-=25
for v in [-120,-80,-40,0]:put(axis(v)-6,y,v,9,muted)
y-=30
para('右侧列出 15 次中误差较小的次数。对同一序列、同一种子的差值有放回重采样 5,000 次，取均值的 2.5% 和 97.5% 分位。该区间只描述给定轨迹上的扰动差异，未作多重比较校正。')
para('半球序列均差为 −98.15 毫米，区间为 [−127.33, −67.56]。新增旋转序列均差为 −12.07 毫米，区间为 [−32.89, 7.57]，仍包含零。')
h('新方案对注入分量的处置   /   每行 315 个')
tab(['条件|压低错误分量|保留另一分量|同时做到']+[s+'|'+'|'.join(str(sum(int(x[k]) for x in group(data,scene=s,mode='proposed'))) for k in ['rejected','kept','both']) for s in scenes[-3:]],[103,142,145,122])
para('压低指开关小于 0.5。另一分量未被人工修改，但它可能已有测量误差。三组共 945 次注入，不能视作 945 条独立真实错边。')
end('对照    /    Study24 的单开关压低了全部注入分量，同时也关闭了对应的另一分量。')
page(8,'模块消融，分清收益来自哪里','七条序列等权平均    /    先在每条轨迹内求均值，再跨轨迹平均。单位为毫米。')
def macro(s,m):
 return mean(group(data,scene=s,mode=m),'mm')
tab(['方法|无扰动|平移漂移|旋转漂移|双漂移|混合']+[m+'|'+'|'.join(f'{macro(s,m):.2f}' for s in scenes[:4]+['mixed']) for m in modes],[100,78,91,91,78,74])
h('对照一    分开开关的价值')
para('split9 固定两个先验为 9。coupled 取两项复核先验的较小值，并用同一开关控制整条边。混合故障中，coupled 的平均误差为 222.10 毫米，双开关方案为 208.85 毫米。此对照同时改变了先验合并方式。')
h('对照二    几何权重的价值')
para('no_geom 将通过复核的非退化分量统一设为 400。它与完整方案在混合组保留两位小数后相同。合成点云证实了窄分布的风险，但真实轨迹尚未显示该权重带来明显额外收益。')
h('对照三    普通最小二乘也要保留')
para('plain 在本轮混合组的平均平移误差更低，却没有抑制任何错误分量。若以定位精度为首要目标，当前结果不足以宣称新方法整体最优。应同时报告轨迹误差和错边处置。')
end('检查原始精度    /    summary.csv 中每个方法都保留未四舍五入的均值及样本标准差。')
page(9,'轨迹更准，机器人就能记准红箱子吗？','语义验证    /    回放 Study23 的 Gazebo 数据，使用真实记录的仿真观测。')
para('三个布局各含四段会话，每个布局拼接为 68 个位姿。每种故障随机修改五条闭环，每个布局做 15 次。无故障只算一次。三个方法共 414 次后端评估。')
h('红箱子地图位置误差   /   毫米')
b=read('box_summary')
tab(['故障|plain|fixed|split9']+[s+'|'+'|'.join(f"{mean(group(b,scene=s,mode=m),'box_mm'):.3f}" for m in ['plain','fixed','split9']) for s in ['clean','badT','badR','mixed']],[140,120,120,132])
h('读 boxes.py，先把每次观测放回地图')
code('i = O[:, 0].astype(int)\nxy = (q[i] + mv(H[i], O[:, 1:]))[:, :2]\nerror_mm = 1000 * np.linalg.norm(xy.mean(0) - B)')
para('O 第一列保存观测来自哪个位姿。先旋转局部观测，再加机器人位置。最后对全部预测坐标求平均，与已知箱子中心 B 比较。单次观测落入 10 厘米的比例另存于 within10cm。')
para('混合组从 fixed 换成 split9 后，轨迹误差从 4.92 降到 4.73 毫米，箱子误差却从 1.87 增至 2.02 毫米。平均位置会受方向性偏差影响，不能只报告轨迹。')
para('这些平面回放没有配套 ORB 三维复核点，只验证固定先验单开关与双开关。完整六自由度算法的语义收益仍需带对象真值的新数据验证。')
end('练习    /    在 box_summary.csv 比较 badT 和 badR，观察两类故障的结论为何不同。')
page(10,'亲手复现与论文写作','从解压目录运行    /    使用 Ubuntu 的系统 Python 3，依赖与输入格式见 README.md。')
h('01    先跑一条，再跑全部')
code('python3 experiment.py walking_halfsphere\nhead -8 results/walking_halfsphere.csv\nbash replay.sh')
para('第一条命令输出 637 条方法记录，前七条对应同一份无扰动输入。最后一条命令会覆盖结果和教材，请保留原始副本。后端使用打包的特征与位姿，不需要重新下载原始图像。')
h('02    核对结果，再尝试修改')
para('在实验副本里把第 34 行的旋转先验改成通过时恒为 400，检查与 no_geom 的差异。对比之前先确认几何强度是否为零。主实验共 343 行汇总，252 行配对，另有 360 次几何标定和 414 次语义回放。')
h('03    可写入大创报告的结果段落')
para('在七条 TUM RGB-D 序列构造的混合故障中，基于独立分量开关的复核策略将跨序列平均平移 ATE 从 228.14 毫米降低至 208.85 毫米。315 次分量扰动中，275 次同时抑制了被修改的分量并保留另一分量。新增旋转序列的配对区间覆盖零，几何权重的独立收益尚不明确。')
para('下一步应在另一数据集上冻结参数验证，采集带有对象真值的六自由度轨迹，专门增加近共线地标，并对比轨迹与对象误差。')
p('数据来源    Sturm 等，TUM RGB-D Benchmark，IROS 2012。','https://webshare.cvg.cit.tum.de/g/rgbd/dataset/')
end('附录    /    左边数字是文件行号，+ 代表排版续行。完整依赖、前端与日志见复现包。')
for n,(name,lines) in enumerate(pages,11):
 page(n,name,'核心源码    /    按行号与解压目录中的同名文件对照')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study25    /    '+name)
c.save()
