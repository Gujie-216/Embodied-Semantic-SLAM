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
c=Canvas('../output/pdf/Study10-跨会话地图重定位与动态语义记忆.pdf',pagesize=(596,842))
c.setTitle('Study10｜跨会话地图重定位与动态语义记忆')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 10',9,teal);put(489,794,'2026-12-24',9,muted)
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
import csv,math,textwrap
root=Path('runs/study10')
def read(file):
 with (root/file).open() as f:return list(csv.DictReader(f))
def strip(items):
 global y
 for j,(path,label) in enumerate(items):
  x=42+173*j
  c.drawImage(str(root/path),x,y-124,166,124)
  put(x,y-141,label,9,muted)
 y-=165
app=[]
for name in ['study10_orb.cc','study10_map.py','study10_core.py','study10_chain.py','study10_query.py','study10_angles.py','study10_search.py','study10_eval.py','study10_figures.py','study10_audit.py','study10_build.sh','study10_run.sh','study10_all.sh']:
 lines=[]
 for i,line in enumerate(Path(name).read_text().splitlines(),1):
  for j,s in enumerate(textwrap.wrap(line,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append((str(i) if j==0 else '+',s))
 if name in ['study10_run.sh','study10_all.sh']:
  prev,_,_,old=app.pop()
  lines=old+[('',''),('',name)]+lines
  name='编译与重跑脚本'
 n=math.ceil(len(lines)/49);count=math.ceil(len(lines)/n)
 for i in range(n):app.append((name,i+1,n,lines[i*count:(i+1)*count]))
total=10+len(app)
page(1,'换个起点，机器人还记得它在哪里吗？','Study10   /   跨会话地图重定位与动态语义记忆   /   Gazebo、ROS 2 Humble、ORB-SLAM3、SQLite')
h('第 1 次重访    ·    chain0 / 1_same')
strip([('chain0/1_same/'+s+'.png',l) for s,l in [('start','重启后从新位置出发'),('door','在线控制小车穿过门口'),('final','停在目标前重新观测')]])
p('Study09 每次都从同一位置和朝向启动。本次先保存视觉地图，然后关闭进程。重新启动时，','小车从六个不同位置之一出发，利用图像在旧地图里找回自己的位姿，再访问对象记忆。','场景里有三只同色红箱。目标先被遮挡，再搬到新位置，随后被遮挡、移除，最后回到原位。')
h('读完这份教程，你应该能回答三个问题')
tab(['问题|用什么证据判断|页码','从新起点如何认回旧地图？|地图 ID、跟踪状态、真值误差|3、6','箱子搬动后，旧坐标怎样处理？|数据库版本和末帧对照|4、5、7','摄像头背对地图时怎么办？|单帧测试与原地转向搜索|8'],[211,217,84])
p('先按第 2 页复算，再读第 3 至 8 页的实验。第 9 页是故障定位，第 10 页提供论文写作示例。','本轮共用一张视觉地图。六条序列各含七次重访，验证跨进程的连续记忆，未做跨天耐久测试。')
end('核心区别：视觉地图回答“小车在哪”，语义历史回答“箱子上次在哪、现在能否确认”。')
page(2,'先动手：从零查出一条记忆的变化','在解压后的目录执行。离线复算仅需 Python 3、NumPy、OpenCV、Matplotlib 和标准库 SQLite。')
h('01   查询被遮挡、已搬动和重新出现的目标')
code('R=runs/study10\nDB="$R/chain0/history.sqlite"\nfor n in 0 2 3 4 5 6 7; do\n  /usr/bin/python3 study10_query.py "$DB" "$n"\ndone')
p('每轮都启动一个独立 Python 进程。version 表示第几次写入，last_observed 是最后一次确认的坐标。','第 2、5、6 版 current 应为空。第 3 版 Y 约为 +0.265 m，第 7 版回到约 -0.117 m。')
h('02   重算主实验、消融和搜索结果')
code('/usr/bin/python3 study10_eval.py "$R"\n/usr/bin/python3 study10_figures.py "$R"\n/usr/bin/python3 study10_audit.py "$R"\ncat "$R/summary.csv"')
p('这一步从日志、轨迹、数据库与末帧重算。脚本还逐次检查数据库中的上一个版本是否等于','在线控制器读取的 prior，并在独立进程里读回 42 条记录。派生的 CSV 和图会被更新。')
h('03   重新建图与运行全部仿真')
code('bash study10_all.sh runs/study10_repeat 81')
p('使用空闲 ROS 域和全新相对路径。脚本编译两个 C++ 接口，建图一次，按顺序执行六条序列，','再运行角度与搜索测试。依赖与路径见 Study10.md。无需另开 Gazebo 或启动 Study09。','原实验并行使用隔离域，重跑脚本默认串行。多线程时序可能改变关键帧、误差和成功次数。')
end('注意：离线复算不能重建全部图像输入。需要重新运行仿真，才能复验在线跟踪和控制。')
page(3,'为什么成功加载地图还不够？','读 study10_orb.cc。保存的 atlas.osa 约 3.2 MB，包含 18 个关键帧、1809 个地图点。')
h('01   首访建图并保存')
code('System.SaveAtlasToFile: "runs/study10/atlas"\n# On revisit, use a separate configuration\nSystem.LoadAtlasFromFile: "runs/study10/atlas"')
p('建图进程处理了 69 帧，停车检测到三只箱子。系统退出时写出 .osa。文件名配置不加扩展名。','重访时本机的 ORB-SLAM3 读完地图还会创建一张空白地图。如果直接在新图上初始化，','跟踪状态也可能是 2，却没有恢复旧坐标系。')
h('02   选择已有地图，并请求重定位')
code('atlas->ChangeMap(prior);\nslam.ActivateLocalizationMode();\ntr->mState = ORB_SLAM3::Tracking::LOST;\ntr->mpReferenceKF = frames.front();\ntr->mpLastKeyFrame = frames.front();')
p('prior 是非空地图中关键帧最多的一张，本次只有一张非空图。初始化参考关键帧指针后，首帧','通过 ORB 的重定位分支匹配旧地图。若跟踪器切换到别的地图，接口以返回码 6 退出。','这里使用编译器参数 -fno-access-control 访问当前源码版本的内部成员。它是本地实验适配，','未修改 ORB 库源码，迁移到其他版本时应重新核对字段、状态机与二进制兼容性。')
h('03   怎样查到成功证据？')
code("grep -E 'PRIOR|Relocalized|TRACK' runs/study10/chain0/1_same/orb.log | head")
p('检查 PRIOR 0 18 1809、Relocalized!! 和 TRACK。后者依次记录时间、状态、图号、内点数和 VO 标记。')
end('纸面证据与几何证据缺一不可：程序必须留在旧图，还要通过首帧平移和朝向误差检查。')
page(4,'七次重访如何连成一段历史？','study10_chain.py   /   每条序列启动七个独立进程，每次都从上次提交的数据库继续。')
h('01   序列 0 的真实记录')
first=[r for r in read('sessions.csv') if r['chain']=='0']
tab(['版本|场景|识别状态|上次 Y / m|保存 Y / m|当前可答']+[f"{r['seq']}|{l}|{r['status']}|{float(r['prior_y']):+.4f}|{float(r['saved_y']):+.4f}|"+('是' if r['current']=='1' else '否') for r,l in zip(first,['原位','遮挡','搬动','保持','再遮挡','移除','返回'])],[53,67,101,98,103,90])
h('02   只写新版本，保留旧证据')
code("prev = con.execute('SELECT seq,x,y FROM history '\n                   'ORDER BY seq DESC LIMIT 1').fetchone()\nassert prev[0] == k\nnew = result.get('point') or prior.tolist()")
p('序号检查避免跳过某一会话。得到新坐标就更新，否则保留最后一次确认坐标，并把新状态写入','另一行。遮挡或视线空出时，last_observed 仍在，但查询接口把 current 设成 null。','每个序列独立使用自己的 SQLite 文件。六条序列共享同一首访记录，彼此不会覆盖。')
h('03   末次为什么标记为 moved？')
p('第 7 次的比较基准是最近确认的位置 +0.264 m。虽然目标回到最初的位置，但相对最新记录，','它又移动了约 0.38 m。这也是持续记忆与仅保留首帧的差别。')
end('clear 指旧位置的视线已经空出，无法据此证明目标在整套环境中不存在。')
page(5,'从图像到判断：遮挡还是搬动？','study10_core.py   /   observe 负责判断单帧，navigate 负责运动和连续三帧确认。')
strip([('chain0/'+s+'/final.png',l) for s,l in [('3_move','第 3 次    搬动'),('5_covered','第 5 次    新位置被遮挡'),('6_absent','第 6 次    旧视线空出')]])
h('01   同色物体之间怎样关联？')
p('先根据红色区域和前表面尺度筛选候选。相机内参把像素还原到车体平面，朝向矩阵和车体位置','再将候选放到地图里。取距最近记忆中心最近的候选，距离小于等于 0.15 m 判为 same，','超过 0.15 m 且不超过 0.60 m 判为 moved。超过 0.60 m 时继续检查原位置的深度。')
code('p = rot(-pose[2]) @ (prior - pose[:2])\nu = int(round(319.5 - FX*p[1]/p[0]))\ndelta = np.median(valid) - (p[0] - .30)')
p('先把旧坐标变回车体坐标，u 是预期像素列。箱长 0.60 m，因此前表面比中心近 0.30 m。','检查 24 行、21 列深度窗口。有效比例不足 80% 时不判断。比预期近超过 0.20 m 判遮挡，','比预期远超过 0.20 m 判空出。其余返回 unknown，避免仅凭“没检出红箱”删除旧位置。')
h('02   避免单帧误报')
p('停车后等待 0.8 秒，最多采 10 帧。连续 3 帧得到同一非未知状态才确认，有坐标就取三帧平均。','状态相同不保证物体身份一致。若同色干扰物靠得更近，仍需外观或共现约束。')
end('练习：把第 4 次的参考点改回初始位置，为什么同一个静止的箱子会再次被判成移动？')
page(6,'重定位有多准？先看误差分布','六个起点轮换顺序，使每个起点都覆盖七种会话条件。主实验的初始偏航在正负 3.44 度以内。')
tab(['起点 X / m|通过|首帧平移 mm|偏航误差 deg|停车偏差 mm']+[f"{r['start_x']}|{r['relocalized']} / 7|{float(r['init_mm']):.2f}|{float(r['angle_deg']):.3f}|{float(r['stop_m'])*1000:.2f}" for r in read('starts.csv')],[91,66,116,117,122])
pic(root/'memory.png',495)
p('左图 42 个点中存在重叠。首帧平均平移误差 37.23 mm，最大 86.62 mm，偏航平均绝对误差','0.044 度。起点离建图原点越远，表中的平均平移误差越大。该现象与地图累积误差相容，','本轮没有单独测定原因。右图灰带标出遮挡和移除阶段。保留历史 Y 不等于确认目标还在。')
h('用什么条件判断定位可靠？')
p('检查旧图匹配日志与图号，首个有效位姿的平面误差不超过 150 mm、角度误差不超过 5 度。','定位后，以初次匹配的位姿作为轮式里程计锚点，前向坐标取视觉 30%、对齐后轮式 70%。','停车目标为记忆 X 减 3.55 m。真值只用于事后评分，没有用真值轨迹拟合地图。')
end('七次测量共用一个起点位置，所以分起点报告均值。主实验全部 2071 个已处理帧的跟踪状态均为 2。')
page(7,'消融：冻结记忆会在哪一步出错？','三种离线策略都使用同一批末帧和实际到达的位姿。在线组包含连续复核及真实控制。')
tab(['策略|正确状态|第 4 次保持|第 7 次返回|联合通过']+[f"{l}|{r['correct']} / 42|{r['step4']} / 6|{r['step7']} / 6|{r['joint']} / 42" for l,r in zip(['始终用初始坐标','失去观测后重置','持续更新与保留','在线三帧复核'],read('summary.csv'))],[143,88,94,101,86])
pic(root/'policies.png',490)
p('冻结组的 12 个错误全部集中在保持与返回。失去观测后重置组只在返回时出错，因为它在遮挡后','把参考坐标退回初始位置。持续保留最后确认位置的策略在这两个条件都正确。','联合通过要求旧图重定位通过、到达停车点 0.25 m 内并进入复核、状态正确；目标可见时还要求','定位误差不超过 100 mm。平均停车偏差为 92.29 mm，24 次可见查询的平均定位误差为 54.91 mm。')
h('统计怎样解释？')
p('以整条序列为单位做 64 种符号翻转。持续记忆比冻结和重置分别高 28.57 和 14.29 个百分点，','两项双侧 p 均为 0.03125。六组共享地图和事件顺序，且有多项比较，只能作为探索性结果。')
end('三帧在线与单帧持续记忆都通过 42 次，没有证明连续复核在本组静止场景中有额外优势。')
page(8,'背对地图，能不能靠转向找回来？','独立补测    /    固定位置 (1.35, -0.08) m。每个朝向只做一次单帧测试。')
strip([('angles/'+str(k)+'/view.png',str(k)+' deg    '+l) for k,l in [(0,'成功'),(45,'成功'),(180,'失败')]])
tab(['初始朝向|单帧结果|平移误差|转向补测结果','0 度|成功|7.10 mm|未补测','15 度|成功|12.07 mm|未补测','45 度|成功|20.45 mm|未补测','90 度|失败|无有效值|右转 2 次后恢复','180 度|失败|无有效值|右转 5 次后恢复'],[100,99,110,203])
h('失败后怎样恢复？')
p('两次失败中，跟踪器都转到新地图。接口发现图号改变，以代码 6 退出，防止把错误坐标写进旧记忆。','另开两次仿真，在空旷起点执行有界搜索。每次按轮角右转约 30 度，停车后重新加载旧图，','最多转 6 次。检测到旧地图重定位成功就停止，再用真值检查误差。')
p('90 度起步，实际朝向约 34.59 度时恢复，误差 30.40 mm。180 度起步，实际朝向约 39.97 度','时恢复，误差 16.69 mm。轮角指令与真实转角存在偏差。这里只测试恢复定位，没有继续导航。')
end('45 度成功、90 度失败不能确定临界角。两次补测不并入 42 次主实验，也不能据此推断普遍恢复率。')
page(9,'遇到异常，从哪一步查起？','先确认旧地图证据，再排查位姿和语义状态，最后核对数据库。本页路径相对 runs/study10。')
tab(['文件|核查内容','map/orb.log|是否写完二进制地图','atlas.osa|旧地图文件是否存在，词典与库版本是否一致','chain0/1_same/orb.log|PRIOR、Relocalized!!、每帧地图 ID','chain0/1_same/trajectory.csv|时间、状态、视觉位姿、轮式位姿','chain0/1_same/truth.csv|模拟时间与真值 X、Y、偏航','chain0/1_same/result.json|进入会话时的 prior、投票和输出位置','chain0/history.sqlite|版本 0 至 7 是否连续','sessions.csv 与 replay.csv|在线评分和末帧策略重算','angles.csv 与 search.csv|单帧失败与主动恢复分开核对'],[185,327])
h('如果出现错误，怎样处理？')
p('01   编译失败。先检查 study10_build.sh 的头文件和动态库路径。编译环境要与 ORB 库一致。','02   地图加载失败。通过相对目录运行，检查文件名没有双重 .osa 后缀。不要加载来源不明的地图。','03   返回码 6。记录为旧图未恢复。不要使用新图的零点替代旧位置。先看第 8 页的独立搜索试验。','04   数据库版本不匹配。核对之前进程是否已提交，保留旧目录，另建完整实验目录重跑。','05   复算断言失败。核对数据库、日志和快照是否来自同一轮，不要混用新旧建图结果。')
h('三个自测题')
p('为什么旧图匹配之后还要检查位置误差？为什么清空 current 时保留 last_observed？','如果每次都重置回初始坐标，哪两个会话最容易报告错误状态？答案分别见第 3、4、7 页。')
end('附录源码按实际行号排版。+ 表示一行内折行。请从压缩包运行脚本，避免手动复制长行。')
page(10,'哪些结果可以写进大创报告？','建议标题：受控室内环境中基于旧地图重定位的跨会话语义对象记忆复核')
h('实验分析示例')
p('在双房间 Gazebo 场景中，我们通过 ORB-SLAM3 建立并保存视觉地图，以六个不同起点轮换','执行六条七会话序列。42 次重访均在旧地图上通过初始位姿检查，平均平面误差为 37.23 mm。','在共享末帧的对照中，固定首访坐标、失去观测后重置以及持续保留最后确认位置三种策略的','状态正确率分别为 71.43%、85.71% 和 100%。差异集中于搬动后保持静止及返回原位两个事件。','在独立的单帧朝向测试中，90 度和 180 度起步未恢复旧地图；原地搜索分别经过 2 次与 5 次','转向后恢复定位。该结果说明在当前视角条件下，改变观测方向具有进一步研究价值。')
h('这些结论还不能从本轮数据推出')
tab(['已验证|仍需实验','跨进程保存视觉地图和语义历史|跨天、光照变化和大幅环境重构','固定房型、近似正向起步|任意起点、任意朝向和未知房间','静态旧地图上的定位|持续地图更新及地图合并','三个红箱中的单目标记录|多目标交叉、遮挡后身份互换','有界搜索恢复位姿|恢复后完整导航、避障和实车安全'],[240,272])
h('怎样设计下一轮独立验证？')
p('冻结阈值，另建若干房型和独立地图。随机化事件顺序、起点与偏航，让部分场景不发生搬动。','提前规定重定位失败如何计分，同时报告错误接受、超时、搜索代价和恢复后的任务成功率。','本轮用离散会话模拟长期变化，不应把七次重访描述为七天，也不应把共享地图当作六个独立环境。')
end('本轮关键证据是旧图复用、数据库版本连续与丢失观测时的查询行为。原始文件和复算脚本均在复现包内。')
for i,(name,index,count,lines) in enumerate(app,11):
 page(i,name,f'源码附录    /    {index} of {count}      对应压缩包中的原文件。左侧为行号，脚本交界处重新编号。')
 for n,t in lines:
  put(42,y,n,8,teal,'mono');put(67,y,t,8.2,muted if t.strip().startswith('#') else ink,'mono');y-=11.7
 end('阅读顺序建议：先看 chain 的 run 和 core 的 navigate，再追踪 C++ 接口、SQLite 查询与统计。')
c.save()
