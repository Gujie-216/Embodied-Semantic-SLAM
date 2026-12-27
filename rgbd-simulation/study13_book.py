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
c=Canvas('../output/pdf/Study13-开放集场景识别与主动重定位.pdf',pagesize=(596,842))
c.setTitle('Study13｜开放集场景识别与主动重定位')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 13',9,teal);put(489,794,'2026-12-24',9,muted)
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
R=Path('runs/study13')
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
for name in ['study13_'+f+'.py' for f in ['policy','probe','online','score','extra','plot']]+['study13_run.sh','study13_score.sh','study13_repeat.sh','study10_orb.cc']:
 lines=[]
 for i,s in enumerate(Path(name).read_text().splitlines(),1):
  while len(s)>94:
   lines.append((i,s[:94]));s=s[94:];i=''
  lines.append((i,s))
 step=(len(lines)+1)//2 if 49<len(lines)<70 else 49
 for k in range(0,len(lines),step):pages.append((name,lines[k:k+step]))
total=8+len(pages)
page(1,'开放集场景识别与主动重定位','Study13   /   当机器人可以回答“不确定”，如何让它知道下一眼该看哪里？')
strip([R/f'input/active_0_-1_{j}/final.png' for j in range(3)])
p('这是小车在 M0 的三次观察。第一次红箱偏在一侧，小车根据图像转向，再用两次观测核对。','三幅图来自同一次 Gazebo 运行。每次观测都由三个独立进程尝试恢复三张旧地图。')
h('三个问题分别评分')
p('第一，房间已建图时能否选对地图？第二，房间从未入库时能否拒绝所有候选？','第三，即使地图选对，输出的坐标和朝向能否满足重定位要求？')
tab(['主动转向与自适应融合|通过数|解释','已知识别|5 / 6|一个熟悉的起点被拒绝','位姿联合通过|2 / 6|另外三个起点位置超差'],[209,91,212])
h('先学会区分观察和结论')
p('视觉特征支持一张地图，不保证其坐标足够准确。第 3 页手算判定，第 4 页读控制代码。','第 5 至 7 页比较消融、定位偏差和统计结果。第 8 页复算，随后是带行号的源码。')
end('研究范围    室内仿真、原地旋转、旧地图重定位。未测试行驶导航或真实机器人。')
page(2,'把地图、视角和任务分开计数','沿用 Study11 的三张旧图。Study12 数据用于开发回放，本轮重新启动 24 次仿真。')
tab(['数据组|已知房间|陌生房间|每组序列数','旧数据回放|M0、M1、M2|M3、M4、M5|12','主动转向|M0、M1、M2|M6、M7、M8|12','固定转向|M0、M1、M2|M6、M7、M8|12'],[130,132,132,118])
h('如何构造容易认错的环境')
strip([R/f'input/active_{i}_-1_2/final.png' for i in [6,7,8]])
p('新房间沿用单门、货架、双门三种布局。改变生成种子后，墙面色块、箱距及位置发生变化。','所有在线条件都采用改动布置。每个房间分别从横向 ±0.12 米、偏航 ±0.43 弧度启动。','横向位置和朝向的符号绑定。首访地图、起始条件、每次三帧的预算在两组间保持一致。','运行顺序固定为先主动后固定。两次仿真各自采图，固定转角不会得到与主动转角完全相同的图。')
h('别把 216 次匹配写成 216 个独立样本')
p('6 个房间 × 2 个起点 × 2 种动作 = 24 次任务。每次 3 帧，每帧 3 张图，共 216 次探测。','同一任务的多个视角相关。陌生房间使用新种子，但与旧图共享拓扑，属于相似环境测试。')
end('真值仅用于评价。决策函数看不到场景编号、真实位姿或测试标签。')
page(3,'用纸笔复现一次多视角决策','打开 study13_policy.py。feature 计算当前证据，choose 决定接受哪个编号或返回 -1。')
h('01    让门限随第二名变化')
code('T = min(205, 155 + 0.55 * max(0, b - 100))\ne = a - T\ng = (a - b) / max(1, a)')
p('a 是最高内点数，b 是第二名。竞争者越强，要求的支持量越高。e 表示超过门限多少，','g 表示相对领先比例。参数是参考上轮结果设定的经验值，不能当作概率或通用最优值。')
tab(['M0 负向起点|a|b|门限 T|余量 e|优势 g','第 1 帧|182|63|155.00|27.00|65.38%','第 2 帧|214|130|171.50|42.50|39.25%','第 3 帧|200|157|186.35|13.65|21.50%'],[125,60,60,90,86,91])
h('02    只让支持相同地图的历史帧参与')
code('support=[(v,m) for d,v,m,_ in evidence[:-1] if d==k and m>0]\nv,m=max(support)\nreturn k if e+v>=0 and g+m>=.36 else -1')
p('先检查末帧有唯一领先者，且历史里有同一编号领先。没有支持时直接拒绝。','max 优先取余量最大的历史帧，同余量才比较优势。这里选第 2 帧，与末帧合计余量为','56.15，平均优势约 30.38%，通过 18% 的要求。第一帧不能单独触发融合确认。')
end('练习    若只使用末帧，按上轮的 188 与 25% 双门限，21.50% 的优势会使系统拒绝。')
page(4,'让小车根据画面决定转角','在线脚本每轮执行采图、并行匹配、更新证据和下发转角。第三帧后停车。')
h('01    从红色像素得到方位')
code('mask=(rgb[:,:,2]>90)&(rgb[:,:,1]<35)&(rgb[:,:,0]<35)\nu=np.where(mask)[1]\na=np.arctan((319.5-np.mean(u))*np.tan(.6)/320)')
p('OpenCV 图像按蓝、绿、红排列。u 是满足颜色条件的像素列号，横向中心是 319.5。','红色偏左时 a 为正，偏右时为负。少于 300 个像素返回零，随后触发小角度探索。','使用的是所有红像素的中心。遮挡或多个红箱会改变它，不能把它当作特定目标的中心。')
h('02    根据证据调节动作')
code('if mode=="fixed": return sign*.23\nif abs(a)<.055: return -.12*sign\ngain=1.45 if feature(history[-1])[1]<0 else 1.\nreturn float(np.clip(gain*a,-.44,.44))')
p('两组都用首帧决定初始方向。固定组每次沿该方向转 0.23 弧度。主动组重新读取图像，','当前余量为负时放大指令，最多转 0.44 弧度。接近中心时尝试向初始方向的反向转动。','两组即使第二帧已确认也继续到第三帧，统一以末帧决策评分。这个设计不评价提前停止收益。')
h('03    检查动作是否真的执行')
p('在 frames.csv 连看同一 tag 的三行。cmd 是请求转角，yaw 是图像时刻最近真值的偏航。','两列均换算为度。时间字段为仿真时刻，不能用来报告硬件上的实时推理速度。')
end('主程序使用单帧 ORB 定位，历史融合发生在地图选择层。最终位姿取选中地图的末帧输出。')
page(5,'比较六种决策规则','每种动作各有六次已知和六次陌生任务。其余规则在同一批图像上回放，不增加样本数。')
pic(R/'comparison.png',508)
rows=['规则|主动选对|主动误收|固定选对|固定误收']
for name,desc in zip(['rank','old_gate','fixed_one','adaptive_one','fixed_fuse','adaptive_fuse'],['Rank 最高分','Old 旧双门限','F1 固定单帧','A1 自适应单帧','F2 固定融合','A2 自适应融合']):
 pair=[r for r in read('summary') if r['mode']!='archive' and r['method']==name]
 rows.append('|'.join([desc]+[r[k] for r in pair for k in ['correct','false_accept']]))
