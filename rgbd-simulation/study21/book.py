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
c=Canvas('Study21.pdf',pagesize=(596,842))
c.setTitle('Study21｜可信图优化与自主回滚')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 21',9,teal);put(489,794,'2026-12-25',9,muted)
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
for name in ["graph.py","audit.py","assess.py","cases.py","stress.py","collect.py","run.sh","replay.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
total=8+len(pages)
def maps():
 global y
 for j,(label,f) in enumerate([('复核前  /  v6','v6'),('剔除错误边后  /  v6_checked','v6_checked')]):
  x=42+260*j
  put(x,y,label,11,teal);box(x,y-154,251,140,'#F1F5F6')
  m=np.load('results/versions/m0r0/'+f+'.npz')
  for pts,col,size in [(m['cloud'][::2],ink,.44),(m['boxes'],rust,1.65),(m['p'],teal,1.5)]:
   c.setFillColor(C(col))
   for u,v in pts[:,:2]:c.circle(x+122+14*u,y-83+16*v,size,fill=1,stroke=0)
 y-=176
page(1,'车的位置修好了，地图为什么还错？','Study21    /    面向错误闭环与地图污染的语义 SLAM 可信图优化及自主回滚恢复')
maps()
p('深色点为激光，绿色为车位，橙色为红箱中心。左右均来自 m0r0 的前七个时刻。')
h('先看一次可复现的失败')
para('一条错闭环把已经走过的轨迹拉向了错误位置。程序继续写入两帧，再重新检查这条边。仅修改位姿，历史激光点仍留在旧坐标上。恢复可信版本并重投影后，墙面轮廓重新重合。')
tab(['处理方式|轨迹误差|污染点比例|箱心误差','普通最小二乘|235.55 mm|72.91%|189.12 mm','仅纠正位姿|5.56 mm|61.26%|205.78 mm','回滚并重投影|5.56 mm|0.00%|5.77 mm'],[155,112,108,128])
para('以上是 12 条轨迹的均值。污染点指同一激光返回按估计位姿与真值投影后，相距超过 10 厘米。零超限仍允许较小误差存在。')
end('阅读顺序    /    先看一条错边怎样污染地图，再看优化、实验和统计。第 9 页起附新增源码。')
page(2,'从 Gazebo 采集一条双回访轨迹','三种室内布局，各四次独立启动。每次记录九个关键帧，共 108 个时刻。')
strip(['m0r0/0','m0r0/2','m0r0/4'])
p('从左到右是起点、第一次前进最远处和第一次返回。红箱用于语义观测。')
h('动手找到三个关键文件')
code('cat raw/m0r0/odo.json\ncat raw/m0r0/gt.json\nls raw/m0r0/4')
para('odo 保存轮编码器推算的平面位姿。gt 保存仿真真值，仅用于评分。编号目录中存有 RGB 图像、深度和激光扫描。每个布局改变起点、行驶距离和转角，奇数编号增加货架。')
h('画出这九个节点')
code('0 ---- 1 ---- 2 ---- 3 ---- 4 ---- 5 ---- 6 ---- 7 ---- 8\n|___________________________|                           |\n|_______________________________________________________|')
para('每条相邻边都有轮式与激光相对运动。0 到 4、0 到 8 是按回访时刻指定的候选闭环，测量由激光配准得到。程序在离线回放中给第一条闭环加偏差，第二条保留原值。')
end('机器人在仿真中真实往返。闭环候选时刻已知，未测试未知地点的自动检索，也未在线驱动车辆纠错。')
page(3,'把轮子、激光和红箱放在同一张图里','打开 graph.py。先看 extract 如何生成观测，再跟进 fit 中的 residual。')
h('01    节点和约束')
para('节点 i 记录平面位置与朝向。固定节点 0 为原点，避免所有节点一起平移或旋转。每个时刻量到的中间红箱共享一个待估二维坐标 L，假设这只箱子在整条路线中静止。')
tab(['残差类型|测量来源|平移尺度|角度尺度','轮式相邻边|编码器增量|3.5 cm|0.025 rad','激光相邻边|相邻扫描配准|2.5 cm|0.015 rad','闭环边|起点与回访扫描|1.2 cm|0.009 rad','语义观测|RGB-D 箱心|4.5 cm|无'],[130,160,102,112])
h('02    为什么错误闭环能拉歪整条轨迹')
code('motion = R_i.T @ (p_j - p_i) - measured_translation\nsemantic = p_i + R_i @ local_box - L\nweighted = residual / scale')
para('上面是平移部分的简写。配准和轮式边还约束航向。尺度越小，相同偏差造成的惩罚越大。闭环边权重较高，一条错误闭环就能迫使多个节点一起偏移。尺度是手动设定的。')
para('求解器采用 SciPy 非线性最小二乘。Huber 对照会降低较大标准化残差的影响。短程内航向接近零，跨越正负圆周边界的长轨迹还要处理角度环绕。')
end('地图是保留每次观测的投影点集。箱心指标使用各次投影的均值，与优化器内部地标变量分开。')
page(4,'一次回滚的完整过程','主实验对第 4 帧闭环加 X 正向 45 cm、Y 负向 25 cm 和航向 0.12 rad 的偏差。')
h('先故意放行，再延迟两帧审核')
tab(['版本|操作|作用','v3|保存前四个节点|留下可信检查点','v4|写入错误闭环|观察轨迹被拉动','v5、v6|继续接收两帧|测量错误传播','v6_checked|切回 v3，删除异常边并重算|重新投影所有历史观测','v8|加入第二次回访|检查最终轨迹和地图'],[105,223,173])
h('程序凭什么撤销这条边')
code('prediction = fit(edges[:4], obs[:5], {})[-1]\nreject = distance > 0.12 or abs(angle_error) > 0.07')
para('预测时排除待检查的闭环，再与候选测量比较。审核在第 6 帧执行，但只用截至第 4 帧的测量。延迟是为了观察污染，不代表算法需要等待两帧才能判断。')
para('检测到错误后，HEAD 切回 v3，程序从磁盘读回位姿和点云并校验，用旧位姿初始化，重放后续边，重投影并提交新版本。误差检测不读真值。')
tab(['第 6 帧时比较|节点 4|节点 5|节点 6','纠错前平均偏差|461.56 mm|417.42 mm|390.81 mm','纠错后平均偏差|1.68 mm|3.75 mm|5.30 mm'],[158,116,116,112])
end('版本文件保留了位姿、点云与箱心观测。恢复还需原始测量日志。当前未测试断电或文件损坏。')
page(5,'模块消融：恢复位姿与恢复地图','每条路线使用相同观测。每个方法先按路线评分，再平均 12 个结果。')
names=['无故障参考','直接优化','Huber','仅修位姿','去语义边','去相邻激光边','去轮式边','完整回滚']
a=rows('stats')
def metric(m,k):return float(next(r['mean'] for r in a if r['method']==m and r['metric']==k))
tab(['方法|轨迹 RMSE|污染比例|箱心误差|最差单帧箱心']+
 [f"{name}|{1000*metric(m,'ate'):.2f} mm|{metric(m,'dirty'):.2%}|{1000*metric(m,'box'):.2f} mm|{1000*metric(m,'worst'):.2f} mm"
  for name,m in zip(names,['clean','plain','huber','pose_only','no_sem','no_laser','no_odo','full'])],[120,100,81,99,111])
h('怎么读这张表')
para('轨迹误差是九个平移误差的均方根。仅修位姿组保留 v6 的错误历史投影，最后两帧使用正确位姿。即使最终轨迹与完整组相同，旧点仍然污染地图，箱心误差甚至超过直接优化组。')
para('在去语义、去激光或去轮式三组中，固定使用审核后的边集合，只改变最终优化约束。去掉相邻激光边仍保留激光闭环。它们衡量的是优化阶段的贡献。')
para('完整组比去语义组轨迹误差略低，但平均箱心误差高于去轮式组。不能据此断言每个模块都对所有指标有利。')
end('未做重投影的对照能说明历史坐标需要修正；它没有证明磁盘版本回滚优于从头完整重算。')
page(6,'从 Study20 的三次错误出发','先复现原始重定位错误，再移植误差向量。两步使用的数据和问题不同。')
h('01    复现旧错误')
para('cases.py 使用原种子 2 和 24，重放两条各 20 次访问的合成序列，逐项对比 source20.csv。在种子 2 的第 2、13 次和种子 24 的第 18 次访问出现错误放行。编号从零开始。')
tab(['对闭环施加的扰动|报警数|含义','不加扰动|0/12|本组没有误报','平移 8 厘米|0/12|低于当前门限','大平移与转角组合|12/12|主实验','单独转角 0.15 弧度|12/12|航向触发','三组旧误差分别移植|每组 12/12|同一批新路线重复测试'],[186,116,202])
h('02    如果异常在相邻边呢')
para('在第 2 到 3 节点间分别对轮式或激光平移加 32 厘米，再单独给节点 2 的箱心观测加相同偏移。比较两种运动对同一静态箱心的预测，若连续两条边都冲突，检查它们共享的语义观测。')
para('三种单项故障均有 12/12 精确归因，正常组无误报。轮式和激光同时加同向偏差时，12 次都未识别出双故障。这里检验诊断逻辑，未把它接入主回滚流程。')
end('Study20 的三个误差来自旧数据的重定位失败，不能当作新采集轨迹中自然发生的错误闭环。')
page(7,'小偏差如何在多轮回访中积累','合成长期试验    /    30 个种子，每次连续组合 20 个回访窗口。')
para('每条序列重复使用同一条实测路线的前五帧，在里程计、激光和箱心观测上加入随机噪声。每次随机生成闭环偏移方向，然后把窗口末端的相对位姿累积到上一轮。')
tab(['偏移幅度|窗口数|报警数|漏检数','正常|274|0|不适用','8 cm|121|0|121','16 cm|121|121|0','35 cm|84|84|0'],[144,110,110,136])
h('第 20 个窗口结束时的累计位置误差')
tab(['策略|均值|标准差|中位数','直接优化|547.73 mm|297.55 mm|531.10 mm','闭环审核|172.47 mm|109.40 mm|143.34 mm'],[132,119,122,130])
para('审核降低了平均末端误差，但残余误差仍包括漏检的小偏移、重复使用的测量偏差和随机噪声。这里没有做全历史图的联合优化，也没有在机器人上连续运行 600 轮。')
h('怎样写统计结论')
para('在主实验的 12 条配对路线中，直接优化与完整组的轨迹误差平均相差 230.00 毫米。按路线重采样一万次，95% 区间为 228.20 到 231.96 毫米。双侧符号检验原始 p 为 0.000488。')
end('三种布局共享结构且故障大小固定，统计结果仅作探索性描述。未校正多重比较，不能外推至真实场景。')
page(8,'动手核对一次回滚','在解压根目录打开终端。推荐先看保存的版本，再在副本里运行复算。')
h('01    查看版本指针与快照')
code("""cat results/versions/m0r0/HEAD
/usr/bin/python3 - <<'PY'
import numpy as np
for v in ['v3','v6','v6_checked','v8']:
    m = np.load('results/versions/m0r0/'+v+'.npz')
    print(v, m['p'][-1], m['cloud'].shape, m['boxes'].mean(0))
PY""")
para('先比较 v6 与 v6_checked。两者都含七个时刻，点数相同，坐标发生变化。再检查 v8 是否保留了后续观测。HEAD 应指向 v8。')
h('02    从传感器文件开始复算')
code('bash replay.sh\ngrep m0r0 results/trace.csv\ngrep m0r0 results/alerts.csv')
para('cases 复现旧错误，audit 建图并执行回滚，assess 做归因和配对统计，stress 累积长期轨迹。book 生成本次实验教材。重新采集方法见 README.md，重采后请使用新 CSV 作为结果。')
h('03    练习调整门限')
para('复制工程，将 graph.py 的 check 平移阈值从 0.12 改为 0.06 米。复算后同时统计正常组误报、8 厘米检出和末端误差。切勿只报告小偏移检出率。')
end('附录左侧为源码行号，+ 表示排版续行。继承的场景、传感器与前端算法在复现包内。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'源码附录    /    Study21 实验与复算脚本')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study21    /    '+name)
c.save()
