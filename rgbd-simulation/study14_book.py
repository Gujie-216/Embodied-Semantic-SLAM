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
c=Canvas('../output/pdf/Study14-跨会话地图偏差校正与语义重定位.pdf',pagesize=(596,842))
c.setTitle('Study14｜跨会话地图偏差校正与语义重定位')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 14',9,teal);put(489,794,'2026-12-24',9,muted)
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
R=Path('runs/study14')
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
for name in ['study14_'+f+'.py' for f in ['model','probe','online','score','stress','transfer','plot']]+['study14_both.sh','study14_run.sh','study14_score.sh','study14_repeat.sh','study10_orb.cc']:
 lines=[]
 for i,s in enumerate(Path(name).read_text().splitlines(),1):
  while len(s)>94:
   lines.append((i,s[:94]));s=s[94:];i=''
  lines.append((i,s))
 step=(len(lines)+1)//2 if 49<len(lines)<70 else 49
 for k in range(0,len(lines),step):pages.append((name,lines[k:k+step]))
total=10+len(pages)
page(1,'跨会话地图偏差校正与语义重定位','Study14   /   用视觉与轮式里程计的差异，解释小车和红箱为什么一起偏离真实位置。')
strip([R/f'input/m0_c0_r0_{j}/final.png' for j in [0,2,4]])
p('上图来自同一次重访。小车一路靠近三只同色红箱，目标是横向居中的那只。','请先猜一猜，如果小车认为自己比实际位置靠前 14 厘米，估计出的箱子会偏向哪一边？')
h('本轮要回答三个问题')
p('一，Study13 在终点附近量出的固定偏差，放到通道其他位置还有效吗？','二，校正小车地图坐标后，红箱中心的位置误差能否同步降低？','三，把校正值真正用于最后一段行驶，小车能否更准确地停在目标纵坐标？')
tab(['前四站共同观测|原始视觉|比例校正','小车平均平面误差|140.15 mm|14.10 mm','红箱平均平面误差|140.43 mm|16.65 mm','联合通过|18 / 72|72 / 72'],[228,142,142])
p('这些数来自融合控制组的 18 条路线，每条取四站。五种估计使用完全相同的 RGB-D 和位姿。','第 7 页另报三组独立驾驶的停车成绩。先比较坐标，再比较真实动作。')
end('使用范围    指定正确旧图、近直线通道、原点和方向一致。未验证任意建筑或真实硬件。')
page(2,'复现实验之前，先看设计','三张旧图来自 Study11。每张图都有各自的首访视觉轨迹、轮式轨迹与 ORB 地图。')
tab(['控制变量|本次设置','地图|M0 单门、M1 宽门货架、M2 双门','布置|原布置，或改变纹理和障碍并移动中箱','初始位姿|X 为 3.20 米，横向为 -0.13、0、0.13 米','行驶方式|先执行三段 0.90 米指令，再决定最后一段','控制方法|融合、原始视觉、比例校正，各 18 次重启'],[136,376])
h('同一条路线上的五个拍摄位置')
strip([R/f'input/m1_c1_r1_{j}/final.png' for j in range(5)])
p('前三段执行相同的轮式距离指令，所以前四站适合在同一帧上比较五种算法。','第四站测出小车位置之后，程序用本组估计计算剩余行程，第五站才评价实际停车效果。','起点横向位置和偏航成对变化，偏航依次为 0.025、0、-0.025 弧度。它们不是同条件重复。')
h('真值什么时候出现')
p('控制器读取旧图、图像、深度和编码器。仿真端另存小车与目标真值供事后评分。','每次停车单独加载已知地图。场景号只用于指定旧图和对应校准表，本轮不评估自主选图。','报告分开记录每帧估计和每次路线成绩。同一路线上相邻停车点的误差可能彼此相关。')
end('路线编号 m1_c1_r1_3 表示融合控制、地图 1、改动布置、中间起点、第 4 站。')
page(3,'怎样用首访数据校正旧地图','打开 study14_model.py，先把视觉 X 记作 v，把相同时刻的轮式 X 记作 w。')
h('第一步    只保留正常跟踪的记录')
code('a = a[a[:,1] == 2]\nv = a[:,2]\nw = a[:,6]')
p('数组从 0 开始编号。第 2 列存跟踪状态，第 3 列为视觉 X，第 7 列为轮式 X。','轮式位置提供另一种运动估计，也会漂移。下面的拟合没有使用 Gazebo 真值。')
h('第二步    比较常数偏差和比例偏差')
code('fixed = np.median((v-w)[w>6])\ns = (v @ w) / (v @ v)\nx_fixed = x - fixed\nx_scale = s * x')
p('固定法减去末段偏差中位数。比例法让所有首访点的 (s v - w) 平方和最小。','对 s 求导并令导数为零，得到 s 乘以 v 的平方和等于 v 与 w 的乘积之和。')
tab(['旧图|固定偏差|比例系数|系数含义','M0|155.94 mm|0.984782|视觉 X 缩短约 1.52%','M1|259.43 mm|0.961792|视觉 X 缩短约 3.82%','M2|201.59 mm|0.971288|视觉 X 缩短约 2.87%'],[70,125,117,200])
p('拟合过原点，只改输出的 X。Y、偏航和 RGB-D 测得的箱距保持原值，旧地图文件保持不变。')
end('比例系数是这段轨迹上的经验校正。不能由此断定 RGB-D 的物理尺度发生了同样比例的变化。')
page(4,'局部校正与运动一致性约束','本页拆开 Model.local 和 Model.update。代码中的 @ 在这里执行矩阵与向量的乘法。')
h('01    在旧轨迹中找邻近位置')
code('idx = np.argsort(abs(self.v-x))[:7]\nu = x - np.median((self.v-self.w)[idx])')
p('在视觉 X 轴上取与当前坐标最近的七条记录，减去这七个偏差的中位数。','相比只看通道末端，这种做法允许偏差随位置变化。停车附近样本密集也会影响邻点分布。')
h('02    用轮子估计两次停车之间走了多远')
code('pred = prev + (rot(b0-w0[2]) @ (wheel[:2]-w0[:2]))[0]\ngain = min(.65, .04/max(abs(pred-u),1e-6))\nfused = u + gain*(pred-u)')
p('prev 是上次融合的 X。先求本次轮式增量，旋转到旧图方向后取纵向分量。','pred 是运动预测，u 是本次局部视觉校正。二者越不一致，轮式分支得到的权重越小。','首次没有历史时直接用 u。这里是有界加权规则，不提供概率置信区间。')
h('03    手算两次更新')
tab(['预测减视觉|轮式权重|对 u 的修正','20 mm|0.65|+13 mm','100 mm|0.40|+40 mm','-200 mm|0.20|-40 mm'],[173,151,188])
p('单次修正最多 40 毫米。这一限制只约束融合量，无法保证最终定位误差小于 40 毫米。')
end('消融时用 local 对比 fusion，就能隔离加入本次轮式增量所带来的影响。')
page(5,'为什么红箱的位置也变准了','打开 m0_c0_r0_0 的 output.json。以下数字来自第一个观察点，单位为米。')
h('第一步    先把箱子从相机朝向转到地图朝向')
code('delta = sorted([rot(b) @ p for p in boxes], key=lambda p:p[1])[1]\npoint = delta + [value, y]')
p('检测器根据红色区域提取箱体前表面，使用深度和相机内参投影到平面。已知箱体边长 0.60 米，','向前补半个边长估计中心。b 是视觉偏航，value 是当前方法估计的小车 X。','只在检测到三个候选时取横向居中者。它依赖目标顺序稳定，不能据此宣称解决了任意身份关联。')
h('第二步    同一帧只改变小车的纵向位置')
tab(['来源|小车 X|目标 X|目标 Y','仿真真值|3.200000|10.040000|0.120000','视觉原值|3.254546|10.094851|0.118421','比例校正|3.205018|10.045323|0.118421'],[131,127,127,127])
p('小车 X 减少约 49.53 毫米，目标 X 也减少约 49.53 毫米。两者共享平移误差。','比例校正后仍保留投影、深度和偏航误差。小车定位误差与物体定位误差需要分别计算。')
h('第三步    按两套标准评分')
p('联合通过要求小车平面误差不超过 150 毫米、偏航不超过 5 度、红箱中心误差不超过 100 毫米。','严格标准把两项平面误差都收紧到 50 毫米，偏航要求不变。缺失输出也计入分母。')
end('这里使用平面欧氏距离。候选全部可见的人工布置不代表遮挡、换序或动态目标的性能。')
page(6,'同一批图像，五种校正结果','融合控制组前四站，共 72 帧。位置、目标和位置误差第 95 百分位均以毫米表示。')
pic(R/'distance.png',506)
tab(['方法|位置均值|位置 P95|目标均值|联合通过|严格通过','原始视觉|140.15|241.39|140.43|18 / 72|3 / 72','固定偏差|66.07|125.54|66.91|54 / 72|29 / 72','比例校正|14.10|48.06|16.65|72 / 72|71 / 72','局部校正|24.12|60.21|25.64|72 / 72|65 / 72','局部加轮式融合|25.83|51.63|27.42|72 / 72|68 / 72'],[112,80,80,80,80,80])
p('左图看小车，右图看目标。横轴是计划观察位置。固定偏差在首站使小车误差从 90.25 增到','115.54 毫米，第四站却降至 13.99 毫米。用终点附近的偏差修正全程容易在前段减得太多。','融合比局部法的均值高 1.71 毫米，P95 低 8.58 毫米。比例法在这两项上均更好。','第二组独立运行的前四站也计算了全部估计。比例法平均位置误差为 14.31 毫米。')
end('先看误差分布，再看通过率。后三种方法的联合通过数相同，收紧门限后差别就能看出来。')
def stopstats(ctrl):
 rows=[r for r in read('stops') if r['ctrl']==ctrl]
 assert len(rows)==18 and all(int(r['done']) for r in rows)
 return [sum(float(r['stop_mm']) for r in rows)/18,sum(int(r['stop_ok']) for r in rows),sum(int(r['joint_stop']) for r in rows)]
