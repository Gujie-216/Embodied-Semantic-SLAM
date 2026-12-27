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
c=Canvas('Study20.pdf',pagesize=(596,842))
c.setTitle('Study20｜自然地标与闭环恢复')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 20',9,teal);put(489,794,'2026-12-25',9,muted)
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
for name in ["natural.py","depth.py","collect.py","common.py","evaluate.py","long.py","stats.py","run.sh","replay.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
total=8+len(pages)
def drawmap():
 global y
 d=Path('data/m0r3/1')
 s=np.load(d/'0/scan.npy')
 ref=np.load(d.parent/'0/map.npz')['cloud']
 poses=[json.loads((d/'inputs.json').read_text())['prior'],
        json.loads((d/'online.json').read_text())['poses'][0]]
 from natural import structural,world
 for j,label in enumerate(['先验错位','搜索与精配准后']):
  x=42+260*j
  put(x,y,label,11,teal);box(x,y-162,252,149,'#F1F5F6')
  for a,col in [(ref,'#718696'),(world(structural(s),poses[j]),rust)]:
   c.setFillColor(C(col))
   for u,v in a:c.circle(x+124+14*u,y-83+15*v,.8,fill=1,stroke=0)
 y-=185
page(1,'撤掉定位标柱，小车还能找回位置吗？','Study20    /    面向无人工标记环境的自然地标自主选择与长期语义 SLAM 闭环恢复')
strip(['m0r3/0/0','m0r3/1/0','m0r3/1/1'])
p('左图为首次建图，中图为箱子移动后重访，右图是小车前进约 40 厘米后的视角。')
h('同一条路线，分别给定位和记忆打分')
para('原始组中，小车在 24 次重访都找回了位置，但只有 16 次同时答对箱子的位置。两个红箱在图像中连成一块时，检测器没有给出新坐标，机器人继续使用旧记忆。')
tab(['实验|数据规模|主要发现','首次在线实验|36 次进程启动|定位 24/24，联合通过 16/24','同帧深度分割回放|24 次重访|联合通过 24/24','改变起点再采集|36 次进程启动|联合通过 24/24','长期压力测试|30 条合成序列|600 次访问中 3 次错误放行'],[153,136,221])
para('这次用墙面、门框和架体的几何轮廓定位。红箱只用于语义查询。系统知道应载入哪张历史图，能在有限位姿范围内找回局部坐标。')
end('读法    /    第 2 至 4 页跟着数据走，第 5 至 7 页看消融和失败，第 8 页复算，第 9 页起读代码。')
page(2,'从三次启动理解“跨会话”','打开 data/m0r3，目录 0、1、2 分别对应建图、首次重访和再次重访。')
h('01    移除人工定位标记')
para('collect.py 在启动前移除旧场景的两根彩色标柱，也不生成 Study19 的标定柱。保留三种房间布局和三个同色箱子。地图坐标原点取建图首帧，小车无需读取仿真真值定位。')
tab(['条件|首次重访场景|首次重访先验','r0|原始布局|接近原点','r1|增加货架、木箱，红箱移动 36 cm|接近原点','r2|原始布局|大偏差','r3|增加货架、木箱，红箱移动 36 cm|大偏差'],[76,291,137])
h('02    加入故障与重启')
para('每个布局跑四种条件。首次大偏差先验为 (0.76, −0.41, 0.09)，再次重访统一设为 (−0.54, 0.37, −0.08)。依次表示 X、Y 和航向，单位为米、米、弧度。第二批起点向 X 正向挪 8.5 厘米，向 Y 负向挪 4.5 厘米。')
h('03    文件就是会话之间的连接')
para('每轮关闭 Python 与 Gazebo。下一轮从上一版 map.npz 载入 cloud 和 obj。每批 3 种布局乘 4 个条件乘 3 次启动，共 36 次。两批共 216 个观测时刻。')
end('一个会话有三个观测时刻，三次会话才构成一条完整链。不要把帧数写成独立重复次数。')
page(3,'机器人怎样选择可靠的自然结构？','示例 m0r3，第 1 次重访。灰色是历史图，橙色是当前扫描。')
drawmap()
h('读 natural.py 的 structural 与 recover')
para('对每束激光，分别取前后第 4 个邻点。两条向量近似反向，且邻点距离都小于 54 厘米时，保留这一小段直线。另排除前方储物区域，避免把可移动箱子用作定位依据。')
code('line = dot(left, right) < -0.86 * norm(left) * norm(right)\nkeep = line & (a < 0.54) & (b < 0.54)')
para('在先验周围横纵各搜索正负 1 米，间隔 10 厘米，航向试三个值。每个航向选出代价最低的平移，再用迭代最近点算法细化。距离代价封顶 20 厘米，避免少数远点主导。')
para('扫描分为 12 个扇区。每区至少 8 点，距离旧图小于 9.5 厘米的比例超过 55% 才支持定位。可靠点超过 60 个时再次细化。这里选的是线段和方向，没有给每个门框分配永久编号。')
end('外部先验仍然重要。这里是已知地图中的有界搜索，无法据此推断在任意房间或任意朝向都能定位。')
page(4,'触发复核、回到起点、合并地图','依次查看 inputs.json、online.json 和 map.npz。以下数字取自 data/m0r3/1。')
h('低一致性时真正控制小车移动')
para('若按先验投影后，贴近旧图的结构点比例低于 60%，小车就前进 40 厘米采一帧，再倒车返回采一帧。否则留在原地采集。路径预先清空，未做自主避障或自由探索。')
tab(['时刻|恢复 X / m|恢复 Y / m|支持扇区|内点比例','出发|0.0317|−0.0148|10|85.95%','前进后|0.4324|−0.0168|10|85.15%','返回后|0.0382|−0.0152|10|86.08%'],[101,107,107,95,96])
para('三个时刻都要满足内点比例超过 58%，且至少五个扇区支持，才准许融合。每批 24 次重访触发 18 次往返。原始组触发时平均走 0.794 米，实际返回点距出发点平均 1.53 毫米。')
h('融合的范围与局限')
para('fuse 把新点所在的 20 厘米网格替换为新点，保留其他位置，再按 3.5 厘米网格稀疏化。旧物体被搬走后，如果原格没有新点，旧记录可能残留。')
para('这种闭环是物理往返和对历史子图的重定位。程序未进行全局位姿图优化。返回误差来自仿真真值，只描述底盘运动；它与定位算法的估计误差是两个指标。')
end('复核动作由第一帧触发。三帧分别配准，再共同决定是否写图。动作本身没有保证精度提升。')
page(5,'定位正确，为什么仍然答错红箱？','同一视角对照。左图和中图是布局 0，右图是布局 1。')
strip(['m0r3/0/0','m0r3/1/0','m1r3/1/0'])
h('先看一条失败记录')
para('m0r3 首次重访，车位平均误差只有 3.27 毫米。检测器要求检出三个独立红色区域，箱子投影相连导致三个时刻都没有有效结果。旧箱心仍留在地图上，误差达到 355.60 毫米。')
h('再读 depth.py 的 separate')
code('u = where(red[:-1] & red[1:] & (abs(diff(depth)) < .004))\nwidth = depth_m * pixel_width / FX\ncenter_x = depth_m + .30')
para('上面是简化流程。沿图像第 260、275、290、305 行寻找深度连续的红色像素。相邻深度变化达到 4 毫米就断开。保留宽度在 36 至 66 厘米之间的正面，按左右次序选中间一个。')
para('至少两行有效才取中位数，再将箱体半深 30 厘米加到正面深度，得到箱心。至少两个时刻的估计距中位数小于 12 厘米才更新记忆。该例在同一批图像回放后误差变为 7.13 毫米。')
end('已知三只箱子、尺寸与左右顺序。若目标交叉换位或严重遮挡，需要另外验证对象身份。')
page(6,'把定位消融和语义结果分开读','定位消融只看每次重访的首帧。联合评价检查三个时刻和最终箱心。')
tab(['原始组首帧方法|位姿通过|平均平移误差','直接用先验|6/24|582.27 mm','只做局部配准|6/24|538.00 mm','搜索，当前扫描不过滤|24/24|6.22 mm','搜索，固定初始地图|24/24|4.62 mm','结构筛选与增量融合|24/24|5.19 mm'],[247,112,144])
para('平移误差低于 15 厘米且航向误差低于 5 度算定位通过。搜索明显改善大偏差条件。原始组固定初始图略优于增量融合，首帧已全部通过，不能证明往返动作提高了定位成功率。')
h('联合结果还要求三个时刻均通过、允许写图且箱心误差低于 12 厘米')
tab(['方法|联合通过|平均箱心误差','原始在线|16/24|121.77 mm','原图像改用深度分割|24/24|6.82 mm','新起点在线验证|24/24|6.51 mm'],[247,112,144])
para('同帧回放沿用各自原始上轮地图。新起点组则独立保存并恢复深度分割结果。按完整链两次重访都正确计，原始组 8/12，追加组 12/12。四对改善、零对恶化，双侧精确符号检验 p = 0.125。')
end('新起点同时改变了采集条件。样本量有限，差异未达 0.05 显著性水平，宜报告为探索性证据。')
page(7,'连续访问时，什么时候该拒绝写图？','离线压力测试    /    30 个随机种子，每条序列 20 次访问，每次使用上次融合后的地图。')
h('重放扫描，加入遮挡和位姿扰动')
para('每个种子从一条原始链抽取旧扫描，叠加标准差 1.2 厘米的坐标噪声，再连续移除部分激光束。围绕真实位姿生成误差，平移每轴正负 1.2 米，航向正负 0.20 弧度。真值仅用于构造扰动和评分。')
tab(['移除束数|访问数|候选正确|允许融合|错误放行','0|148|147|146|0','120|144|144|144|0','240|155|152|153|2','420|153|143|123|1','合计|600|586|566|3'],[107,93,106,105,95])
h('有效恢复率按所有访问为分母')
bars([('候选位姿正确',586/600),('正确且允许融合',563/600),('暂停写入',34/600)])
para('正确且允许融合为 563/600，即 93.83%。按种子计算的样本标准差为 7.15 个百分点。34 次拒绝包含 23 次正确候选，说明保守门限也会丢掉可用观测。')
para('允许写图的 566 次中有 3 次位置不合格，随后还会继续使用被更新的地图。这是下一步研究错误传播与回滚的重要测试入口。')
end('压力测试复用既有激光扫描，仅更新几何地图。它不等同于 600 次独立仿真或真实长期语义实验。')
page(8,'亲手复现一条失败链','把压缩包解压，在解压根目录打开终端。依赖和全新仿真命令见 README.md。')
h('第一步    /    重建并核对所有地图')
code('bash replay.sh\nhead results/sessions.csv\ngrep "data,m0r3,1" results/sessions.csv')
para('evaluate.py 使用临时目录读取原始扫描、图像和轮式增量，重新计算动作触发、定位、记忆和地图，逐次检查保存的在线结果。若库版本不同，浮点差异也可能导致断言失败。')
h('第二步    /    看机器人在哪些方向找到了证据')
code('grep "data,m0r3,1" results/sectors.csv\ncat data/m0r3/1/online.json\ncat extra/m0r3/1/online.json')
para('查看 initial、final 和 selected。它们是先验支持率、最终支持率与按最终位姿判定的扇区标记。再看 detections 和 obj，分清没有检测与成功写入。')
h('第三步    /    用数据检查自己的结论')
code("""awk -F, '$6==1 {print $1,$2,$3,$7}' results/long.csv""")
para('这条命令列出错误放行的种子、访问序号、移除束数和内点比例。练习时在副本中调整 long.py 的接受阈值，对比错误放行与正确拒绝数量。确认指标分母后再写报告。')
end('附录按文件保留源码行号，+ 表示排版续行。继承的传感器、场景和配准代码随复现包提供。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'源码附录    /    Study20 实验与复算脚本')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study20    /    '+name)
c.save()
