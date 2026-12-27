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
c=Canvas('../output/pdf/Study09-在线视觉SLAM与持久化语义记忆.pdf',pagesize=(596,842))
c.setTitle('Study09｜在线视觉SLAM与持久化语义记忆')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 09',9,teal);put(489,794,'2026-12-24',9,muted)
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
import csv,math,textwrap,statistics
root=Path('runs/study09')
def read(f):
 with (root/f).open() as fp:return list(csv.DictReader(fp))
a=read('data/audit.csv');b=read('v2/audit.csv')
s=read('v2/sessions.csv');comp=read('v2/comparison.csv')
def value(folder):
 return json.loads((root/folder/'result.json').read_text())
def strip(items):
 global y
 for j,(f,l) in enumerate(items):
  x=42+173*j
  c.drawImage(str(root/f),x,y-124,166,124)
  put(x,y-141,l,9,muted)
 y-=165
def sumcol(rows,key):return sum(int(x[key]) for x in rows)
def mean(rows,key):return statistics.mean(float(x[key]) for x in rows)
appendix=[]
for name in ['study09_orb.cc','study09_live.py','study09_world.py','study09_detect.py','study09_query.py','study09_eval.py','study09_report.py','study09_build.sh','study09_run.sh','study09_batch.sh']:
 lines=[]
 for i,line in enumerate(Path(name).read_text().splitlines(),1):
  for j,t in enumerate(textwrap.wrap(line,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append((str(i) if j==0 else '+',t))
 if name in ['study09_query.py','study09_run.sh','study09_batch.sh']:
  prev,idx,count,old=appendix.pop()
  lines=old+[('',''),('',name)]+lines;name=prev+' + '+name
 count=math.ceil(len(lines)/48)
 size=math.ceil(len(lines)/count)
 for i in range(count):appendix.append((name,i+1,count,lines[i*size:(i+1)*size]))
total=9+len(appendix)
page(1,'重启以后，小车还能找到原来的红箱吗？','Study09    /    在线视觉 SLAM、跨房间导航与持久化语义记忆    /    大创实验手册')
h('从一次跨房间查询开始    ·    修正版 c1')
strip([('v2/c1/same/'+n+'.png',l) for n,l in [('start','01   在第一间房启动'),('door','02   穿过门口'),('final','03   停车，重新识别红箱')]])
p('小车第一次到达第二间房时，选择三只红箱中横向居中的一只，记录它的平面坐标和对象 ID。','随后退出 Python、ORB-SLAM3 和 Gazebo。再次启动时，机器人从 SQLite 读出历史坐标，','据此设定停车点。相机连续观测三次得到一致状态后，程序写入本次查询结果。')
h('本实验要回答的三个问题')
tab(['问题|怎么验证|看哪一页','位姿是否参与控制？|查看每帧位姿和速度计算|3','数据库能否跨进程恢复？|独立进程查询原位、搬动、遮挡、移除|4 至 5','状态对了，坐标也一定对吗？|分别统计状态、定位和导航|6 至 8'],[165,253,94])
p('先读第 2 页，亲手查一次数据库。第 9 页是论文写作示例。附录收录本轮新增的主要可执行源码。','绿色地标已移除。每次从同一个起点、同一个朝向重建视觉地图。保存的是对象记录，','没有保存 ORB 地图，也没有验证从未知起点重定位。')
end('实验范围：已知直通门的两房间走廊，局部反馈控制。没有执行任意目标全局规划或动态绕障。')
page(2,'复现第一步：不启动仿真，查一次记忆','在解压目录执行。Python 需安装 NumPy、OpenCV 和 Matplotlib。')
h('01   对同一个 ID 提出四次查询')
code('D=runs/study09/v2/c1\n/usr/bin/python3 study09_query.py "$D/memory.sqlite"\nfor v in same move hidden absent; do\n  /usr/bin/python3 study09_query.py "$D/$v/after.sqlite"\ndone')
p('第一条读建档时的基线。循环每次启动一个新进程，查看四种条件各自的快照。','观察 last_observed 和 current。遮挡与移除时仍保留最后观测坐标，但 current 应为 null。')
h('02   复算结果并核对数据库')
code('R=runs/study09\n/usr/bin/python3 study09_eval.py "$R/data"\n/usr/bin/python3 study09_eval.py "$R/v2"\n/usr/bin/python3 study09_report.py "$R"')
p('复算读取原始日志、末帧和数据库。仅保存了起点、过门与末帧等关键观测，不能从这些图片','重新生成完整 SLAM 轨迹。完整验证需要重新启动下面的仿真。')
h('03   在本机环境重新运行')
code('bash study09_build.sh\nbash study09_batch.sh runs/study09/new 73 1\n# Repeat with case IDs 2 through 6 in the same new root.')
p('第二条命令依次执行建档和四次独立重启。73 为未占用的 ROS 域号，1 是场景编号。','运行初版使用 study09_run.sh，目录另选。需要 ROS 2 Humble、Gazebo Classic 和本机已编译的','ORB_SLAM3、词典、Pangolin 及相关插件。详见 Study09.md。请保留原始数据目录。')
end('确认成功：新目录中出现 memory.sqlite，四个查询子目录各有 after.sqlite、结果 JSON 和轨迹 CSV。')
page(3,'把视觉位姿接入小车的控制回路','study09_orb.cc 负责跟踪，study09_live.py 负责传感器同步、导航、语义判断和数据库写入。')
h('01   为什么要把相机位姿求逆？')
code('auto T = slam.TrackRGBD(rgb,depth,t).inverse();\nauto p = T.translation();\nauto R = T.rotationMatrix();')
p('TrackRGBD 返回从地图到相机的变换。求逆后，平移分量才表示相机在地图中的位置。','相机坐标右、下、前对应小车的负 Y、负 Z、正 X，所以取 X = p[2]，Y = -p[0]。','输入深度是浮点米，配置中的 DepthMapFactor 为 1。不要照搬以前 PNG 文件的 5000。')
h('02   每处理一帧，就决定下一步怎么走')
code('goal = 6.4 if prior is None else prior[0]-3.55\nx = .30*x + .70*self.pose[0]  # enhanced only\nv = min(.53, max(.06, 1.2*(goal-x)))\nw = np.clip(-1.5*yaw-.47*y, -.35, .35)')
p('首访沿走廊前进约 6.4 m，重访停在历史目标前方约 3.55 m。前方越近，线速度越小。','偏向左侧或车头向左时，角速度为负，把小车转回走廊中心。修正版仅融合前进坐标，','横向和偏航仍由 ORB 提供。系数是探索性设置，未用独立测试集标定。')
h('03   哪些情况会停车？')
p('达到目标后先制动，等待 0.8 秒再复核。跟踪状态异常立即发停车指令，连续五次异常则退出。','视觉与车轮位移增量差大于 0.45 m，或中央深度中位数小于 0.65 m 时中止。','早期试跑曾因两帧相隔 1.625 秒而误判跳变，因此采用增量差。该试跑未并入正式结果。','这是研究用保护逻辑，不能替代硬件急停、安全激光或实时看门狗。')
end('代码导航：Tracker.track 发送 RGB-D，Navigator.navigate 根据估计位姿发布速度。真值只进入评分。')
page(4,'一条记忆怎样跨进程保存？','数据库表 memory 保存 id、x、y、state。四次独立查询都从同一个基线出发，避免条件互相污染。')
h('01   先写入，再关闭连接')
code("conn.execute('INSERT OR REPLACE INTO memory VALUES(?,?,?,?)',\n             ('red_box_01', *point, result['status']))\n# Commit on leaving the context, then close the connection.\nconn.close()")
p('数据库提交后才退出本次进程。每次重新启动都用相同对象 ID 读出一行，查询结束后将新状态','写到当前条件的 after.sqlite。基线文件保持不动，搬动条件不会改变随后遮挡条件的初值。')
h('02   手算 c1 的重访停车点')
lr=value('v2/c1/learn');mr=value('v2/c1/move')
p(f"建档结果为 ({lr['point'][0]:.4f}, {lr['point'][1]:.4f}) m。重访目标 X = {lr['point'][0]:.4f} - 3.55 = {mr['goal']:.4f} m。",f"搬动后观测为 ({mr['point'][0]:.4f}, {mr['point'][1]:.4f}) m。新旧坐标的欧氏距离为 {math.dist(lr['point'],mr['point']):.3f} m。",'这个距离超过 0.15 m，又没有超过 0.60 m，所以判断为 moved，保存同一 ID 下的新坐标。')
h('03   读取时区分当前和历史')
tab(['状态|current 返回值|含义','learned / same|当前坐标|建档或重新确认','moved|更新后的坐标|保留 ID，位置改变','occluded|null|近处物体挡住旧位置','clear|null|旧位置的视线穿过了预期表面','unknown|null|证据不足或没有这个对象'],[147,144,221])
p('clear 只说明旧位置当前没有观测到预期物体。不能由此断定它已从整个环境消失。')
end('关键限制：这里验证了单对象记录的保存与恢复。没有跨次加载关键帧、地图点或进行全局地图合并。')
page(5,'红箱不见了，怎样区分搬动和遮挡？','以下三张图均来自修正版 c1。红箱间距固定，主目标在搬动条件下横移 0.38 m。')
strip([('v2/c1/'+v+'/final.png',l) for v,l in [('move','搬动    moved'),('hidden','被遮挡    occluded'),('absent','原位置空出    clear')]])
h('01   先看候选与历史中心的距离')
code('candidate = min(points, key=lambda p: np.linalg.norm(p-prior))\ngap = np.linalg.norm(candidate-prior)\nif gap <= .15: return "same", candidate\nif gap <= .60: return "moved", candidate')
p('先用红色和正面宽度筛选箱子，再变换到同一平面坐标系。最近候选超过 0.60 m 时继续检查深度。','这条规则依赖干扰箱离原目标够远。若其他同色物体进入 0.60 m 范围，就有误认风险。')
h('02   把记忆位置投回画面，沿原视线看深度')
code('p = rot(-pose[2]) @ (prior-pose[:2])\nu = int(round(319.5 - FX*p[1]/p[0]))\nsamples = z[266:290, u-10:u+11]\ndelta = np.median(valid) - (p[0]-.30)')
p('预期正面深度等于中心前向距离减 0.30 m。有效深度少于 80% 不判断。观测近了超过 0.20 m，','说明有遮挡。远了超过 0.20 m，说明原视线已空出。其余情况返回 unknown。','停车后最多检查 10 帧，连续 3 帧状态一致才接受；对有坐标的候选取这 3 帧均值。','本轮是静止复核，没有检验三帧里不同候选是否可能产生相同状态。')
end('练习：预期正面为 3.25 m，实测 1.90 m 和 5.40 m 各是什么状态？答案依次是遮挡和原位空出。')
page(6,'为什么初版判断正确，坐标却偏了？','比较两轮在线运行。初版在第 5 组未能建档，对应四次查询无法启动，保留为未完成任务。')
tab(['指标|初版|修正版','成功建档|5 / 6|6 / 6','实际执行查询|20 / 24|24 / 24','已执行查询中状态正确|20 / 20|24 / 24','计划查询中联合通过|11 / 24|24 / 24','已执行查询的平均停车偏差|147.70 mm|56.96 mm','可见目标的平均定位误差|133.68 mm|33.19 mm'],[240,137,135])
pic(root/'forward.png',480)
p('修正版 c1 原位查询中，橙线表示 ORB 前进估计减真值，蓝线为轮式，绿线为融合。','本次直行地面摩擦较高，轮式估计很准。视觉前向偏差会使小车提早停车，也会影响目标坐标。','初版第 5 组砖墙纹理与红箱连通，检测器误判为触边。修正版增加蓝通道限制与 5 像素开运算。','两轮同时改变视觉筛选和前向融合，因此表中的差值不能直接分配给某一个模块。')
end('联合通过要求过门、距指定停车点不超过 0.25 m、状态正确，且可见目标的定位误差不超过 0.10 m。')
page(7,'把检测、位姿和历史记忆拆开比较','下表前五行复用修正版的末帧与轨迹。末行是实际在线连续三帧结果。')
labels=['旧坐标直接返回','无上限最近邻','视觉位姿','轮式位姿','前向融合','在线修正版']
tab(['方法|状态正确|状态与位置均通过|可见目标均误差']+[f"{label}|{x['state_ok']} / 24|{x['strict']} / 24|{float(x['mean_error_mm']):.2f} mm" for label,x in zip(labels,comp)],[154,102,140,116])
pic(root/'results.png',485)
p('左图显示原位和搬动时的在线定位误差。右图比较标签正确次数，以及再加定位条件后的通过次数。','旧坐标组只在原位条件判对，误差均值只有 6 个样本。其余各行按 12 个可见且状态正确样本计算。','表中不含导航条件。即使离线切换位姿源，实际小车走过的轨迹也不会改变。','轮式位姿在本轮末帧更准。融合在侧滑或转弯时是否更好，必须另设干扰条件验证。')
h('按场景配对，而不是把帧当样本')
p('先对每组四种查询求通过比例，再枚举六组差值的 64 种正负号。末帧融合与视觉相比提高','50 个百分点，双侧符号翻转 p = 0.03125。多项探索比较未校正，设计参数也使用了首轮反馈。')
end('避免过度解读：六组共用同一房型和起始姿态，不能用这里的满分推断未知房间或任意起点的表现。')
page(8,'像研究者一样核查失败样本','从结果表回到原始观测。按顺序排查建档、位姿估计、状态判定和数据库。')
h('第 5 组    /    现场图像能看见三只，程序却只接受两只')
strip([('data/c5/learn/final.png','初版 c5    unknown'),('v2/c5/learn/final.png','修正版 c5    learned'),('v2/c5/hidden/final.png','重启后 c5    occluded')])
code("mask = ((rgb[:,:,2]>90) & (rgb[:,:,1]<35) & (rgb[:,:,0]<35))\nkeep = cv2.morphologyEx(mask.astype('uint8'),cv2.MORPH_OPEN,\n                        np.ones((5,5),np.uint8))")
p('开运算先腐蚀再膨胀，切断细小连接。这里额外约束蓝色通道，减少砖墙纹理混进红色掩膜。','处理仅针对仿真颜色规则，不能替代真实物体检测器。')
h('从哪张表定位问题？')
tab(['文件或字段|排查内容','audit.csv|全部计划条件；no_baseline 表示无法查询','sessions.csv|已建档组的帧数、跟踪、过门、停车与坐标误差','trajectory.csv|时间、跟踪状态、视觉 X / Y / 航向 / 高度、轮式位姿','orb.log 和 server.log|跟踪异常、地图重建、Gazebo 传感器启动','readback.csv|单独打开 SQLite 后，是否错误返回过期坐标','replay.csv|同一末帧切换位姿源后，关联结果怎样变化'],[165,347])
end('自测：把 red_box_99 作为脚本的第二个参数，会返回 unknown。数据库按只读方式打开。')
page(9,'大创汇报与论文实验分析','建议标题：固定起点下基于在线 RGB-D 定位的跨会话语义记忆复核')
h('可用于实验章节的文字')
p('在移除已知绿色地标的双房间仿真中，我们设置六组纹理、箱体位置和干扰间距条件。每组先','建立一个目标记录，再独立重启系统，测试原位、搬动、遮挡和原位空出。修正版累计完成','30 次运行，处理 2472 帧，24 次重访均通过导航与语义联合标准。12 次可见目标的平均定位','误差为 33.19 mm。独立读取查询快照时，遮挡和原位空出条件均未将历史坐标返回为当前位置。','同轨迹末帧对照中，轮式位姿的平均误差为 9.93 mm，低于前向融合的 33.32 mm。')
h('答辩时，哪些说法需要限制？')
tab(['可以陈述|暂时不能推出','控制时在线处理同步 RGB-D|满足固定实时帧率或硬实时要求','进程退出后 ID、位置和状态仍可读取|任意起点的地图重定位已经解决','两房间直线过门和局部速度反馈|自主探索未知楼层、全局规划或绕障','相同观测的位姿消融|重新运行不同控制器也会取得相同成绩','固定起点的受控实验|真实机器人上的长期泛化能力'],[230,282])
p('修正版已处理帧均返回跟踪状态 2。最大相邻处理间隔 1.125 s，不能将其等同于无丢帧。','仿真相机标称 8 Hz。程序只留存关键图像和位姿日志，不能用这些文件回放所有视觉输入。')
h('下一组试验怎样更有说服力？')
p('冻结参数后更换房型、起点和光照。加入遮挡与同色物体交叉运动，并用回环或重定位建立跨会话','坐标关系。对轮式、视觉和融合分别执行在线控制，报告失败次数、定位误差与每次重访耗时。')
end('附录中的 + 表示原源码行折行。源码包还包含复用的 Study08 车体、相机和测量模块。')
for i,(name,index,count,lines) in enumerate(appendix,10):
 page(i,name.replace('study09_','') if len(name)>34 else name,f'附录    /    {index} of {count}      左侧为脚本行号。文件交界处行号重新开始。')
 for n,t in lines:
  put(42,y,n,8,teal,'mono');put(67,y,t,8.2,muted if t.strip().startswith('#') else ink,'mono')
  y-=11.7
 end('先读 navigate 和 observe，再追踪 TrackRGBD、数据库提交与离线评价。建议直接运行随附源文件。')
c.save()
