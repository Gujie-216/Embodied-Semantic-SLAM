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
c=Canvas('../output/pdf/Study08-多源语义记忆与自主闭环复核.pdf',pagesize=(596,842))
c.setTitle('Study08｜多源语义记忆与自主闭环复核')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 08',9,teal);put(489,794,'2026-12-24',9,muted)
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
import textwrap,math,csv,statistics
root=Path('runs/study08/data')
def rows(name):
 with (root/name).open() as fp:return list(csv.DictReader(fp))
online=rows('online.csv')
pairs=rows('paired.csv')
summary=rows('summary.csv')
policies=['fixed','active','smooth','robust']
names=['固定向左','视觉选边','限加速度','综合策略']
def group(k):return [r for r in online if r['policy']==k]
def good(k,mu=None):return sum(int(r['success']) for r in group(k) if not mu or r['mu']==mu)
def mean(k,col):return statistics.mean(float(r[col]) for r in group(k))
def record(name):return next(x for x in online if x['run']==name)
def trio(paths):
 global y
 for i,(path,caption) in enumerate(paths):
  x=42+i*173
  c.drawImage(str(root/path),x,y-124,166,124)
  put(x,y-140,caption,9,muted)
 y-=166
appendix=[]
for name in ['study08_world.py','study08_live.py','study08_vision.py','study08_eval.py','study08_figures.py','study08_run.sh']:
 lines=[]
 for i,line in enumerate(Path(name).read_text().splitlines(),1):
  for j,s in enumerate(textwrap.wrap(line,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append((str(i) if j==0 else '+',s))
 count=math.ceil(len(lines)/49)
 size=math.ceil(len(lines)/count)
 for i in range(count):appendix.append((name,i+1,count,lines[i*size:(i+1)*size]))
total=9+len(appendix)
page(1,'小车打滑后，还能认回原来的箱子吗？','Study08   /   ROS 2 Humble 与 Gazebo 差速小车实验    •    8 个场景，4 种策略，32 次运行')
h('先看一次在线复核    /    robust3')
trio([('robust3/initial.png','01   三个红箱，建档中间箱'),('robust3/blocked.png','02   蓝板挡住目标'),('robust3/final.png','03   转向换位，再次观察')])
p('看中图。车载相机还能看见红色，但可见红箱不一定是它要找的目标。程序先判断能否关联，','再根据蓝板所在方向转弯、驶向侧面、转回并重新拍摄。最后检查新坐标能否匹配原记忆。')
h('这一轮把哪些环节接了起来？')
tab(['问题|使用的观测|读哪部分','小车实际走了多远？|左右轮关节角与独立评分真值|第 3 页','轮子空转时还能定位吗？|绿色地标的 RGB-D 观测|第 4 页','需要往哪一边移动？|蓝板在画面中的位置|第 5 页','综合策略改善了什么？|配对运行、分组和消融|第 6 至 8 页','怎样写进大创报告？|结论边界、示例与自测|第 9 页'],[153,221,138])
p('这是已知两房间布局下的局部自主复核，机器人用真实的仿真轮关节反馈控制动作。','绿色地标的位置已知，视觉定位依赖这个先验。实验没有运行在线 ORB-SLAM3 或通用路径规划。')
end('建议先运行第 2 页的复算命令，再看第 5 页的失败样本。附录源码可按函数名对照阅读。')
page(2,'复现顺序：先查表，再让小车动起来','在解压后的实验目录或项目 rgbd-simulation 目录执行。复算和重新采集使用不同命令。')
h('01   不启动仿真，复核已经保存的 32 次运行')
code('D=runs/study08/data\n/usr/bin/python3 study08_eval.py "$D"\n/usr/bin/python3 study08_figures.py "$D"\ncat "$D/paired.csv"')
p('系统 Python 需要 NumPy、OpenCV 和 Matplotlib。复算从 PNG 和浮点深度重新检测目标，','并检查在线保存的答案。输出会更新派生表和图，原始采集文件不变。')
h('02   在 ROS 2 Humble 和 Gazebo Classic 上亲手跑一次')
code('D=runs/study08/repeat01\nbash study08_run.sh "$D" 93 robust 3\ncat "$D/robust3/result.json"')
p('脚本加载 ROS，启动独立 gzserver，自动过门、建档、生成蓝板、复核，最后关闭该仿真。','93 是 ROS 域号。使用空闲域和新的输出路径，避免其他控制器发送速度。无需先启动 Study03。')
h('03   重跑完整对照，另选一个新目录')
code('D=runs/study08/repeat02\nfor p in fixed active smooth robust; do\n  bash study08_run.sh "$D" 93 "$p" 1 2 3 4 5 6 7 8 || break\ndone\n/usr/bin/python3 study08_eval.py "$D"\n/usr/bin/python3 study08_figures.py "$D"')
p('若缺少关节或相机消息，查看该次运行的 log。需要 gazebo_ros、gazebo_plugins、cv_bridge、','message_filters 和 SciPy。单例只查看 result.json，完整绘图要求四组各八次全部齐备。')
end('不要覆盖已有目录。重新采集会受到仿真步进和消息时序影响，建议留存每次的原始记录。')
page(3,'差速底盘怎样穿过房门？','study08_world.py 生成场景，study08_live.py 的 encoder 和 move 函数完成车轮反馈控制。')
pic(root/'routes.png',500)
h('01   先把轮子的角度换成距离')
p('左右轮半径 0.10 m，轮距 0.43 m。沿前进方向是 X，左侧是 Y。门位于 X = 3.5 m，宽 1.9 m。','圈数来自 /joint_states。每次取轮角增量乘半径，得到左轮和右轮的增量 l、r。')
code('angle = (r - l) / .43\nyaw = self.pose[2] + angle / 2\ndistance = (l + r) / 2\ndx, dy = np.cos(yaw)*distance, np.sin(yaw)*distance')
p('两轮同走 0.10 m 时直行。左轮后退 0.10 m、右轮前进 0.10 m 时，原地左转约 26.65 度。','轮式里程计假定无滑动。物理引擎降低摩擦后，轮子的滚动距离可能超过车身真正走过的距离。')
h('02   怎样避免拿正确答案控制小车？')
p('score 回调只把 /truth 保存到 truth.csv。控制器读轮角、RGB 和深度，评分程序再读车体真值。','按真值轨迹检查车身中心穿过门口并进入第二间房。没有用碰撞传感器验证全程零接触。')
end('图中折线为车体实际路径。红块是三个箱子，蓝线是遮挡板。固定向左与视觉选边在这里走向不同。')
page(4,'打滑时，怎样用相机校正位置？','绿色地标的已知正面中心为 (9.50, 0) m，红箱中心真值仅供布景和事后评分。')
h('01   从像素反投影到车体平面')
code('FX = 320 / np.tan(.6)\nforward = z\nleft = (319.5 - u) * z / FX')
p('图像宽 640 像素，水平视场角 1.2 弧度。u 比中心小，点就在车体左方。z 是光轴深度。','landmark 在绿色区域上部选取一排有效像素，拟合地标正面的直线。斜率给出朝向角，','再把两端点旋回世界坐标轴方向，用已知地标中心减去相对位移，得到车体位置。')
h('02   用分歧调整轮式里程计的权重')
code('gap = np.linalg.norm(wheel[:2]-vis[:2]) + 3*abs(wheel[2]-vis[2])\nweight = min(.15, .025/max(.001, gap))\npose = weight*wheel + (1-weight)*vis')
p('普通融合保留 15% 的轮式估计。综合策略把角度差按约 3 m 的观察距离折算成米，叠加位置差。','例如两源相差 0.50 m、朝向一致时，轮式权重降为 5%。这是手工设定的规则，没有概率含义。','地标被裁切或无法识别时回退到轮式估计。当前朝向接近零，跨越正负 π 时需要另做角度处理。')
h('03   先确认红箱正面足够完整')
p('detect 对红色区域分连通域，在箱体上部取一条扫描线，剔除侧面，检查正面宽度是否接近','0.60 m，容差为 0.05 m。取正面中点，沿箱体前后方向再加 0.30 m 得到中心。','select 将所有候选变换到世界平面，选择离首帧记忆最近的一只，距离超过 0.10 m 就拒答。')
end('与 Study07 的区别：本轮固定关联门限，重点检验在线动作和位姿融合。结果不能证明动态门限更优。')
page(5,'从一次认错箱子开始读代码','active7    /    有时机器人成功地追踪了一个错误的目标。先检查建档，再检查匹配。')
trio([('active7/initial.png','A   首帧已偏航'),('active7/blocked.png','B   遮挡后仍有候选'),('active7/final.png','C   未触发移动')])
h('01   为什么后面没有换视角？')
bad=json.loads((root/'active7/result.json').read_text())
p(f"首帧选离图像中央最近的箱子。记忆的 Y 为 {bad['memory'][1]:.3f} m，目标实际在 Y = 0 m。",'挡板出现后，程序仍能找到与错误记忆一致的干扰箱。它认为已有答案，所以方向记为 0。','综合策略在三只箱子都被检测到时，改为选择横向排序居中的箱子。这依赖预先知道目标的顺序。')
code("if policy=='robust' and len(boxes)==3:\n    return sorted(boxes,key=lambda p:p[1])[1]")
h('02   如何决定往哪里走？')
p('choose 统计蓝色像素。挡板重心在画面左边就向右转，反之向左。小车转约 90 度，前进','0.94 m，再转回。若未匹配且还能看见地标，航向偏差大于 0.015 rad 时允许补转一次。','综合策略建档前多拍一张，先用地标修正航向和不足的前进量。低摩擦时配合速度斜坡减小空转。')
code('ramp = .18*(now[0]-old[0]+.04)/scale\nbrake = np.sqrt(.32*abs(err)/scale)\nspeed = np.sign(err)*min(abs(speed),ramp,brake)')
end('速度上限取反馈速度、启动上限和制动上限三者的最小值。转弯时 scale 为半轮距，直行时为 1。')
page(6,'四种在线策略的配对对照','每组 8 次。按相同编号配对，每个编号固定地面、遮挡方向和干扰箱间距。')
tab(['组别|策略差异|普通地面|低摩擦|合计']+[f"{names[i]}|{label}|{good(k,'0.85')} / 4|{good(k,'0.105')} / 4|{good(k)} / 8" for i,(k,label) in enumerate(zip(policies,['复核固定向左','根据蓝板选择方向','选边并限制加减速','再加预校正、排序和变权']))],[96,196,80,73,67])
pic(root/'outcomes.png',500)
h('联合成功的三个条件')
p('车体中心通过门口并进入第二间房；遮挡时拒绝关联；最后认对目标且二维定位误差不超过 100 mm。','实际固定组也执行相同的末帧补转逻辑。综合组相对限速组同时改变多项，不能拆解成单项因果结论。')
tab(['指标|固定向左|视觉选边|限加速度|综合策略']+['平均用时 s|'+'|'.join(f"{mean(k,'duration_s'):.2f}" for k in policies),'平均路程 m|'+'|'.join(f"{mean(k,'travel_m'):.2f}" for k in policies)],[115,97,97,97,106])
end('耗时为首条轮角消息至最终图像的模拟时间。快速结束可能源于提前误答，不能单凭耗时判断优劣。')
page(7,'逐条检查：哪一种失败最常见？','读 online.csv。每列是一次实际运行的最终结果，不将离线重算的估计器混入在线统计。')
def result(k,i):
 x=record(k+str(i))
 return {'correct':'正确','reject':'未答','bad_position':'超差','wrong_id':'错箱'}[x['final']]
tab(['场景|地面 / 蓝板|固定向左|视觉选边|限加速度|综合策略']+[f"{i}|{'低摩擦' if (i-1)%4>=2 else '普通'} / {'左' if i%2 else '右'}|"+'|'.join(result(k,i) for k in policies) for i in range(1,9)],[48,110,86,86,86,96])
p('超差表示关联到了目标，但位置误差大于 100 mm。未答表示没有可接受候选。错箱是身份错误。','评分使用真值把选中的观测转换回世界平面，距已知目标中心 0.20 m 内标为同一身份。','离线身份容差只用于评分，控制器没有读取箱子真值。')
h('配对统计怎么读？')
tab(['对比 A / B|A 胜|B 胜|相同|双侧 p 值']+[f"{x['a']} / {x['b']}|{x['wins']}|{x['losses']}|{x['ties']}|{float(x['exact_mcnemar_p']):.4f}" for x in pairs if x['a']=='robust'],[185,70,70,70,117])
p('精确 McNemar 检验只看同一场景中两组一成一败的情况。两组都成功或都失败记为相同。','只有 8 对且场景结构高度相似。多项比较未校正，综合组也是看到早期失败后设计的，结果属于探索性。')
end('不能把 32 次运行当成 32 个独立环境，也不能把成功率的观察差异写成已证明的普遍优势。')
page(8,'怎样区分控制收益和融合收益？','把已经走过的轨迹固定下来，重新切换位姿来源。下表是离线回放，不增加在线试验次数。')
h('01   在综合策略的八条轨迹上替换位姿估计')
s=[x for x in summary if x['policy']=='robust' and x['mu']=='all']
tab(['估计方式|联合成功|未回答|定位超差|正确时均误差']+[f"{label}|{x['joint']} / 8|{x['unanswered']}|{x['bad_position']}|"+(f"{float(x['mean_mm']):.2f} mm" if x['mean_mm'] else '无正确样本') for x,label in zip(s,['仅轮式','视觉优先','固定权重融合','变权融合'])],[151,85,77,80,119])
p('视觉优先与变权融合均成功 7 次，视觉优先的正确样本平均误差更小。当前场景有精确地标先验，','尚无证据表明变权融合比视觉优先更好。视觉优先在地标不可用时也回退到轮式估计。','离线重算固定了实际拍摄位置和重试动作。不能将它解释为替换控制器后重新执行的成绩。')
h('02   唯一未通过的综合组样本    /    robust7')
trio([('robust7/initial.png','建档成功'),('robust7/blocked.png','蓝板遮挡'),('robust7/final.png','末帧地标检测未通过')])
p('末帧红箱候选仍在，但绿色地标未通过有效性检查。程序回退到轮式估计，此时平面位置偏差','约 534 mm，候选未通过 100 mm 的关联门限。补转逻辑也需要可用的地标航向，因此未触发。','可测试的改进是让机器人在地标缺失时进行有限角度搜索，并设置最大转角、时间和终止条件。')
end('思考题：直接扩大门限可能找回真目标，也可能接受邻近的干扰箱。请同时统计误认和未答。')
page(9,'从实验结果写到论文','下段可以作为初稿。使用时保留场景条件、样本单位、失败情况和统计限制。')
h('实验分析示例')
p('在双房间 Gazebo 场景中，我们将两种地面摩擦系数与两个遮挡方向组合，每种组合使用两组','干扰箱间距，形成八个配对场景。四种策略各运行八次。全部运行均通过门口。固定向左、','视觉选边、限加速度和综合策略分别完成 2、4、5、7 次联合任务。低摩擦条件下，综合策略','成功 3/4，固定向左为 0/4。综合策略的平均任务时间为 33.58 s，固定向左为 23.50 s。','综合策略相对固定向左的精确 McNemar 双侧 p = 0.0625，未达到常用的 0.05 显著性水平。','相同轨迹上的视觉优先回放也成功 7/8。现有结果支持进一步测试控制与建档改进，不能单独','归因于融合公式。')
h('从哪份文件查证？')
tab(['文件|可以核查什么','online.csv|32 次在线动作、耗时、末帧状态与联合成功','motion.csv|初次轮式与真值 X、转角、记忆误差','decisions.csv|32 条轨迹乘四种位姿来源的回放结果','summary.csv|按策略、位姿来源和摩擦条件分组','paired.csv|配对胜负、相同次数和双侧检验','每次的 result.json|轮式估计、地标估计、候选、动作与答案','encoder.csv / truth.csv|轮角、积分轨迹与独立车体轨迹'],[165,347])
h('下一组验证应怎样做？')
p('冻结代码和参数，留出新房间与新箱子排列。分开移除排序建档、预校正与动态权重，','再加入地标不可见、未知朝向和干扰箱换位条件。若转向实车，需重新标定轮径、轮距和相机。')
end('本次没有真实硬件、未知环境建图或全局避障验证。结论适用于已知布局的差速仿真和受控遮挡。')
for i,(name,index,count,lines) in enumerate(appendix,10):
 page(i,name,f'附录    /    {index} of {count}      左侧为行号，+ 表示同一行在页面上折行。请用复现包中的源码运行。')
 for n,s in lines:
  put(42,y,n,8,teal,'mono')
  put(67,y,s,8.2,muted if s.strip().startswith('#') else ink,'mono')
  y-=11.7
 if name=='study08_run.sh':
  y-=25
  h('最后一次自测：独立复算 7 号场景')
  p('在第 2 页完成复算后，打开下列文件。找出 active7 的早期错误关联，与 robust7 的拒答比较。')
  code('D=runs/study08/data\ncat "$D/active7/result.json"\ncat "$D/robust7/result.json"\ngrep robust7 "$D/online.csv"')
  p('memory 是初始目标的平面坐标。early 是挡板出现后最先返回的匹配结果。direction 为 +1 时','向左，为 -1 时向右，0 表示没有执行侧移。answer 为 null 说明最终没有可接受的匹配。','robust7 的 final.visual 为 null，表示地标估计不可用。结合该行 wheel_error_final_mm，','解释为什么有可见红箱仍然会拒答。')
  h('复现依赖')
  p('完整采集依赖工具包内的 corridor.world 和 record_rgbd.py。世界脚本从原始模型复用相机，','然后新建房间、轮子、地标和目标。系统仍需要安装 ROS 2 Humble 与 Gazebo Classic 及其插件。','仅复算时，评估脚本读取本地 RGB、深度与已保存位姿，无需打开 Gazebo。')
 end('源码阅读顺序：先看 trial 和 select，再读 encoder、move 与 assess。附录保留实际脚本行号。')
c.save()
