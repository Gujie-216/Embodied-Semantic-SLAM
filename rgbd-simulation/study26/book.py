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
c=Canvas('Study26.pdf',pagesize=(596,842))
c.setTitle('Study26｜多目标联合优化与可信地图维护')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 26',9,teal);put(489,794,'2026-12-26',9,muted)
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
for name in ["study.py","solver.py","prior.py","report.py","verify.py","run.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
from report import read,get,modes
total=8+len(pages)
a=read('summary')
def stat(s,m,k,d='tum'):
 return float(get(a,scene=s,mode=m,dataset=d)[0][k])
def matrix(s,d='tum'):
 tab(['方法|目标 mm|轨迹 mm|命中率|触发移动|误改']+[m+'|'+'|'.join(f'{stat(s,m,k,d):.2f}' for k in ['mm','ate'])+f"|{stat(s,m,'success',d):.2%}|{stat(s,m,'hit',d):.0f}|{stat(s,m,'false',d):.0f}" for m in modes],[94,90,92,85,84,67])
page(1,'箱子搬走后，机器人还会去旧位置吗？','Study26    /    面向语义任务精度的可观测性驱动多目标联合优化与可信地图维护')
h('先看任务结果，再拆开算法')
para('假设机器人记住三个物体。行程过半，其中一个物体移动了 60 厘米，识别器还会把相邻目标的编号弄混。在最后一个位置不给机器人看物体，让它根据记忆给出目标相对于自己的三维坐标。')
h('混合条件下的目标误差   /   毫米，越短越好')
for m,label in zip(modes,['仅位姿与中位数','普通联合优化','等权双窗口','冻结地图分段','双窗口','加强复核']):
 v=stat('mixed',m,'mm')
 put(42,y,label,10);box(148,y-2,320,12,light);box(148,y-2,1.3*v,12,teal if m=='guarded' else muted);put(482,y,f'{v:.2f}');y-=25
y-=10
para('双窗口的误差最低。加强复核把静止目标误改从 67 次降到 4 次，代价是平均误差增加 4.01 毫米，并少触发一次移动更新。两者的 15 厘米命中率均为 94.76%。')
h('阅读顺序')
p('02    数据与实验分组                03–04    联合优化与地图更新','05    模块消融与任务结果          06    配对区间与失败案例','07    Gazebo 红箱子回放            08    复现与论文写作','09 起    核心 Python 源码与运行脚本')
end('证据范围    /    真实轨迹配合虚拟物体，以及历史仿真单箱回放。没有执行机器人导航。')
page(2,'把轨迹来源与目标来源分开','实验协议    /    先用开发扰动检查失败，再冻结复核规则，用新种子评估')
h('A    七条 TUM RGB-D 记录，三个虚拟目标')
para('沿用 Study25 的 ORB-SLAM3 位姿、SIFT 闭环与 ORB 复核点。以首帧真值为坐标基准布置三个目标。用真值生成局部观测，添加标准差为 2、2、6 厘米的三轴高斯噪声。优化器只收到估计轨迹、图边和观测。')
tab(['条件|改变了什么','clean|仅加入测量噪声','swap|每次以 15% 概率取下一个物体的位置，仍沿用原编号','move|从轨迹 60% 处开始，目标 0 沿首帧横轴移动 0.60 米','mixed|同时施加位置变化与编号错配'],[100,412])
para('没有模拟视野、遮挡及漏检。所有历史采样点都提供三个目标。末帧只留出语义观测，仍参与位姿优化。测量的是离线目标向量误差，不能解释成实际导航到达率。')
h('B    三种 Gazebo 布局，一个红箱子')
para('每种布局包含四段会话共 68 个位姿。使用历史箱子观测，分别回放原记录及人工污染记录。此处考查平面地图位置误差，不能和 A 组的末帧相对误差直接合并。')
para('A 组 7 × 4 × 20 × 6 = 3,360 条。B 组 3 × 21 × 6 = 378 条。种子 26000–26009 用于开发，26010–26019 用于评估。原始单箱记录只评一次。')
end('同一轨迹和种子的六种算法共享输入。更换噪声种子没有增加实地采集次数。')
page(3,'一步一步读懂联合优化','solver.py    /    把每个目标的三维坐标也放进待求解变量')
h('第一步    从机器人坐标转到地图坐标')
code('points = p[k] + mv(A[k], v)')
para('k 是观测对应的位姿编号。A 把相机坐标旋转到地图方向，p 是相机在地图中的位置。如果相机在 (1, 0, 0)，方向与地图一致，局部点 (0, 0, 2) 落在地图的 (1, 0, 2)。按目标编号分别取中位数初始化。')
h('第二步    把地图预测投回相机')
code('Y = tr(A[k])\npred = mv(Y, L[obj] - p[k])\nf = (pred - v) / sigma')
para('obj 选择对应地标。若深度方向误差为 6 厘米，除以 6 厘米后为 1。同样的误差出现在横向，除以 2 厘米后为 3。方向权重取自设定的传感器模型，真实设备仍需标定。')
h('第三步    让错配点少影响整张图')
code('d = np.sum(f*f, axis=1)\nweight = (1 + d/16)**(-0.5)')
para('语义代价为 16 log(1+d/16)。线性化时给残差和雅可比同时乘上 weight。位姿块由负转置旋转矩阵和预测点的反对称矩阵拼成，六维信息由加权雅可比转置乘自身得到。单个点最多给出三个独立约束。')
para('继承 Study25 的旋转几何先验和双开关。语义部分使用方向噪声模型，没有估计整张图的在线可观测秩。verify.py 用中心差分检查了 100 个随机位姿。')
end('理解关键    /    同一目标跨帧共享一个位置变量，因此错误关联也会反过来改变轨迹。')
page(4,'判断目标是否真的移动了','study.py 第 36–50 行    /    一次误检与持续位移怎样区分')
h('从旧地图得到一个位置参考')
para('先做一次鲁棒联合优化，把观测变换到地图系。每个目标前八次观测的逐坐标中位数作为旧位置。随后从第九次观测起，依次查看两个相邻的四帧窗口。')
code('a, b = np.median(z[t:t+8].reshape(2,4,3), axis=1)\nshift = np.linalg.norm(a-ref) > .32\nstable = np.linalg.norm(a-b) < .14')
para('第一窗口偏离旧位置超过 32 厘米，且两个窗口的中位数相距小于 14 厘米，双窗口方法便接受变化。窗口里可能一半是错配，单靠中位数仍会误判。')
h('加强复核的两个额外条件')
para('新窗口的八次观测中至少六次落在新中心 18 厘米内。旧窗口中至少五次落在参考位置 18 厘米内。任一条件不满足就继续扫描。')
code('keep[ix[:t]] = False\nchanges.append((int(j), t))')
para('通过后从本次重优化输入移除该目标的旧观测，其他目标保留。原始记录仍在文件中。每个目标最多切换一次，不支持多次往返。t 是切段起点，完整窗口至少还需要七次后续观测。')
h('为什么必须同时统计误改和触发？')
para('全部冻结能让误改为零，也会错过全部搬移。这里的触发只检查移动目标编号是否被更新，提前更新也计入。判断最终位置是否准确还要看坐标误差。')
end('动手练习    /    在开发组检查 changes 字段，找到一次触发后对照实际移动时刻。')
page(5,'混合故障下，谁更适合维护地图？','评估种子    /    每种方法 70 次回放，210 个目标查询，其中 140 个目标静止')
matrix('mixed')
h('先确认每个对照组改动了什么')
para('pose 只优化位姿，再对各目标取中位数。naive 用普通平方损失做联合优化。frozen 使用鲁棒损失但不切段。full 是带方向权重的双窗口方案，iso 将其三个方向统一设为 4 厘米。guarded 在 full 上增加一致点数量检查。')
h('逐项解释结果')
para('冻结分段时，轨迹误差为 162.32 毫米，低于加强复核的 166.52 毫米。但目标误差高达 165.82 毫米。单看轨迹精度，会选出较差的目标记忆方案。')
para('加强复核的 210 次查询中有 199 次落入 15 厘米内。140 个静止目标中有 4 个被误改。只比较成功率会漏掉 full 与 guarded 在地图稳定性上的区别。')
para('方向权重与合成噪声同源，full 比 iso 更准只能说明该设置下有收益。实际相机上的误差分布还需要独立检验。')
end('单位    /    目标列为末帧相对向量误差均值，轨迹列为刚体对齐后的平移 ATE。')
page(6,'复核更严格，哪些轨迹付出了代价？','混合组    /    guarded 减 full 的平均目标误差，正值表示加强复核后误差变大')
b=get(read('paired'),ref='full')
tab(['序列|均差 mm|95% 区间 mm|更准次数']+[f"{z['name']}|{float(z['delta']):.2f}|[{float(z['low']):.2f}, {float(z['high']):.2f}]|{z['wins']} / 10" for z in b],[165,88,160,99])
para('对每条序列的十个种子配对求差，有放回抽样 5,000 次，取均值的百分位区间。没有对多重比较作校正。区间仅描述当前轨迹下的扰动变异。')
h('失败案例    walking_rpy')
para('十次评估中加强复核都没有降低目标误差，平均增加 17.50 毫米。请对照该序列的 changes 列，检查被阻止的切段是否曾帮助吸收定位漂移。这个解释仍需额外实验验证。')
h('只发生错配时')
para('双窗口误改 92 次，加强复核误改 11 次，但平均目标误差从 57.53 增至 61.01 毫米。即使只有测量噪声，加强复核仍误改 13 次。定位漂移和目标运动尚不能完全分离。')
end('查表    /    results/paired.csv 还列出加强复核相对其余四组的配对结果。')
page(7,'红箱子回放给出了不同的答案','Gazebo    /    三种布局，每种取十个评估种子，无真实搬移')
h('向 68 条观测中的 10 条注入横向 60 厘米偏差')
matrix('outlier','box')
para('箱子只有一个。局部观测使用相同的 4 厘米尺度，未发生切段，四个鲁棒联合组得到同一结果。此处使用地图中的箱子中心误差，轨迹固定首位姿并直接与平面真值比较。')
h('为什么简单方法在这里占优？')
para('原始轨迹误差约 4.53 毫米，异常点也只占少数。按坐标取中位数已经能抵抗这类污染。联合优化让异常点影响了位姿，鲁棒损失把箱子误差从 55.00 降至 7.93 毫米，但仍高于中位数的 1.43 毫米。')
para('干净回放中，单纯投影的箱子误差是 1.70 毫米，鲁棒联合优化是 1.10 毫米。污染条件改变了两者的排序。')
h('下一步怎样验证机器人真的能找到物体？')
para('在仿真中摆放三个有独立真值的箱子，真实控制小车接近目标，记录到达距离、误选次数和路径长度。当前实验没有执行这一环节，不能将表中的命中率写成导航成功率。')
end('注意    /    所有组的命中率都达到 100%，此时连续距离误差更有辨别力。')
page(8,'复现实验与写进大创报告','解压后在项目目录执行，依赖与缓存来源见 README.md')
code('python3 verify.py\npython3 study.py walking_rpy\nbash run.sh')
para('第一条命令检查雅可比，最大差应小于 1e-7。第二条生成 480 条记录。最后一条复算全部输入并重新生成 PDF，覆盖旧输出。修改参数前先复制目录，教材文字对应本次原始结果。')
h('先读一条记录')
code("from report import read, get\na = get(read('walking'), scene='mixed', trial='17')\nfor x in a: print(x['mode'], x['changes'], x['first'])")
para('guarded 没有切段，目标 0 的误差仍只有约 16.68 毫米。触发事件与最终位置准确是两个独立问题。这也是同时报告二者的原因。')
h('可用于阶段报告的实验分析')
para('在七条 TUM 轨迹构造的三目标混合扰动评估中，加入窗口内一致性检查后，静止目标误更新从 67/140 降至 4/140，移动目标更新触发从 70/70 降为 69/70。两组在 15 厘米内的查询命中率均为 94.76%，平均误差由 44.62 增至 48.64 毫米。结果支持该规则降低误改风险，同时显示其精度代价。')
para('这些数字基于虚拟目标和给定的噪声模型。七条序列均用于开发，评估只留出新的随机扰动。跨环境泛化、真实检测与导航表现尚待验证。')
p('数据来源    Sturm 等，TUM RGB-D Benchmark，IROS 2012。','https://webshare.cvg.cit.tum.de/g/rgbd/dataset/')
end('附录    /    左侧为源码行号，+ 表示同一行续排。请直接运行复现包里的文件。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'核心源码    /    按行号与复现包中的同名文件对照')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study26    /    '+name)
c.save()
