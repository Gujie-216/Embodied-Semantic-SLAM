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
c=Canvas('Study19.pdf',pagesize=(596,842))
c.setTitle('Study19｜失效地图重建与跨会话恢复')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 19',9,teal);put(489,794,'2026-12-25',9,muted)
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
  c.drawImage('data/'+key+'/final.png',42+i*172,y-120,168,126)
 y-=145
def bars(data):
 global y
 for label,v in data:
  put(42,y,label,10);box(170,y-2,300,11,light);box(170,y-2,300*v,11,teal)
  put(483,y,f'{v:.1%}',10);y-=24
 y-=12
pages=[]
for name in ["engine.py","collect.py","evaluate.py","drift.py","repair.py","stress.py","run.sh","replay.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
total=8+len(pages)
def clouds():
 global y
 for i,title in enumerate(['旧图注入偏移','重建后的局部地图']):
  x=42+i*260
  put(x,y,title,11,teal);box(x,y-151,251,138,'#F0F5F6')
  for j,col in [(0,rust),(1,teal)]:
   if i and j==0:continue
   pts=np.load(f'data/m0r3/{j}/map.npz')['cloud']
   c.setFillColor(C(col))
   for a,b in pts[::2]:
    c.circle(x+45+15*(a+(.30 if not j else 0)),y-80+17*b,.75,fill=1,stroke=0)
 y-=174
page(1,'重启后，机器人该相信哪张地图？','Study19    /    基于跨会话独立参考与失效地图自主重建的长期鲁棒语义 SLAM')
strip(['m0r3/0/0','m0r3/1/0','m0r3/2/4'])
p('同一布局的建图、环境改变后重访、再次重启。中间黄色物体换了位置。')
h('先看结论')
para('在 12 条跨会话链中，冻结地图只通过 3 条。用两根已标定的彩色标柱定位，再按验证误差选择地图，通过了 12 条。每次直接重建也通过 12 条，择优方法减少了 3 次地图替换。')
tab(['证据来源|规模|可以回答的问题','Gazebo 新采集|36 次启动|能否保存、恢复和更新局部地图','同批观测回放|12 组配对|哪一步改善了结果','合成长期压力测试|30 条序列|确认速度与误写如何取舍'],[153,119,234])
para('这是一套带人工标柱的局部建图实验。仿真中进程确实重启，但长期部分是拼接与注入。没有在真实机器人上连续运行数月，也没有重建整栋建筑。')
end('学习路线    /    第 2 至 4 页跟踪一次重建，第 5 至 7 页复核数据，第 8 页动手复算。')
page(2,'把一次实验拆成三个独立进程','从 data/m0r3 开始。m0 是地图编号，r3 是环境变化与旧图偏移同时发生。')
h('会话 0    /    初次建图')
para('程序启动 Gazebo，读取两帧激光点云并合并，在 map.npz 保存局部点云 cloud 和黄柱位置 obj。退出 Python 和仿真服务，下一次不沿用内存变量。')
h('会话 1    /    带着旧图返回')
tab(['条件|货架与黄柱|历史几何和语义坐标|次数','r0|不变|不变|3','r1|增加货架，黄柱换位|不变|3','r2|不变|X 加 0.30 米|3','r3|增加货架，黄柱换位|X 加 0.30 米|3'],[80,184,170,68])
para('黄柱中心 Y 从 0.28 米改到负 0.34 米。载入旧图后才施加偏移，原文件保留不动。每张布局每个条件一次，起点随条件及会话改变，因此条件与起点没有完全解耦。')
h('会话 2    /    重启检查')
para('不再注入新偏移，读取会话 1 的文件。12 次均保留上次点云和对象记录。新视角平均失配率 1.02%。每次先在原位采三帧，再直行约 12.7 厘米采两帧。')
end('每个会话 5 帧，共 180 帧。第 0、1 帧建候选图，第 2 帧选择，第 3、4 帧留作测试。')
page(3,'两根标柱怎样给出独立坐标？','打开 engine.py 中的 project。先理解相机看到什么，再看地图怎么更新。')
strip(['m1r1/0/0','m1r1/1/0','m1r1/1/4'])
h('01    用颜色和深度找标柱')
para('青色和品红色标柱的前表面中心已标定在 X 为 7.475 米、Y 为正负 0.9 米处。黄柱是待记忆对象。三个颜色分别取有效像素，利用深度和焦距反投影到车体平面。')
code('local = [depth, depth * (319.5 - u) / FX]\nd = cyan - pink\nyaw = atan2(d[0], d[1])\np = [7.475, 0] - rot(yaw) @ ((cyan + pink) / 2)')
h('02    理解减号')
para('两柱中点的世界坐标已知。相机测出的是从车到中点的向量。把向量转到地图坐标后，从中点坐标减去它，就得到车的位置。黄柱则用加法从车的位置推回世界坐标。')
para('标柱少于两根或间距偏离 1.8 米超过 6 厘米，程序拒绝估计。在线脚本此时终止本次写图，尚未实现自动寻找另一组标柱。独立性来自外部标定，两柱仍共用相机。')
end('真值用于评分。已知的标柱坐标属于额外基础设施，未标定的自然场景不能直接套用。')
page(4,'用第三帧决定是否替换地图','示例 m0r3    /    锈色为注入偏移的旧图，绿色为当前观测生成的新图。')
clouds()
h('什么是失配率')
para('对当前扫描中的每个点，在参考地图找最近点。距离超过 10 厘米记一次失配。失配点数除以当前点数得到比例，越低越好。这个比例只检查当前扫描到地图的方向。')
code('before = change(old, test)\nafter = change(proposal, test)\nreplace = before > .032 and before-after > .022 and after < .04')
a=json.loads(Path('data/m0r3/1/online.json').read_text())
para(f"这一轮，旧图失配率为 {a['before']:.2%}，候选图为 {a['proposal']:.2%}。旧图超过 3.2%，改善超过 2.2 个百分点，新图低于 4%，所以替换。前进后留出帧的失配率为 {a['test']:.2%}。")
para('黄柱位置单独更新。旧值相差不足 12 厘米就保留。否则等待连续两次新观测相距不超过 7 厘米，再取平均。先写临时文件，最后替换本会话的地图文件。')
end('输出是当前可见局部子图的整份替换。没有拼接不可见房间，也没有做全局位姿图优化。')
page(5,'重建是否必要？先看四组配对结果','第一次重访的 12 组观测。各方法共享原始扫描，只有择优方法在采集进程中实际保存。')
h('联合通过需要同时满足三个条件')
para('对留出的两帧分别做激光配准，统一从 (5.2, 0, 0) 开始。两帧中较大的平移误差低于 15 厘米，黄柱位置误差低于 12 厘米，且两帧平均失配率低于 5%。')
s=rows('summary')
tab(['方法|通过|失配率|车位误差|黄柱误差']+
 [f"{label}|{a['ok']}/12|{float(a['loss']):.2%}|{float(a['pos'])*1000:.2f} mm|{float(a['obj'])*1000:.2f} mm" for label,a in zip(['冻结旧图','仅更新语义','每次重建','择优重建'],s)],[115,70,94,115,110])
h('为什么只更新语义还不够')
para('在 m0r1，黄柱误差从约 620 毫米降至 2.24 毫米，但旧图仍缺少新货架，失配率为 9.31%。所以即使黄柱位置正确，整张局部地图仍未达标。')
h('论文中如何解释')
para('择优组与冻结组配对后，9 组改善、3 组持平，双侧精确符号检验原始 p 为 0.003906。与每次重建相比，12 组全部持平。择优组替换了 9 次，减少的是替换次数，两种策略都需要生成候选图。')
para('只有三种布局，同布局的条件存在相关性。检验仅作探索性描述，未做多重校正。毫米结果是理想颜色和深度仿真下的测量，不能外推到真实相机。')
end('注意区分表中的车位误差与标柱直接定位误差。前者来自留出帧的激光配准。')
page(6,'独立参考也会失效','离线压力测试    /    drift.py 检验共同漂移，repair.py 检验单帧污染。')
h('实验 A    /    旧点云和定位初值一起平移')
para('按正负 X 方向分别平移，比较配准结果和标柱位置。两者相距超过 15 厘米就报警。每档 12 条链乘两个方向乘两帧，共 48 次检查，来自同一批观测。')
tab(['偏移|0 cm|10 cm|20 cm|30 cm|45 cm','独立标柱报警|0|0|48|48|48','标柱也偏移时报警|0|0|0|0|0'],[168,66,70,70,70,66])
h('实验 B    /    候选图为何会藏着错误点')
para('把一帧点云平移 30 厘米。合并后，新图同时包含真点和错点。只从当前扫描向新图找近邻，真点就能覆盖当前扫描，错点可能没有受到惩罚。')
para('追加方法对三帧逐对计算两个方向的失配，取较大值。至少有另一帧与它的失配低于 4% 才能参与重建。评分要求留出帧失配和反向失配都低于 5%。')
tab(['污染位置|无污染|第 1 帧|第 2 帧|第 3 帧|全部','原选择方法|12/12|3/12|3/12|3/12|0/12','双向投票|12/12|12/12|12/12|12/12|0/12'],[124,78,78,78,78,76])
para('反向评分利用注入前的第 3 帧，属于离线诊断。投票改变了候选生成与决策，不能把提升全部归因于单个阈值。全部漂移时仍需另一种外部参考。')
end('遮掉青色像素后，12 组都拒绝估计。缺少标柱时保留旧图也可能留下已经过时的环境信息。')
page(7,'自适应确认能兼顾速度和误写吗？','区分两种测试。上半页使用实测激光，下半页使用合成的辅助观测。')
h('实测扫描回放    /    对前两帧黄柱位置加 42 厘米偏移')
code('support = sum(distance(scan, x) < 0.13) >= 3\nk = 2 if support else 3')
para('这是流程简写。若候选点附近有至少三个激光点，等两帧确认，否则等三帧。每组 12 条链、每条 5 帧。误写统计错误提交，错误帧还包括等待更新时的过期状态。')
tab(['策略|单帧|两帧|三帧|自适应','误写次数|12|12|0|0','错误帧数|24|33|36|27'],[137,90,90,90,100])
para('错误连续三帧时，自适应组仍误写 12 次。该方法只在回放中验证，正式在线会话使用固定两帧确认。')
h('长期合成测试    /    30 个随机种子，每条 60 次访问')
bars([('单帧',.890278),('两帧',.851389),('三帧',.832963),('自适应',.883704)])
para('每次访问 6 帧，按 35% 概率切换物体位置，随机注入 0 到 3 帧异常。辅助距离由真值加噪声模拟。自适应每条平均误写 4.40 次，单帧为 21.97 次，三帧为 4.20 次。条形图显示逐帧正确率。')
end('合成测试共有 10,800 个时刻。重复使用实测坐标并生成噪声，不能折算为真实的长期运行时长。')
page(8,'亲手复算并核对一次重启','在解压目录打开终端。先复算保存的观测，重新采集请另建目录。')
h('01    不启动 Gazebo 也能复算')
code('bash replay.sh\ncat results/summary.csv\ngrep m0r3 results/sessions.csv\ncat data/m0r3/1/online.json')
para('evaluate.py 在临时目录按顺序重建，逐项核对 36 份在线记录和点云数组。drift.py、repair.py、stress.py 分别生成漂移、候选筛查与长期结果。book.py 排版当前实验手册，重采成绩以新 CSV 为准。')
h('02    自己检查地图里究竟保存了什么')
code("""/usr/bin/python3 - <<'PY'
import numpy as np
for k in range(3):
    m = np.load(f'data/m0r3/{k}/map.npz')
    print(k, m['cloud'].shape, m['obj'])
PY""")
para('比较第 1、2 次重访的 obj。数值相同只能说明最后结果一致。进一步打开 collect.py，找到 previous 和 process，再到 engine.py 找到 np.load，才能确认新进程确实读取了上一版。')
h('03    重新采集与报告边界')
para('按照 README.md 准备 Gazebo Classic 和 ROS 2 Humble，运行 bash run.sh。研究范围是受控的局部激光建图与语义关联。下一步应随机化起点与条件，增加独立场景，并在标柱失效时测试恢复策略。')
end('附录左侧标出原文件行号，+ 表示排版续行。继承的传感器与场景模块包含在复现包中。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'源码附录    /    Study19 实验与复算脚本')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study19    /    '+name)
c.save()