page(7,'真正控制最后一段，小车停在哪里？','每组 18 次独立启动。比较 X 与 6.50 米的绝对差，不把横向偏差计入停车误差。')
h('第四站估计位置，第五站检查结果')
code('step = float(np.clip(6.50-result[controller]["pose"][0], 0, .95))\ncar.move(dist=step)')
p('控制器只给一次行程指令，轮子反馈控制执行距离。最后再拍一帧复核，不连续修正地图位置。','先跑融合，再跑原始视觉。发现比例法的同帧误差较低后，追加比例控制组，属于探索性比较。')
rows=['实际控制器|平均纵向误差|50 mm 内|停车与语义联合']
for ctrl,title in [('raw','原始视觉'),('fusion','局部加轮式融合'),('scale','比例校正')]:
 avg,passed,joint=stopstats(ctrl)
 rows.append(f'{title}|{avg:.2f} mm|{passed} / 18|{joint} / 18')
tab(rows,[140,126,102,144])
p('比例组与融合组的平均停车误差只差约 0.11 毫米，逐对比较为 10 次更低、8 次更高。','在 50 毫米门限下融合组多通过 3 次。均值和达标次数反映不同问题，不能据此认定某组全面更优。')
h('看一个差一点就通过的例子')
p('融合组 m0_c0_r0 在第四站的实际 X 为 5.89687 米，估计为 5.94408 米。','程序下达 0.55592 米行程，实际停在 6.44507 米。距目标 54.93 毫米，超出要求约 4.93 毫米。','末站小车定位误差仍只有 31.00 毫米。当前位置估得准与车停在指定位置是两个问题。')
p('相同条件的原始视觉组停在 6.34401 米，停车误差 155.99 毫米。对比时要按场景、布置和','起点配对。三组共享旧地图，且执行顺序固定，不能将全部路线视为独立地图样本。')
end('停车与语义联合要求停车达标，且第五站同时满足第 5 页的联合通过条件。')
page(8,'两个压力测试，找出方法的适用范围','左图每条线连接同一条件下三次实际停车。右图是离线重算，未改变仿真物理过程。')
pic(R/'sensitivity.png',505)
h('试验一    如果轮式里程读数偏大')
p('只给首访轮式 X 增加 2%，融合定位均值由 25.83 升至 103.53 毫米。仅重访增加 2% 时为','38.38 毫米，两端都增加时为 117.48 毫米。首访参考一旦偏移，会影响后续多次查询。','负误差有时恰好抵消残差。不能把这种抵消解释成轮式传感器越不准越好。')
h('试验二    能否借用另两张图的比例系数')
tab(['平均位置误差 / mm|M0|M1|M2','本图全轨迹|24.17|6.68|11.45','另两图系数均值|61.91|81.42|17.20','本图首访前 4 米|79.41|6.26|13.16'],[215,99,99,99])
p('三次借用都变差，其中 M1 最明显。上述实验始终加载正确旧图，只替换校准系数。','每张图的首访轨迹应随地图保存。若修改轨迹或重建地图，应当重新检查校准是否仍然适用。')
end('定位算法中的比例修正只作用于 X。轮式扰动实验的重访分支同时缩放轮式 X、Y 位移。')
page(9,'如何把结果写进大创报告与论文','先把同一路线的前四站汇总，再比较方法。停车误差直接按路线配对。')
h('阅读配对结果')
rows=['参考方法与测试方法|降低|升高|平均降低量']
for row,label in zip(read('tests'),['原始与融合定位','固定与融合定位','比例与融合定位','局部与融合定位','原始与融合停车','原始与比例停车','融合与比例停车']):
 rows.append(f"{label}|{row['better']}|{row['worse']}|{float(row['mean_reduction_mm']):.2f} mm")
