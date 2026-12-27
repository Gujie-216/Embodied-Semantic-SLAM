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
c=Canvas('Study22.pdf',pagesize=(596,842))
c.setTitle('Study22｜渐进漂移与自适应图优化')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 22',9,teal);put(489,794,'2026-12-25',9,muted)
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
for name in ["policy.py","experiment.py","graph.py","rollback.py","analyse.py","release.py","collect.py","run.sh","replay.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
total=8+len(pages)
def data(scene,mode):
 return next(x for x in rows('summary') if x['scene']==scene and x['mode']==mode)
def lineplot(scene):
 global y
 r=[a for a in rows('events') if a['scene']==scene]
 put(42,y,'种子 0    /    横轴为窗口编号，纵轴为厘米。橙线为注入量，绿色为实测残差模长。',10,teal)
 y-=24
 for v in [0,3,6,9,12]:
  box(65,y-10*v-120+20*v,480,.5,'#DDE6EC');put(43,y-123+10*v,str(v),9)
 for k,col in [('offset',rust),('residual',teal)]:
  c.setStrokeColor(C(col));c.setLineWidth(1.4)
  pts=[(66+j*20.6,y-120+1000*min(.13,abs(float(a[k])))) for j,a in enumerate(r)]
  for j,(x,b) in enumerate(pts):
   if j:c.line(*pts[j-1],x,b)
   c.setFillColor(C(col));c.circle(x,b,1.8,fill=1,stroke=0)
   if k=='offset' and j%4==0:put(x-3,y-135,str(j),8)
 y-=164
page(1,'每次只偏几厘米，地图会偏到哪里？','Study22    /    面向渐进式漂移与隐蔽错误闭环的自适应图优化及长期语义地图可信维护')
strip(['m0r0/0','m0r0/2','m0r0/4'])
p('布局 0 的第一轮回访。小车从起点出发，向前移动两次，再倒车返回。')
h('从上一轮漏检开始')
para('Study21 的旧日志中，121 个偏移 8 厘米的窗口全部漏检。固定平移门限为 12 厘米。现在把同向误差连续注入，也测试方向交替的情况，看看什么时候需要暂缓写图。')
tab(['证据层次|规模|用途','新采集 Gazebo 轨迹|12 条，204 个关键帧|获取轮式、激光和箱心观测','离线配对回放|7 种情形 × 30 个种子|比较 10 种处理策略','局部重算基准|12 条路线各重复计时|检查地图一致性与计算量'],[157,166,186])
para('先读第 2 至 4 页的公式和代码，再读第 5 至 7 页的实验结果。第 8 页给出复算步骤。附录以源文件行号排版，可与复现包对照。')
end('研究范围为已知回访时刻的短图串联。长期部分使用合成扰动，未在真实机器人上长期运行。')
page(2,'一次回访如何变成一张小图','从 raw/m0r0 开始。目录 0 至 16 共 17 帧，相邻回访共用端点。')
h('01    仿真采集')
para('三种房间布局各独立启动四次。改变起点、行进距离和转角，奇数路线增加货架。每次做四轮往返。每轮五个关键帧，首尾之间的候选闭环由激光配准产生。')
code('0 -- 1 -- 2 -- 3 -- 4 -- 5 -- 6 -- 7 -- 8 ... 16\n|___________________|___________________|')
h('02    用其他观测预测闭环')
para('graph.py 将每个节点表示为平面位置和航向，固定首帧。轮编码器与相邻激光配准提供两组运动约束，RGB-D 对同一个静态红箱的观测共享一个二维地标变量。先不加入候选闭环，求出末端预测。')
code('base = fit(e, o, {})\ndelta = z - base[-1]')
para('e 是四段运动，o 是五帧箱心观测，z 是起点到终点的激光闭环。delta 前两项为米，最后一项为弧度。回访转角小，本实现不处理跨越正负圆周的角度跳变。')
h('03    生成可比较的序列')
para('每个种子固定一条底层路线，随机抽取 24 个窗口，用相同观测和噪声比较策略。窗口编号 5 至 18 施加扰动，其他窗口用来观察正常表现和故障后的恢复。')
end('仿真真值仅用于评分。扰动施加在估计闭环上，未修改摄像头和激光的原始文件。')
page(3,'让门限随观测质量变化','policy.py    /    先看 evidence，再跟进 Monitor.step。')
h('第一步    /    估计本轮平移误差的尺度')
code('sigma = clip(0.008 + 0.45 * motion + 0.25 * scatter, 0.012, 0.055)\nu = delta[:2] / sigma')
para('motion 是四段轮式与激光平移差的中位数。scatter 是箱心投影到同一坐标系后，距中位中心的距离中位数。尺度限制在 1.2 到 5.5 厘米。它是人工设计的质量指标，未校准为概率标准差。')
h('第二步    /    三种报警条件取并集')
tab(['条件|代码中的判断|作用','单次异常|向量长度 > 3.5 或转角差 > 0.07 rad|捕捉突变','滑动窗口|最近至多 5 项向量和除以根号项数 > 4.4|至少 3 项','累计异常|累积向量每轮收缩 1.15，长度 > 6|触发后清零'],[104,302,100])
para('例子：三个窗口都向右偏 4 厘米，尺度为 1.5 厘米。单次得分 2.67 尚未报警，三个向量同向相加后除以根号 3，得到 4.62，超过窗口门限。方向交替则可能抵消。')
h('第三步    /    尚未报警也可以降低权重')
code('s = 1 / (1 + (norm(u) / 2.5)**2)\nweight = 0 if alarm else s**2')
para('求解器用权重的平方根乘闭环残差。这里的开关在求解前计算，没有把开关作为图中的未知变量联合估计。')
end('代码简写中的 clip 表示限制上下界，norm 表示向量长度。完整实现见附录 policy.py。')
page(4,'跟着一条渐进漂移看报警过程','慢漂移从 0.5 厘米开始，每轮增加 0.5 厘米，最后达到 7 厘米。')
lineplot('slow')
h('为什么故障消失，报警还在继续')
para('本例在第 19 个编号窗口停止注入，当前残差已降到约 1.77 厘米，但滑动得分仍为 8.39。直到编号 22，窗口得分才回到 4.4 以下。每次检测都使用过去的信息，因而不能立刻忘掉历史异常。')
h('第一次报警时回退哪些内容')
code('start = max(0, j - 4)\nlogs[mode][start:j] = undo[start:j]')
para('进入报警状态时，当前窗口不采纳闭环。同时取出前四个窗口各自排除闭环后的缓存解，替换原来的相对运动和箱心投影。持续报警期间不反复回退。最后依次复合位姿并评价修复后的轨迹。')
para('这是回顾性纠错。表中的末端误差反映回退后的结果，不能视为报警之前每个时刻的在线精度。策略可能撤销此前正确的闭环，因此还要统计误报与回退次数。')
end('练习    /    打开 results/events.csv，筛选 slow 和编号 18 至 22，逐列对照 instant、win 与 alarm。')
page(5,'同一批数据下，哪一步起了作用？','表中为每条 24 窗口序列结束时的平均平移误差，单位毫米。数值越小越好。')
names=['普通最小二乘','Huber','固定 12 cm','固定尺度组合','单次判定','再加滑动窗口','再加累计判断','组合＋回退','组合＋软降权','完整自适应']
modes=['plain','huber','fixed','constant','instant','window','combined','no_switch','soft_only','adaptive']
tab(['处理方式|渐进|持续 4 cm|持续 8 cm|高噪声']+
 [name+'|'+ '|'.join(f"{float(data(s,m)['final'])*1000:.1f}" for s in ['slow','steady','eight','noisy']) for name,m in zip(names,modes)],[156,76,101,103,74])
para('固定尺度组合把尺度恒定为 1.8 厘米。固定门限还检查 0.07 弧度的航向差。Huber 对各标准化残差分量使用尺度 2，本组结果与普通优化非常接近。')
para('渐进组从单次判定到加入滑窗，末端误差由 206.63 降到 109.67 毫米。再加累计判断没有额外改善。加入回退后降至 53.46 毫米，最后加入软降权为 51.30 毫米。')
para('完整策略下，渐进组的平均箱心投影误差从固定门限的 176.11 降至 42.68 毫米。超过 10 厘米的窗口从 52.36% 降至 7.64%。此处按窗口计算，不是激光点比例。')
end('所有消融使用配对观测。固定尺度组合与组合判定可比较尺度影响，其他组件须按相邻组逐一比较。')
page(6,'检出率和误报率要一起读','每个故障条件有 420 个异常窗口和 300 个正常窗口。无故障条件各有 720 个正常窗口。')
tab(['条件|异常窗口检出率|正常窗口误报率|末端误差']+
 [label+'|'+(f"{float(a['recall']):.2%}" if a['recall'] else '无异常')+
  f"|{float(a['fpr']):.2%}|{float(a['final'])*1000:.2f} mm"
  for label,a in [(l,data(s,'adaptive')) for l,s in zip(
    ['无注入','渐进 0.5 至 7 cm','同向 4 cm','交替正负 6 cm','同向 8 cm','同向 16 cm','噪声放大 2.8 倍'],
    ['clean','slow','steady','flip','eight','step','noisy'])]],[152,125,131,98])
h('检出一次与持续检出含义不同')
para('渐进故障的 30 条序列均至少报警一次，但只有 221/420 个异常窗口报警。首次报警平均延迟 6.57 个窗口，从注入起点按零开始计。8 厘米组全部检出，故障结束后有 86 个正常窗口仍报警。')
h('统计分析    /    同一路线上的随机种子会共享观测')
para('先在每条底层路线内平均配对差，再对 12 条路线等权统计。渐进组固定门限减完整策略的平均差为 417.54 毫米，按路线重采样一万次的 95% 区间为 397.46 至 437.84 毫米。12 条均改善，双侧符号检验原始 p 为 0.000488。')
end('只有三种布局，未校正多重比较。表格按种子平均，配对检验按路线平均，数值会略有差异。')
page(7,'追加验证：什么时候解除报警？','新随机种子 23000 至 23029，仍复用原有 12 条底层路线。此页不替换主实验成绩。')
para('上轮处于报警状态时，如果当前平移得分低于 2 且航向残差小于 0.07 弧度，就先清空历史，再处理当前观测。程序不读取故障结束时刻。')
tab(['场景|原检出数|新检出数|原误报数|新误报数','渐进漂移|223|218|75|4','同向 4 cm|359|321|42|1','同向 8 cm|420|420|85|0','同向 16 cm|420|420|116|3','高噪声|无异常|无异常|4|4'],[128,95,95,95,95])
para('解除规则在 8 厘米组消除了这批误报，但 4 厘米组损失 38 次检出。16 厘米组末端误差由 53.61 升至 59.54 毫米。因此保留两套规则，单独评价恢复速度与漏检。')
h('局部重算基准    /    固定末四个窗口发生偏移')
para('每条路线的四个实测窗口循环六次。前 20 个窗口保存子图和位姿，末四个注入 8 厘米错误。指定修复范围后，比较从检查点重算四个窗口和从头重算 24 个窗口，两者均剔除末四条闭环。')
para('每条路线交替计时三次，先取路线内中位数，再取 12 条路线中位数。本机局部 15.77 毫秒，全量 99.21 毫秒。12 组对应点和箱心完全一致。计时不含检测、磁盘读写和前端提取。')
end('这个基准使用已知修复边界和缓存前缀。结果不能直接推断全局非线性图优化的加速倍数。')
page(8,'复算与阅读代码的顺序','解压后在根目录操作。想保留原始计时记录，先复制 results 目录。')
h('01    找到上一轮的漏检')
code("""awk -F, '$3==0.08 {n++; hit+=$4} END {print n,hit}' previous.csv
bash replay.sh""")
para('第一条命令输出 121 和 0。第二条命令从本次原始观测开始运行。上一轮偏移方向和发生次序不同，两轮不能直接做配对检验。当前结果以 summary.csv 为准。')
h('02    找到 8 厘米组，并核对一条序列')
code("""grep '^eight,' results/summary.csv
grep '^slow,' results/events.csv
grep '^slow,fixed,' results/paired.csv""")
para('按顺序查看 policy.py 的评分、experiment.py 的配对循环、graph.py 的残差和 rollback.py 的缓存前缀。摘要文件中的长度单位是米，换算毫米需乘 1000。')
h('03    修改参数前先写下你的预测')
para('在副本中把 Monitor 的最大窗口长度从 5 改为 3，保持注入方式和种子不变。先猜测报警结束会不会提前，再比较渐进组的检出率、误报率和末端误差。把这次比较标为探索性调参。')
para('复现环境与新采集方法见 README.md。正文记录这次运行的数值，重新采集后请以新生成的数据为准。')
end('附录左侧是原文件行号，+ 表示排版续行。原始传感器与场景依赖随复现包提供。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'源码附录    /    Study22 图优化、回滚、统计与复算脚本')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study22    /    '+name)
c.save()
