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
c=Canvas('Study31.pdf',pagesize=(596,842))
c.setTitle('Study31｜多假设重定位与主动消歧导航')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 31',9,teal);put(489,794,'2026-12-27',9,muted)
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
for name in ["hypotheses.py","navigate.py","score.py","risk.py","run.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
from score import read
total=8+len(pages)
data=list(csv.DictReader(open('summary.csv')))
def strip(keys):
 global y
 for j,(k,label) in enumerate(keys):
  x=42+j*174;c.drawImage('raw/'+k+'.png',x,y-117,164,123)
  put(x,y-135,label,9)
 y-=163
page(1,'两种方向都像真的，小车该往哪边走？','Study31    /    面向几何对称与感知退化环境的多假设重定位及主动消歧导航')
strip([('8/screen/look0','01   遮挡下只认出一个参考物'),('8/screen/look1','02   转向后看到三个参考物'),('8/screen/final','03   绕障并确认高红柱')])
h('种子 8    为什么看见红柱还要继续观察？')
para('第一帧里有高红柱，但它是待寻找的物体，不能同时拿它证明自己在哪。小车只认出一个可用地标，于是顺时针转动约 32 度。新视角提供了三个地标，机器人接受位姿并出发。')
h('相同的首帧信息限制，平均需要几次观察？')
for label,v in [('固定转向',2.5),('主动选角',2.)]:
 put(42,y,label,11);box(148,y-2,320,13,light);box(148,y-2,v*100,13,teal);put(486,y,v);y-=31
para('两组都完成 12/12 次寻物。主动组选角平均少用 0.5 帧，定位阶段少用约 2.07 仿真秒。遇到完全对称又没有语义线索的情况，系统会停止前进。')
p('02–04    理解候选、门限与转向策略。','05–07    对照在线任务、历史回放与失败边界。','08    动手复现。第 9 页起为核心源码。')
end('实验范围    /    Gazebo Classic 与 ROS 2。132 轮在线任务，11 个条件，12 个配对种子。')
page(2,'为什么会出现 180 度反向定位？','沿用 Study30 的矩形房间    /    横向边界 −2.35 至 12.35 米，纵向边界 ±3.35 米')
h('把车和房间内物体一起绕中心旋转半周')
code('x2 = 10 - x\ny2 = -y\nyaw2 = yaw + np.pi')
para('旋转后墙面完全重合。如果没有可用身份信息，两台车在各自局部坐标系中会看到相似的雷达轮廓。只依靠点到墙面的距离，无法确定哪一端是真实起点。')
r=read(Path('raw/0/active/run.json'))['events'][0]['C']
box(42,y-174,512,174,'#EDF5F4')
c.setStrokeColor(C(muted));c.rect(84,y-168,355,161)
for j,z in enumerate(r[:2]):
 x,v,t=z['p'];xx=84+24.15*(x+2.35);yy=y-87.5+v*24
 col=[teal,rust][j];c.setFillColor(C(col));c.circle(xx,yy,5,fill=1,stroke=0)
 c.setStrokeColor(C(col));c.setLineWidth(2);c.line(xx,yy,xx+26*np.cos(t),yy+26*np.sin(t))
 put(xx-12,yy+15,chr(65+j),11,col)
y-=200
tab(['候选|X / 米|Y / 米|航向 / 度|墙面支持率|综合评分']+[f"{chr(65+j)}|{z['p'][0]:.3f}|{z['p'][1]:.3f}|{np.degrees(z['p'][2]):.2f}|{z['wall']:.2%}|{z['score']:.3f}" for j,z in enumerate(r[:2])],[60,77,79,94,101,101])
para('上图与表格取自种子 0 主动组首帧，短线表示车头方向。两者墙面支持率相同，但蓝柱位置更支持 A。此时仅有一个身份，系统仍需复核。')
end('镜像对照采用独立启动的仿真。真值仅用于场景核查与评分，未交给位姿选择函数。')
page(3,'把雷达与语义变成候选评分','hypotheses.py    /    从 candidates 到 decide，按下面三个步骤读代码')
h('第一步    同时保留多个方向')
para('把雷达点云裁到指定视场，利用平直墙面的局部连线估计主轴。四倍角求平均后，每隔 90 度生成一个方向。分别用墙面投票和可见地标给出平移初值，再用 Cauchy 损失拟合墙面。')
para('对拟合结果显式生成半周旋转对应解，过滤房间外的候选。相距小于 0.18 米且航向差余弦大于 0.99 的近似重复解只保留最高分。')
h('第二步    看墙面支持率和最大地标残差')
code('wall = np.mean(residual(p) < .05)\nerr = max(errors, default=99.)\nscore = wall + .65*np.exp(-(err/.16)**2)')
para('wall 是距已知墙面 5 厘米以内的点所占比例。err 是蓝柱、绿柱、矮红柱中可见地标的最大位置残差。得分可超过 1，不能把它当作概率。')
h('第三步    证据足够才允许前进')
tab(['条件|本轮经验门限','候选与身份|至少两个不同候选，至少两个参考物身份','几何支持|最高分候选的墙面支持率大于 42%','语义一致性|最大语义残差小于 0.16 米','唯一性|第一名比第二名高出 0.18 分以上'],[135,377])
end('未同时通过时继续转向或拒绝前进。门限未在独立建筑或实体车上标定。')
page(4,'让小车主动选择下一个观察方向','action 函数    /    优先观察能让候选预测出现差异的方向')
h('候选动作如何生成？')
para('从左右各 0.32、0.56、0.85 弧度的六个转角中选择。累计编码器转角绝对值限制在 1.35 弧度内。对前四个位姿分别预测转动后哪些参考物落在相机中心左右 0.51 弧度内。')
code('value = 2*visible + .35*diversity - .45*abs(turn)')
para('visible 是首选位姿预期可见的参考物数。diversity 将其他候选的可见性预测与首选逐项比较，累加不同项数。最后一项惩罚大角度转动。它用几何视角近似可见性，没有预测真实遮挡。')
h('三个对照如何保证起点一致？')
tab(['方法|观察规则','passive|只判断首帧，证据不足便停止','fixed|依次相对转动 +0.48、−0.96、+0.69 弧度','active|每次根据当前候选重新计算转角'],[100,412])
para('三组在首帧人为只保留最多一个参考物。两地标门限使被动组必然拒绝，因此固定转向才是检验选角价值的主要基线。主动组每帧重新求解，没有累积历史概率。')
para('接受后使用局部雷达点拟合已知半径的障碍，选择绕行点，按编码器行驶。看到高柱才做视觉微调。未能在四次观察中通过门限则停止，只允许原地旋转。')
end('视场限制同时作用于重定位和起始探障。保存的 scan 文件为完整扫描，求解前再裁剪。')
page(5,'在线任务结果    分清拒绝与寻物失败','每组 12 次    /    次数列为计数，耗时为包含拒绝轮的平均仿真秒数')
labels=['正常输入','首帧受限，不转向','受限，固定转向','受限，主动选角','120 度，主动','窄走廊，主动','遮挡板，不转向','遮挡板，主动','语义缺失','语义持续偏移','镜像且语义缺失']
tab(['条件|定位合格|拒绝|首达|最终|观察数|总耗时']+[f"{l}|{r['ok']}|{r['reject']}|{r['direct']}|{r['final']}|{float(r['views']):.2f}|{float(r['time']):.2f}" for l,r in zip(labels,data)],[145,72,51,51,51,70,72])
para('定位合格要求平面误差不超过 15 厘米且航向误差不超过 5 度。首达与最终分别在微调前后检查高柱身份及 0.80 至 1.30 米真实中心距。拒绝轮不计到达成功。')
para('默认雷达视场为 180 度。120 度组、窄走廊组沿用首帧受限设置。窄走廊宽度从 6.70 米收至 5.10 米。语义缺失及镜像组用 120 度视场。遮挡板组由 Gazebo 实体模型遮挡图像，没有人为删减首帧身份。')
para('持续偏移组给定位参考物加上共同的 0.75 米误差。后三组各 12 次均拒绝前进。这个结果体现保守性，不能说系统已经恢复了定位或完成了任务。')
end('定位和误差详情在 trials.csv。所有已接受的位姿均通过本轮阈值，不表示真实误接受率为零。')
page(6,'重放旧点云    先看首选，再看门限','archive.csv    /    Study30 激光组的 12 份原始点云，同一输入裁出四档视场')
arc=list(csv.DictReader(open('archive.csv')))
def count(f,m,k):return sum(int(x[k]) for x in arc if x['method']==m and int(x['fov'])==f)
tab(['视场|旧算法合格|旧算法反向|新首选合格|通过门限且合格']+['|'.join(map(str,[f,count(f,'old','ok'),count(f,'old','flipped'),count(f,'top','ok'),count(f,'gate','ok')])) for f in [360,270,180,120]],[60,105,105,109,133])
para('反向定义为航向误差大于 150 度。旧方法只用雷达，新方法还读取同一轮相机的检测结果。该比较同时改变了候选生成和输入证据，不能将差异全部归因于多假设策略。')
h('为什么首选正确，系统却拒绝？')
para('每档有两次没有足够身份通过门限。门限保护有代价。180 度离线消融中，正常观测全部首选正确，严格规则只接受 10 次。删除身份、施加共同偏移或交换蓝绿编号时，严格规则全部拒绝。')
h('对照镜像场景，检查排序偏差')
para('语义缺失时原场景首选 12 次都对，镜像场景首选却 12 次都反向约 180 度。两组首帧平均分差都是零。候选并列时，程序的排列顺序可能在单侧测试中碰巧占优。')
para('镜像操作同时变换车、柱子与障碍，关闭定位语义输入，仅测试拒绝。最初 12 次镜像调试没有变换起点，已排除并重跑。验证脚本检查每对真值位置和方向。')
end('回放与消融复用历史记录，不计入 132 次在线任务。风险消融结果见 risk.csv。')
page(7,'主动选角节省了多少观察时间？','12 对起点    /    差值取主动组减固定组，负值表示用时或观察次数更少')
tab(['指标|固定|主动|配对平均差及 95% 区间','观察数|2.50|2.00|−0.50  [−0.75, −0.25]','定位阶段 / 秒|5.91|3.83|−2.07  [−3.07, −1.09]','任务总时间 / 秒|22.54|20.03|−2.52  未计算区间','确认到达|12/12|12/12|0'],[125,76,76,235])
para('定位阶段从任务起点计至最后一张定位 RGB 图像的时间戳。它包含转向与图像等待，并非处理器计算时间。对种子配对差做 5,000 次有放回抽样，报告均值的百分位区间。')
para('主动组在 10 个种子上定位阶段更短，另外 2 个更长。双侧符号检验 p = 0.0386，未校正多重比较。样本范围只涵盖本项目的起点、地图及仿真设置。')
h('物理遮挡测试给出的证据更有限')
para('遮挡板下，不转向时 10/12 到达，主动选角时 12/12 到达。仅两个配对不同，双侧检验 p = 0.50。应报告观察到的差异，不足以断言该方法普遍提高成功率。')
h('可用于大创报告的实验表述')
para('在首帧地标受限且具有矩形对称性的仿真环境中，主动选角与固定转向均完成全部配对任务，主动选角减少了平均观察次数。对称镜像测试显示，几何得分并列时存在方向误判风险，拒绝机制可阻止车辆带着未确认位姿前进。')
end('后续验证应加入未参与门限设计的建筑、非矩形空间、同类目标及真实深度噪声。')
page(8,'如何亲手复现并检查一个候选？','解压后在工程目录执行。Ubuntu、ROS 2、字体及依赖见 README.md。')
h('第一步    先用现有记录复算')
code('bash replay.sh\nhead -12 summary.csv')
para('程序会重算旧点云、评分和风险消融，逐一核对 298 个定位视角的候选，再生成本教材。原始参数下应有 132 个任务记录和 12 对通过真值检查的镜像起点。')
h('第二步    对照同一地点的两个方向')
code("import json\nf = open('raw/0/active/run.json')\ne = json.load(f)['events'][0]\nfor h in e['C'][:2]:\n    print(h['p'], h['wall'], h['score'])")
para('把文件名中的 active 改成 lost，然后再改成 mirror。查看分差接近零时，排序第一的候选是否仍然可信。')
h('第三步    运行一轮遮挡实验')
code('source env.sh\nROS_DOMAIN_ID=79 /usr/bin/python3 navigate.py 8 screen demo')
para('使用可用的 X 显示器和空闲 ROS 域。检查 demo/8/screen 的 look0、look1 与 final 图像。查看 run.json 中的 obs 和 used，前者来自原始检测，后者是实际用于定位的身份。')
para('整批复现请在新副本执行 run.sh、screen.sh、mirror.sh，最后执行 replay.sh。仿真存在调度波动，重新运行后请以新统计为准。')
end('第 9 页起为核心源码，左侧数字是行号，+ 表示排版续行。完整工程见压缩包。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'核心源码    /    对照复现包中的同名文件')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study31    /    '+name)
c.save()
