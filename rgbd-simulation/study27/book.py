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
c=Canvas('Study27.pdf',pagesize=(596,842))
c.setTitle('Study27｜多目标语义记忆与自主寻物闭环验证')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 27',9,teal);put(489,794,'2026-12-26',9,muted)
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
for name in ["live.py","car.py","score.py","run.sh","blind.sh"]:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
import numpy as np
total=8+len(pages)
data=list(csv.DictReader(open('summary.csv')))
def strip(keys):
 global y
 for j,(k,label) in enumerate(keys):
  x=42+j*174
  c.drawImage('raw/occupied_00/'+k+'.png',x,y-117,164,123)
  put(x,y-135,label,9)
 y-=163
page(1,'红箱子搬走后，小车能自己找到它吗？','Study27    /    面向真实具身导航任务的多目标语义记忆与自主寻物闭环验证')
h('一次在线寻物任务    /    Gazebo 相机原始画面')
strip([('initial','01   记住三个箱子'),('arrival','02   旧位置变成了绿箱'),('verify','03   搜索后驶近红箱')])
para('在第 0 号占位场景中，小车读取旧地图，向原来的红箱位置行驶。看到绿箱后，它继续转向搜索。最终车体中心距红箱中心 1.055 米，任务用时 32.70 仿真秒。')
h('目标移动后的成功次数    /    每组 12 次')
for label,n in [('旧位空出，完整',12),('旧位空出，盲选',3),('旧位被占，完整',12),('旧位被占，盲选',0)]:
 put(42,y,label,10);box(170,y-2,300,12,light);box(170,y-2,n*25,12,teal if n==12 else rust);put(488,y,f'{n}/12',10);y-=25