tab(rows,[206,82,82,142])
p('降低量为参考减测试。负数表示测试方法误差更大。tests.csv 给出双侧精确符号检验，','忽略相等对后计算两个方向中较少的次数，在等概率二项分布下取双侧尾概率。','多个起点使用同一旧图，且比较了多个方法。这里报告方向和大小，不据此宣称跨环境显著。')
h('论文结果段示例')
p('在三个已有地图的仿真通道中，每图设置两种布置和三个初始位姿。对同一组 72 个观测点，','依据首访轮式轨迹拟合的纵向比例校正使小车平均平面误差由 140.15 降至 14.10 毫米，','中间红箱的平均定位误差由 140.43 降至 16.65 毫米。独立运行的局部轮式融合控制组','将纵向停车平均误差从原始视觉组的 202.07 降至 34.28 毫米。系数跨地图替换实验表明，','校正效果依赖对应地图的参考轨迹，尚需在转弯、轮滑及独立重建地图条件下验证。')
end('表内的定位是四站平均平面误差。停车是末站纵向绝对误差。两类比较不能互相替代。')
page(10,'亲手复现，先查一帧再跑整组','打开复现包根目录的终端。评分与重新采集使用不同脚本。第 11 页开始为带行号的源码。')
h('第一遍    从记录复算，验证在线输出')
code("bash study14_score.sh\ncd runs/study14\ncat input/m0_c0_r0_0/output.json\nhead -6 frames.csv\ncat tests.csv\ncd ../..")
p('系统 Python 3 需要 NumPy、OpenCV 和 Matplotlib。脚本重算每帧五种估计和行程指令，','与保存的 JSON 核对后再对齐真值。查看 summary.csv 时先选 ctrl，再选 method。','试着筛选 ctrl=fusion、method=scale、group=all。位置均值应为 14.101 毫米。')
h('第二遍    在已配置的主机重新采集')
code('bash study14_repeat.sh repeat14')
p('新目录必须尚不存在。脚本复制旧轨迹与地图，编译探测器，按融合、原始、比例的顺序运行。','需要 ROS 2 Humble、Gazebo Classic、兼容的 ORB-SLAM3 和图形显示。依赖见 Study14.md。','重复仿真会受到传感器时序和线程调度影响。保留新日志，用新表复核结论。')
h('第三遍    从源码做一个小练习')
p('读 model 中的 scale 公式，手算 M0 第一站。再读 online 中的 step 和 score 中的 joint。','思考为什么严格标准与停车标准都写 50 毫米，却会给出不同结果。前者检查两项坐标估计，','后者检查车最终停在哪里。后续可冻结系数，在弯道、逆向重访和新地图中重复验证。')
end('附录按文件标行号，空行号表示续排。请运行压缩包里的原文件，以保留 Python 缩进。')
for n,(name,lines) in enumerate(pages,11):
 page(n,name,'源码附录   /   左侧为原文件行号。继承的仿真与视觉模块也随复现包提供。')
 for i,s in lines:
  put(42,y,str(i),8,teal,'mono');put(69,y,s,8.35,ink,'mono');y-=11.7
 end('Study14    /    '+name)
c.save()