tab(rows,[148,91,91,91,91])
p('绿色为正确地图数，橙色为陌生误收数，蓝色为已知地图与位姿同时通过数。','Old 使用 188 和 25%，只复现旧双门限。F1 与 F2 使用 188，A1 与 A2 使用动态门限。','四种消融均以 18% 为相对优势标准。比较 A2 与 F2 可隔离动态门限，比较 A2 与 A1 看融合。','旧序列末帧回放中，Old 选对 3/6，A2 选对 6/6。该数据曾用于开发，不能作为独立验证。')
end('固定与主动指转向方式。F 和 A 指决策门限。两项因素需要分别比较。')
page(6,'为什么选对地图，位置仍然超差？','主指标要求地图正确、末帧平面误差不超过 150 毫米、偏航误差不超过 5 度。')
pic(R/'diagnostics.png',503)
h('先看左图，降低门限会发生什么')
p('扫描 15 个基础门限和 3 种优势要求，两种转向合计 90 组回放。实线为选对，虚线为误收。','保持 18% 优势时，主动组从 155 降到 145，选对从 5 次增至 6 次，陌生误收从 0 增至 1。')
h('再看右图，沿旧轨迹估算纵向偏差')
code('tail = t[(t[:,1]==2) & (t[:,6]>6.0)]\ndx = np.median(tail[:,2] - tail[:,6])\nx_corrected = x - dx')
p('从首访轨迹取跟踪正常、轮式 X 大于 6 米的片段，求视觉 X 减轮式 X 的中位数。','M0、M1、M2 的局部偏差约为 156、259、202 毫米。校正用预测地图的偏差，不读取重访真值。','主动组 5 次正确选图的平均位置误差从 192.74 降到 7.54 毫米，校正后均过线。','这是看到误差后的离线诊断。首访和测试都靠近同一观察点，不能证明其他位置同样有效。')
end('主表仍保留主动组 2/6 的在线联合通过数。离线校正未参与动作，也没有挽回被拒绝的任务。')
page(7,'写进论文之前，先解释一次失败','打开 frames.csv，筛选 active_1_1。三次都把 M1 排在首位，最终仍被拒绝。')
tab(['步骤|M0|M1|M2|余量|相对优势','起始|97|143|69|-12.00|32.17%','第一次转向后|143|156|66|-22.65|8.33%','第二次转向后|159|188|0|0.55|15.43%'],[125,63,63,63,95,103])
p('历史帧中余量较大的为首帧。与末帧合计为 -11.45，未达到零。最终输出 -1。','固定转向在这个起点选对了 M1，不过位置误差为 247.14 毫米，仍未通过联合评价。')
h('对照实验支持哪些判断')
p('同用自适应融合，主动组比固定组少选对一次，却多一次联合通过。两项各只有一对不一致，','双侧精确 McNemar 检验均为 p = 1。样本小且同房间起点相关，不能宣称主动策略更优。','主动组 A2 比 F2 多选对一次，和 A1 完全相同。固定组 A1 将陌生场景 M7 误认成 M0，','A2 拒绝了这个起点。融合的收益随动作而变，现有实验不能说明每个模块都有稳定收益。')
h('大创阶段报告可用的结果段')
p('在三种在库环境与三种未入库相似环境中，每个环境设置两个起点。采用自适应多视角融合时，','主动转向与固定转向分别正确识别 5/6 和 6/6 个已知起点，两组均未误收陌生起点。','加入 150 毫米位置和 5 度朝向约束后，联合通过数分别为 2/6 和 1/6。首访里程计与','视觉坐标存在局部偏差，后续需要在独立位置验证校正效果。')
end('研究边界    仅三个新房间，两个起点共享地图。0/6 表示本组未观察到错误，不能推断风险为零。')
page(8,'从复算到重新控制小车','解压后进入包含 Study13.md 的目录。先用已有记录学习，再在配置好的仿真主机重新采集。')
h('第一遍    不开 Gazebo，验证成绩')
code("bash study13_score.sh\ngrep '^active_1_1,' runs/study13/frames.csv\ngrep 'adaptive_fuse' runs/study13/summary.csv")
p('脚本用系统 Python 3、NumPy、OpenCV 和 Matplotlib。它按候选记录重算每次决策和动作，','并对照 choice.json。检查 summary.csv 中 active 和 fixed 的联合通过数是否为 2 和 1。','在 trials.csv 中找出所有 correct=1 且 joint=0 的在线行，查看 mm 和 deg 哪项超标。')
h('第二遍    从旧图出发，完整重跑本轮')
code('bash study13_repeat.sh repeat13')
p('选择不存在的目录。需要 ROS 2 Humble、Gazebo Classic、ORB-SLAM3 与匹配的词典等。','脚本复用三张旧图并编译探测器，在域 90 至 92 运行三组任务。详细依赖见 Study13.md。','同一张图在不同进程中的内点数可能波动，请以复跑目录里的记录为准。')
h('第三遍    按问题读源码')
p('读 policy 看门限与动作，读 probe 和末尾 C++ 看内点数与位姿从哪里来。','读 online 看拍照与转向，读 score 核对真值与配对检验，读 extra 看离线诊断。','下一次验证应冻结参数，改变行驶距离与房间拓扑，随机化方法顺序，再做独立重复建图。')
end('附录中的空行号表示长行续排。运行时使用复现包原文件，避免从 PDF 复制时丢失缩进。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'源码附录   /   左侧为原文件行号。可运行文件见复现包。')
 for i,s in lines:
  put(42,y,str(i),8,teal,'mono');put(69,y,s,8.35,ink,'mono');y-=11.7
 end('Study13    /    '+name)
c.save()