y-=12
para('这是运行在 Gazebo Classic 中的差速车与 RGB-D 相机。运动由 ROS 2 速度命令驱动。实验没有使用实体车，也没有评估复杂障碍物绕行。')
end('先读第 2–4 页理解控制，再读第 5–7 页分析数据。第 8 页可跟着复现，第 9 页起为源码。')
page(2,'一轮实验怎样开始，又怎样结束？','实验设计    /    ROS 2 Humble、Gazebo Classic 11.10.2、差速驱动与同步 RGB-D')
h('01    建立一次可重新读取的记忆')
para('每轮从同一原点出发。红、绿、蓝各一个箱子，边宽 0.42 米，高 1.2 米。相机看到三个箱子后，按颜色保存平面位置到 map.json。目标颜色随种子轮换，目标初始位置都在中间。')
h('02    在不告知控制器的情况下更改场景')
tab(['场景|记录地图后的操作|完整组|盲选组','static|保持不变|12|未跑','moved|搬走指定箱子|12|12','occupied|搬走目标，并让另一颜色占据旧位|12|12'],[91,271,75,75])
para('种子 0 至 11 改变初始坐标、指定颜色和搬移位置。新位置横向分布在左右两侧。仿真脚本核查模型是否到位，寻物函数只接收车、指定颜色，并从磁盘读取旧地图。')
h('03    对照与判定')
para('完整组坚持匹配指定颜色。盲选组到旧位后，从首次含完整色块的视图中选最近箱子，之后复核所选颜色。两组分别实际驾驶。另用完整组到达旧位时的记录，计算若不搜索会怎样。')
para('成功要求末次视觉复核通过、所选颜色正确，且车体中心与目标中心相距 0.80 至 1.30 米。目标停车距离为 1.05 米。判分使用仿真真值，控制使用轮编码器与相机。')
end('占位测试很重要    /    只要到旧位置就算成功的判据，会把驶近干扰箱也当作完成任务。')
page(3,'把一块颜色变成地图坐标','live.py 第 20–37 行    /    先做同步观测，再把箱子的位置转换到里程计坐标系')
h('第一步    取出目标颜色与有效深度')
para('图像是 BGR 顺序，所以 red 对应下标 2。主通道超过 90、其余通道均小于 55，且深度有限时保留像素。像素不足 180 或贴近左右画面边缘时跳过，防止截断目标扰乱中心估计。')
code('fx = w / 2 / np.tan(.6)\nd = float(np.median(z[v,u])) + .21\nleft = d * ((w-1)/2 - (u.min()+u.max())/2) / fx')
para('相机水平视场角为 1.2 弧度。图像横坐标向右增长，车体横向向左为正。加 0.21 米是用半个箱宽从可见表面近似中心，斜视时会有偏差。')
h('第二步    把车体观测变成世界平面坐标')
code('X = x + cos(a)*d - sin(a)*left\nY = y + sin(a)*d + cos(a)*left')
para('x、y、a 来自车轮积分。左右轮走过的距离差除以轮距 0.43 米得到朝向增量，距离平均值给出前移量。代码用转动中间的航向积分位置。')
h('第三步    读回 JSON')
para('初始红箱记录约为 (3.417, −0.018) 米。保存后加载得到 old[target]。这验证了同一轮内的文件读写。跨天复用还需要单独解决地图坐标系重定位。')
end('边界    /    一种颜色只对应一个 ID。相同颜色的多个箱子会合并，当前规则无法区分。')
page(4,'让小车主动寻找，直到复核通过','live.py 第 39–62 行    /    对照 occupied_00 的关键帧和 episode.json')
strip([('scan1','左转，未见完整目标'),('scan2','右侧出现蓝箱'),('scan4','第四次转向，看到红箱')])
h('先转向，再向箱子靠近')
code('angle = np.arctan2(dy, dx) - b.pose[2]\nb.move(turn=np.arctan2(np.sin(angle), np.cos(angle)))\ndist = np.hypot(dx, dy) - 1.05')
para('角度归一化避免转一整圈。move 循环读取编码器，根据剩余误差发送速度，然后停车。若距预设停车点不足 4 厘米或已过近，不再向前。')
h('旧位不匹配，就尝试新的朝向')
para('依次相对转动 +1.05、−2.10、+2.65、−3.20 弧度，每转一次停下来观察。转动量是相对上次朝向的增量。若看见目标，重新计算位置并驶近，之后再获取一帧确认颜色。')
para('通过后写入 updated.json，保留旧文件。若全部失败就记录 failed。只更新被选中的箱子，占据旧位的其他箱子仍可能保存着过期坐标。')
end('控制范围    /    分段闭环、固定扫描顺序、开阔场地。没有全局路径规划或在线避障。')
page(5,'六十次有效运行的结果','每行 12 次实际仿真    /    盲选组同样执行转向、行驶和复核')
labels={'moved':'搬移','occupied':'占位','static':'静止'}
def label(r):return labels[r['scene']]+(' · 完整' if r['mode']=='raw' else ' · 盲选')
tab(['条件|成功|误选|未复核|成功率 95% 区间']+[f"{label(r)}|{r['success']}/12|{r['wrong']}|{r['missing']}|{float(r['lo']):.1%} – {float(r['hi']):.1%}" for r in data],[115,72,65,84,176])
h('同一条轨迹在旧位就停止，会发生什么？')
para('静止组到旧位时 12 次均符合到达判据，两组搬移任务合计 0/24。继续搜索则找到全部 24 个搬移目标。这是同轨迹前缀的比较，未额外计入仿真次数。')
h('如何理解 12/12？')
para('表中为二项分布精确区间。12 次全成功时下限仍只有约 73.5%。种子仅产生有限布局变体，区间作为描述性参考，不能推出任意环境下都会成功。')
para('按相同种子配对，搬移条件完整组胜 9 次、负 0 次，另 3 次均成功。占位条件胜 12 次、负 0 次。双侧精确 McNemar 检验的未校正 p 值分别为 0.00391、0.00049。')
para('有一次模型位置查询在发车前超时。保留中断日志，按同一种子重启。正式统计包含 60 次有效运行，另有开发试跑未计入。')
end('复核数据    /    trials.csv 给出每轮结果，summary.csv 汇总条件，paired.csv 给出配对检验。')
page(6,'找对箱子需要多少路程和时间？','路程单位为米，时间为仿真秒。均值包括失败任务，错误停车也可能很快。')
tab(['条件|路径|总时间|复核阶段|扫描数|距真目标']+[label(r)+'|'+'|'.join(f'{float(r[k]):.2f}' for k in ['path','seconds','recovery','scans','gap']) for r in data],[109,68,82,89,77,87])
h('读一行    占位条件下的完整组')
para('平均行驶 2.93 米，仿真耗时 27.97 秒。从到达旧位到最后确认平均需要 17.33 秒，包含转动、等待图像、驶近和复核。盲选组较早停车，但 12 次都停在错误对象前。')
h('亲手算第 0 轮')
code('elapsed = 48.00 - 15.30       # 32.70 s\nrecovery = 48.00 - 26.00      # 22.00 s\npath = np.linalg.norm(np.diff(xy,axis=0),axis=1).sum()')
para('事件时间取自仿真时钟。start 为编码器时间，其他观察事件使用图像时间。路径使用事件索引间的真值采样点累加。异步回调存在时间差，计时包含控制和消息等待，不等于真实硬件耗时。')
para('路径仅累计车体中心平移。原地转向会耗时，却不一定增加明显路程。若接下来比较搜索策略，应同时报告转角或能耗。')
end('查询    /    在 trials.csv 筛选 scene=occupied、seed=0、mode=raw，路径约 3.006 米。')
page(7,'找到了目标，地图就一定准确吗？','评价对象    /    比较指定目标在地图中的坐标与搬移后真值，单位为厘米')
tab(['完整组|更新前|更新后']+[labels[r['scene']]+'|'+f"{float(r['before'])*100:.2f}|{float(r['after'])*100:.2f}" for r in data if r['mode']=='raw'],[170,171,171])
para('搬移后旧地图约偏离 1.90 米。重新观察后降至约 24–26 厘米。静止组却从约 0.27 厘米增加到 1.45 厘米，说明直接覆盖旧位置也可能损害精度。')
h('复盘红箱子的两种误差')
para('占位第 0 轮中，红箱真实中心为 (2.350, −1.650) 米，更新后约为 (2.133, −1.639) 米。虽然停车距离合格，地图仍偏离约 21.7 厘米。转向时的里程计偏差和表面深度近似都可能产生误差，尚未分离各自贡献。')
h('适合写入大创报告的结果段落')
para('在三色箱、开阔场地和固定搜索动作的 Gazebo 实验中，加入颜色身份检查的控制器在搬移与旧位被占条件下各完成 12/12 次指定目标到达。移除身份筛选后分别完成 3/12 和 0/12 次。身份复核降低了错选风险，同时增加搜索时间。')
para('本轮沿用轮式里程计，未接入 Study26 的联合优化器。下一步可以保持同一批场景，比较直接覆盖、里程计校正与多视角融合后的再次寻物精度。')
end('报告边界    /    结果支持颜色身份筛选在当前任务中的作用，无法单独归因于语义 SLAM 后端。')
page(8,'从第一条命令开始复现','运行环境    /    Ubuntu 22.04、ROS 2 Humble、Gazebo Classic、可用的 X 显示器')
h('第一步    先复算已有记录')
code('bash replay.sh\nhead -6 summary.csv')
para('在复现包解压目录执行。它用事件和真值重算得分并生成教程，不启动仿真。保留一份原始文件，以免覆盖。')
h('第二步    亲手跑一次占位寻物')
code('source env.sh\nROS_DOMAIN_ID=94 /usr/bin/python3 live.py 0 occupied demo')
para('选用空闲域和全新目录。程序运行无界面的 gzserver。完成后打开 demo/occupied_00，按 initial、arrival、scan、verify 的顺序看图片。对比 map.json 与 updated.json。')
h('第三步    重新运行整批任务')
code('mkdir rerun\ncp *.py *.sh corridor.world rerun/\ncd rerun\nbash run.sh && bash blind.sh && python3 score.py')
para('两个批处理各启动六个隔离域，已有 episode.json 会跳过。若查询超时，保留日志并将未完成目录移走再重试。物理仿真与消息调度存在波动，新运行不要求数值完全相同。')
para('源码附录按文件行号排版，+ 表示同一行续排。车体模型见 study08_world.py，环境变量与消息时间工具见 record_rgbd.py。原始相机深度未逐帧归档，识别器复测应重新启动仿真。')
end('练习    /    在副本中交换左右扫描顺序，保持种子不变，同时比较成功次数和恢复时间。')
for n,(name,lines) in enumerate(pages,9):
 page(n,name,'核心源码    /    对照复现包中的同名文件')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study27    /    '+name)
c.save()
