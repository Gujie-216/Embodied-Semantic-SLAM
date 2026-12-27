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
c=Canvas('Study24.pdf',pagesize=(596,842))
c.setTitle('Study24｜自适应开关先验与可信闭环恢复')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 24',9,teal);put(489,794,'2026-12-26',9,muted)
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
for name in ["adaptive.py","follow.py","features.py","front.py","solver.py","report.py","new.sh","batch.sh","replay.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
total=9+len(pages)
from report import names,read
summary=read('summary')
labels=['fr1/xyz','sitting_xyz','walking_xyz','sitting_static','walking_static','walking_halfsphere']
def score(n,s,m):
 return float(next(a['ate'] for a in summary if a['name']==n and a['scene']==s and a['mode']==m))*1000
def plot():
 global y
 for j,n in enumerate(['walking','walking_static','walking_halfsphere']):
  x=42+173*j;put(x,y,labels[names.index(n)],10,ink)
  y0=y-131;box(x,y0,164,121,'#F0F5F5')
  for k,m in enumerate(['joint','selective']):
   val=score(n,'native',m);ht=val*.24;xx=x+24+64*k
   box(xx,y0,44,ht,[muted,teal][k]);put(xx+3,y0+ht+6,f'{val:.1f}',9)
   put(xx+4,y0-14,['固定','选择性'][k],9,muted)
 y-=172
def data_table(sc):
 tab(['TUM 序列|普通|Huber|DCS|固定开关|选择性']+
 [l+'|'+'|'.join(f'{score(n,sc,m):.2f}' for m in ['plain','huber','dcs','joint','selective']) for l,n in zip(labels,names)],[145,70,70,69,82,72])
page(1,'轨迹和闭环冲突，机器人应该相信谁？','Study24    /    面向高动态环境与大幅初始漂移的自适应开关先验及可信闭环恢复')
plot()
p('上图为未额外加扰时的平移轨迹误差 ATE，单位毫米，越低越好。')
h('先读一个改进和一个反例')
para('在 walking_xyz 中，固定开关把 7 条闭环中的 5 条压到 0.5 以下。复核后这 5 条都恢复，误差由 367.31 毫米降到 321.23 毫米。普通优化为 319.08 毫米，仍略好。')
para('在新加入的 walking_halfsphere 中，选择性恢复反而把误差从 275.50 毫米推高到 312.86 毫米。第 8 页追踪了两条仍被压低的边，解释为什么不能只看激活数量。')
tab(['问题|先读哪一页','如何在真实数据上区分漂移和错误闭环|第 2 至 4 页','如何比较十种方案，解读失败与统计结果|第 5 至 8 页','如何亲手复算，跟踪开关和论文表格|第 9 页及源码附录'],[326,180])
end('实验使用真实 RGB-D 观测和离线优化。人工扰动是额外压力测试，结果与未注入序列分开报告。')
page(2,'实验数据及验证边界','数据来源    /    TUM RGB-D Benchmark，Sturm 等，IROS 2012。原始地址见 README.md。')
tab(['序列|位姿数|闭环数|本次用途']+
 [l+'|'+str(len(np.load('public/'+n+'.npz')['poses']))+'|'+str(len(read(n+'_edges')))+'|'+role
 for n,l,role in zip(names,labels,['既有对照','既有对照','已知失败，方法开发','新采入，探索性对照','留出验证','留出验证'])],[162,81,82,180])
para('前三条沿用 Study23 的 ORB-SLAM3 估计轨迹与 SIFT 闭环。新增三条重新运行无掩膜的 ORB-SLAM3 前端。按每 12 个记录取一个样本，最近真值时间差小于 20 毫秒才评分。')
h('四种输入，每种方法收到相同的测量')
tab(['条件|具体操作','native|不再修改已有前端轨迹和闭环','drift|从零开始累加三维平移，末端达到 60 厘米','false|随机抽取三条闭环，各加 35 厘米平移','mixed|同时施加上述两项扰动'],[112,394])
para('有扰动的条件各运行十个种子；不加扰时每个方法运行一次。共六条序列、十种方案、1,860 条主评价记录。人工漂移只改变平移，不旋转。三维刚体对齐后计算 ATE，不估计缩放。')
end('一次序列中的重复扰动共享底层图像。不能把 1,860 条记录写成 1,860 个独立场景。')
page(3,'先看闭环有没有静态几何证据','阅读 front.py、features.py 与 adaptive.py 中的 support。')
h('第一遍    /    用 SIFT 提出候选闭环')
para('从历史轨迹检索相近位置，排除最近十个采样点。用 SIFT 匹配，读取深度反投影到三维，随机抽样拟合刚体变换。至少 12 个点满足 3.5 厘米内点条件才保留。')
h('第二遍    /    换 ORB 描述子复核')
code('keep = best.distance < 0.78 * second.distance\nerror = norm(R_loop @ point_j + t_loop - point_i)\ninlier = error < 0.065')
para('用 PP-HumanSeg 预测人像区域。只要一端落在人像内，这对 ORB 匹配就不参与复核。剩余匹配按候选闭环变换投影，误差低于 6.5 厘米计为支持。两套特征仍共享相机和深度误差。')
h('第三遍    /    检查历史纠正方向')
code('delta = p_i + R_i @ t_loop - p_j\nhistory = any(norm(delta - v) < 0.15 for v in previous_four)')
para('比较最近四条达到最低支持条件的纠正向量。任一相差小于 15 厘米就记为历史一致。候选进入历史的条件为至少 10 个内点且内点率高于 25%。')
para('这里的 history 是候选列表中的处理顺序，不代表多天持续观测。真实行人区域来自模型估计，静止人员也可能被屏蔽。')
end('掩膜只用于闭环复核。未重新掩膜 ORB-SLAM3 前端，因此实验无法直接评价前端剔除行人的效果。')
page(4,'如何重新激活一条被压低的闭环','solver.py 允许每条边使用不同的开关先验。adaptive.py 决定这些数值。')
h('先复习 Study23 的代价函数')
code('cost = s**2 * q + lambda_i * (1 - s)**2\ns_conditional = lambda_i / (lambda_i + q)')
para('q 是标准化闭环残差平方和。固定轨迹时，增大先验会让开关更接近 1。实际求解时位姿和开关一起更新。先用固定先验 9 解一次，记录开关低于 0.5 的候选。')
h('用三类实测支持构造分数 c')
code('c = min(1,n/40) * min(1,r/0.6) * min(1,sift_inliers/15)')
para('n 为静态 ORB 内点数，r 为静态内点率。n 至少 12 且 r 至少 30% 时判为可靠。基础先验为 9 加 40c，不可靠时取 2。若初始开关低于 0.5，可靠且 c 不低于 0.45，再加入下式。')
code('bonus = c * (180 + 250 * history)')
h('为什么增加场景门限')
para('逐边恢复使 sitting_xyz 从 11.16 退化到 27.79 毫米。追加选择性版本要求符合恢复条件的边至少占全部候选的四分之一，否则可靠边使用 9，其余使用 2。该规则在两条留出测试前固定。')
para('第二次从相同的原始轨迹重新求解。先验变化不能保证开关一定恢复。只有最终开关从低于 0.5 变成至少 0.5 才记为重新激活。')
end('先验强度和支持门限是人工选择的超参数。分数 c 不能解释成闭环正确的概率。')
page(5,'先看未注入原始序列，再看大漂移','下表单位均为毫米。固定开关为 Study23 的先验 9，选择性为带场景门限的版本。')
h('未额外注入错误')
data_table('native')
h('沿轨迹逐渐增加平移，终点达到 60 厘米')
data_table('drift')
para('输入轨迹改变后重新生成相邻边，历史闭环的相对测量保持不变。该实验检验轨迹与回访证据冲突时的表现。随机偏移有时会抵消原有漂移，不能根据扰动幅度推断最终误差。')
end('walking_xyz 是方法开发序列。walking_static 和 walking_halfsphere 是留出验证，结论须同时报告。')
page(6,'错误闭环与漂移同时发生时','各单元格为十次注入后的平均 ATE，单位毫米。不同方法共享错边和方向。')
h('每次随机选择三条闭环，各偏移 35 厘米')
data_table('false')
h('上述错误闭环再叠加 60 厘米渐进漂移')
data_table('mixed')
para('两种含错误闭环的条件共注入 360 次错边，选择性方法对这些边的开关均低于 0.5。同时还有 136 次未注入的边也低于 0.5。未注入的候选可能本身有误，不能全部算作误拒。')
end('人工错误改变闭环平移，未改动原始图像。这一结果不能直接代表自然发生的错误匹配检出率。')
page(7,'控制变量，分别检查各个模块','消融以逐边自适应为基础，未叠加场景门限。下表使用未额外加扰的 ATE，单位毫米。')
tab(['方法|sitting_xyz|walking_xyz|行人静态机位|行人半球运动']+
 [l+'|'+'|'.join(f"{score(n,'native',m):.2f}" for n in names[1:3]+names[4:]) for l,m in zip(
 ['逐边自适应','去人像掩膜','去历史加成','去激活加成','仅历史判定','加场景门限'],
 ['adaptive','no_mask','no_history','no_reactivation','no_visual','selective'])],[122,90,97,98,99])
para('walking_xyz 去掉掩膜后误差仅改变约 0.01 毫米，去历史加成甚至略好。去掉激活加成后误差上升至 347.55 毫米。仅历史判定仍使用经视觉筛选的历史列表，不是完全移除视觉输入。')
h('混合扰动下的配对分析')
para('计算固定开关减选择性方法的 ATE。对十个配对差重采样一万次得到 95% 区间，正值表示选择性方法误差更小。胜数是同一扰动下选择性方法优于固定开关的次数。')
tab(['序列|平均差 / mm|95% 区间 / mm|胜数|原始 p','walking_xyz|59.75|34.21 至 83.49|9/10|0.0215','walking_static|147.76|113.69 至 176.06|10/10|0.0020','walking_halfsphere|−10.20|−17.49 至 −3.92|3/10|0.3438'],[142,100,135,55,72])
end('双侧符号检验关注胜负，重采样区间关注均值。基于同一条序列的种子重复，未做多重比较校正。')
page(8,'复盘半球运动中的失败','以下分析在查看留出结果后追加，用来提出新假设，不能计入独立验证。')
h('先跟踪两条仍然被抑制的闭环')
tab(['边号|静态内点数|内点率|置信分数|原开关|新开关','5|11|40.74%|0.174|0.027|0.003','6|23|51.11%|0.392|0.026|0.040'],[62,100,85,91,78,84])
para('编号从零开始。第 5 条边的 54.24% 匹配至少有一个端点在人像内。去掉人像后剩下 11 个内点，差一个达到数量门限。第 6 条通过了数量要求，但分数低于 0.45。')
para('事后用真值计算，这两条边的平移测量误差约 15.50 与 13.21 厘米。它们并不精确，仍可能比局部已经漂移的轨迹更有用。开关高低不能直接等同于真伪。')
h('追加对照    /    改用统一激活强度 400')
tab(['最低内点数|6|10|12|20','半球运动 ATE / mm|186.36|186.36|200.71|200.71','sitting_xyz ATE / mm|28.31|28.31|28.31|28.31'],[190,79,79,79,77])
para('保持内点率至少 30%，初始开关低于 0.5 且满足支持门限时提高先验。这里同时改变了激活强度与判定规则，不能把相对主算法的全部改善归因于少一两个内点。')
para('同一追加策略使 sitting_xyz 明显退化。下一轮应冻结参数并换用未参与开发的场景，比较恢复前后的独立几何误差。')
end('主表继续报告 312.86 毫米。186.36 毫米是事后探索结果。')
page(9,'亲手复现并追踪第 5 条边','解压后在根目录打开终端。使用保存的特征和轨迹，无需联网或重新启动 ORB-SLAM3。')
h('第一步    /    复算所有方法')
code('bash replay.sh\ngrep "^walking,native" results/summary.csv\ngrep "^walking_halfsphere,5," results/edges.csv')
para('summary 中的 ate 单位是米。edges 中 n 为静态内点数，ratio 是内点率，gap 是世界坐标下的纠正距离。before、prior、after 依次记录初始开关、更新后的先验和第二次求解的开关。')
h('第二步    /    自己统计重新激活的闭环')
code("""/usr/bin/python3 - <<'PY'
from report import read
for e in read('edges'):
    if e['name']=='walking' and int(e['restored']):
        print(e['k'], e['before'], e['after'])
PY""")
para('应显示 5 行。然后在副本中修改 adaptive.py 的历史加成，保留种子，检查是否与 no_history 对照一致。对比时同时看原始组、错误闭环组和混合组。')
h('数据与复现范围')
para('数据来自 TUM RGB-D Benchmark，Sturm 等，IROS 2012。前端为 ORB-SLAM3，人像分割用 OpenCV Zoo PP-HumanSeg。README.md 列出原始数据入口、本地依赖和重提取步骤。')
para('附录从第 10 页开始。左侧数字为源文件行号，+ 为排版续行。复现包包含额外的工具模块和前端运行日志。')
end('本教材的统计描述记录本次实验。重新采集或改参数后，论文应使用相应运行生成的 CSV。')
for n,(name,lines) in enumerate(pages,10):
 page(n,name,'源码附录    /    Study24 复核、开关求解、敏感性分析和复现')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study24    /    '+name)
c.save()
