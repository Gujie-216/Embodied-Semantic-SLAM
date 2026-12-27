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
c=Canvas('../output/pdf/Study12-多地图竞争与错误重定位拒绝.pdf',pagesize=(596,842))
c.setTitle('Study12｜多地图竞争与错误重定位拒绝')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 12',9,teal);put(489,794,'2026-12-24',9,muted)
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
R=Path('runs/study12')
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
for name in ['study12_'+f+'.py' for f in ['policy','probe','capture','online','score','audit','plot','prepare']]+['study12_collect.sh','study12_live.sh','study12_repeat.sh','study10_orb.cc']:
 lines=[]
 for i,s in enumerate(Path(name).read_text().splitlines(),1):
  while len(s)>94:
   lines.append((i,s[:94]));s=s[94:];i=''
  lines.append((i,s))
 step=(len(lines)+1)//2 if 49<len(lines)<70 else 49
 for k in range(0,len(lines),step):pages.append((name,lines[k:k+step]))
total=8+len(pages)
page(1,'在哪张地图上？何时应该拒绝？','Study12   /   多地图竞争与置信度评估下的自主场景识别及错误重定位拒绝')
strip([R/f'input/m{i}_g1_1/final.png' for i in [0,3,5]])
p('从左到右依次是已建图的 M0、未建图的 M3 和 M5。三个房间都能看到红箱子。','先遮住下文，试着判断哪张照片来自旧地图。只凭红色和箱子数量，很难排除陌生房间。')
h('从 Study11 的错误匹配出发')
p('上轮实验中，加载错误地图的 12 次测试也返回了匹配成功。本轮让三张旧地图竞争，','并允许系统在证据不足时返回未知。评价既要看拒绝了多少陌生场景，也要看漏掉多少熟悉场景。')
tab(['新采集的单帧测试|已知选对|未知误接受','按最高内点数选图|18 / 18|17 / 18','加数量、优势和箱距检查|11 / 18|0 / 18'],[262,120,130])
h('先记住这个代价')
p('严格规则减少了误接受，也拒绝了 7 个已知视角。一次拒绝并不证明环境陌生。','第 5 页用同一批数据拆解规则，第 6 页回放转向，第 7 页检查在线控制。')
end('本研究评价地图身份。正确选图之后，位姿误差和导航安全仍需独立验证。')
page(2,'如何把训练、校准和测试分开','本轮无需训练网络。只用旧图及原布置重访数据设定内点数门限。')
tab(['用途|观测来源|帧数|候选探测','门限校准|Study11 修正版 v0|12|36','改变布置|Study11 修正版 v1|12|36','新采集已知环境|M0 至 M2|18|54','新采集未知环境|M3 至 M5|18|54'],[143,185,70,114])
p('每帧独立加载三张旧图，共 60 × 3 = 180 次离线探测。每次都用新的 ORB-SLAM3 进程。','另有六次根据匹配结果转向的在线任务，单独统计。建图末帧只用于提取红箱间距参考值。')
h('先核对场景，再核对视角')
strip([R/f'input/m{i}_g0_1/final.png' for i in [0,1,2]])
p('M0 到 M2 分别为单门、宽门货架和双门场景。M3 到 M5 逐一复用这三种布局，','改变墙面色块的随机种子与物体配置。它们是未入库的相似房间，共享大量视觉结构。','每个房间有两种布置，每种采三帧。第二种同时改变纹理、障碍、目标位置和横向起点。','三帧来自同一次启动。18 帧并不等于 18 个独立场景，不能据此推断任意建筑的误接受率。')
end('数据名 m2_g1_0 表示场景 2、布置 1、首个视角。场景标签只用于构造实验与评分。')
page(3,'从 RGB-D 图像得到三张地图的分数','打开 study12_probe.py 和 study10_orb.cc，顺着一帧观测的处理顺序读。')
h('第一步    为每个候选加载一张旧图')
p('probe 读取 final.png 和 depth.npy，把无效深度置零。再把时间戳、彩色图和深度写入管道。','C++ 程序切换到旧图，进入定位模式，从丢失状态尝试恢复。每次探测只发送这一帧。')
code('auto T=slam.TrackRGBD(rgb,depth,t).inverse();\nif(atlas->GetCurrentMap()!=prior)return 6;')
p('如果跟踪器切换了地图，代码返回 6。检查日志里的 Relocalized!!、跟踪状态 2 和返回数据。','有效匹配使用 mnMatchesInliers 作分数，其他情况计零。内点数表示本次匹配支持量。')
h('第二步    亲手算一次排名')
strip([R/f'input/m0_g1_{i}/final.png' for i in range(3)])
tab(['M0 改动布置|M0|M1|M2|最高分','左图|175|115|0|175','中图|201|139|115|201','右图|181|112|0|181'],[160,85,85,85,97])
p('三次第一名都是 M0。只有中图超过 188。先看第一名，再判断证据够不够。')
end('日志路径举例    runs/study12/log/m0_g1_1/0/orb.log。末尾的 0 是候选地图编号。')
page(4,'逐行读懂置信度与拒绝条件','study12_policy.py 中的 decide 只接收候选分数、可见箱距、策略名称和门限。')
h('01    绝对支持量')
p('校准集里，正确地图最低 232，错误地图最高 144。两者中点为 188。','这条经验门限在新视角上可能偏严。内点数受纹理和视角影响，不能解释为正确概率。')
code('rank=sorted(scores,key=lambda i:(-scores[i],i))\nk,j=rank[:2]\ntop=scores[k]\ngap=(top-scores[j])/max(1,top)')
h('02    第一名相对第二名的优势')
p('按分数从高到低排序，同分时编号较小者在前。优势小于 0.25 时，双门限策略拒绝。','上一页中图的优势为 (201 - 139) / 201 = 30.85%，数量与相对优势都达标。','若第一名只有 20，第二名为零，优势也会达到 100%。这解释了为何还需要绝对数量。')
h('03    用红箱几何检查明显矛盾')
code('if method=="semantic" and span is not None and abs(span-refs[k])>.05:\n    return -1')
p('检测到恰好三个箱子时，取最远两箱的平面距离。与对应首访参考值差超过 5 厘米时拒绝。','M0、M1、M2 的观测参考值约为 2.211、2.271、2.454 米。看不全时跳过这项检查。','0.25 和 5 厘米是本轮设定的启发式参数。返回 -1 代表暂不接受任何地图。')
end('动手算    左图优势约 34.29%，仍因 175 小于 188 被拒绝。')
page(5,'哪些规则真的改变了结果？','每行使用同样的 18 个已知视角和 18 个未知视角。两组各自计算，不能合并分母。')
pic(R/'performance.png',507)
tab(['决策规则|已知选对|已知错选|已知拒绝|未知误收','首个有效匹配|7|11|0|17','最高分|18|0|0|17','只看数量|11|0|7|0','只看相对优势|16|0|2|4','数量与相对优势|11|0|7|0','再检查红箱间距|11|0|7|0'],[164,87,87,87,87])
p('图中绿色越高越好，橙色越低越好。右图只扫描数量门限。改用 170 可得到 16 次选对和','0 次未知误收。该值来自查看测试集之后的分析，未替换本轮门限，也不能当作独立验证结果。','严格规则与只看数量的结果相同。现有样本未显示相对优势和箱距检查的额外收益。')
end('序号优先的基线依赖候选排列顺序。论文应同时报告最高分基线和单独数量门限。')
page(6,'多看一眼，有时比投票更有用','离线回放每个房间的两种布置，每段三帧。每种策略评价 6 段已知、6 段未知序列。')
tab(['序列策略|已知选对|未知误收|使用帧数','只看首帧|3 / 6|0 / 6|12','拒绝后再试|5 / 6|0 / 6|28','至少两帧同意|3 / 6|0 / 6|36'],[180,112,112,108])
h('先手算一段，再看循环')
code('n=1\nwhile n<3 and pred[n-1]<0:n+=1\np=pred[n-1]')
p('pred 按拍摄顺序保存逐帧结果。n 从 1 开始，所以列表要用 n-1 取值。','M0 改动场景得到 [-1, 0, -1]。首帧拒绝，第二帧选中 M0，重试策略到此停止。','两票策略中只有一次有效支持，因此拒绝了这段已知序列。M2 的改动布置也出现同样情况。','这组比较使用事先采好的三帧。可计算策略需看几帧，无法由此估计真实控制时延。')
h('另一个问题    如果正确地图被拿走呢？')
p('用 Study11 改动布置的 12 张末帧做配对检查。三图齐全时，最高分法选对 12 次，','严格规则选对 8 次、拒绝 4 次。逐一移除正确候选后，最高分法误收 12 次，严格规则为零。','移除候选只重算决策，不增加 ORB 探测。剩两张候选会改变相对优势，不能与三图测试合并。')
end('原始记录    episodes.csv 存三帧预测和实际使用数量，decisions.csv 中 removed 标记移除条件。')
page(7,'让小车自己决定是否继续转向','在线补充实验   /   六个房间均使用改动布置，初始偏航约 26.36 度。')
strip([R/f'input/on2_g1_{j}/final.png' for j in range(3)])
p('上图为 M2 的实际转向。每次采图并行探测三张地图。若拒绝，命令顺时针转 0.26 弧度。','最多转两次。图像时刻为 1.000、7.375、13.625 仿真秒。第三次的 M2 分数为 201。')
tab(['来源|首帧最高|第二帧最高|第三帧最高|最终决定','M0|175|176|186|误拒绝','M1|131|170|186|误拒绝','M2|138|165|201|选中 M2','M3|84|138|154|正确拒绝','M4|86|100|108|正确拒绝','M5|108|0|148|正确拒绝'],[80,100,112,110,110])
h('为什么不能把回放的 5/6 当成在线成绩')
p('在线使用不同的起始角度和步长，只测试改动布置。已知选对 1/3，未知误收 0/3。','六次任务均用完三帧，共 54 次探测。M0 最后一帧的优势超过 25%，数量却差两个内点。','M1 末帧优势约 15.05%，即便将数量门限降到 186，也过不了相对优势检查。')
end('查看 online.csv 可核对每一步。实际朝向取图像时间最近的真值，仅用于离线分析。')
page(8,'亲手复算与论文写作','在解压目录打开终端。先复算数据，再决定是否重新采集。第 9 页起为带行号的源码。')
h('01    复算随包结果')
code('/usr/bin/python3 study12_score.py\n/usr/bin/python3 study12_plot.py\n/usr/bin/python3 study12_audit.py\ncat runs/study12/summary.csv')
p('第一条检查 180 次探测并重建统计，第二条画图，第三条检查在线决定。','打开 study12_policy.py 理解决策，再看 study12_online.py 中控制转向和停止的条件。')
h('02    在已配置仿真的主机重新运行')
code('bash study12_repeat.sh repeat12')
p('脚本在新目录复用旧图和校准输入，重新采集多视角，完成匹配、评分和六次在线任务。','需要兼容的 ORB-SLAM3、ROS 2、Gazebo 和词典，详见 Study12.md。采集结果可能波动。')
h('03    大创阶段报告可采用的表述')
p('在三个已建图房间与三个未入库相似房间中，最高内点数法正确识别全部 18 个已知视角，','同时误接受 17 个未知视角。引入拒绝机制后，未知误接受降至 0/18，已知识别率降至','61.11%。加入相对优势及箱距约束未进一步改变该组结果。六次在线验证中，三个陌生环境','均被拒绝，三个熟悉环境仅一个识别成功。当前门限在布置变化和偏转视角下存在明显误拒。')
h('04    投稿前继续验证')
p('以房间为独立单位扩充不同拓扑，分离校准与盲测建筑。冻结规则后比较等时间预算的静止、','旋转与主动选视角，并测量接受后的位姿误差。现有样本只支持描述性结果。')
end('复习题    当 M1 的分数为 158、186、130 时，分别计算数量规则、优势规则和联合规则。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'源码附录   /   无行号的文本接续上一行。可运行文件见复现包。')
 for i,s in lines:
  put(42,y,str(i),8,teal,'mono');put(69,y,s,8.35,ink,'mono');y-=11.7
 end('Study12    /    '+name)
c.save()
