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
c=Canvas('../output/pdf/Study17-环境几何与语义记忆自主纠错.pdf',pagesize=(596,842))
c.setTitle('Study17｜环境几何与语义记忆自主纠错')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 17',9,teal);put(489,794,'2026-12-25',9,muted)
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
R=Path('runs/study17')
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
for name in ["study17_"+f+".py" for f in ["geo","sim","ref","online","probe","score","stress","followup","verify","plot","rebuild"]]+["study17_"+f+".sh" for f in ["ref","run","yaw","score","repeat"]]+["study16_model.py"]:
 lines=[]
 for i,s in enumerate(Path(name).read_text().splitlines(),1):
  while len(s)>94:
   lines.append((i,s[:94]));s=s[94:];i=''
  lines.append((i,s))
 step=(len(lines)+1)//2 if 49<len(lines)<70 else 49
 for k in range(0,len(lines),step):pages.append((name,lines[k:k+step]))
total=10+len(pages)
page(1,'三个来源都同意，位置仍可能错','Study17   /   基于环境几何约束与语义记忆一致性的多源共同故障检测及机器人自主纠错')
D=R/'trials/m0_c3_s1_r0'
strip([D/k/'final.png' for k in ['query','1','-1','return']])
p('从左到右是查询红箱、寻找绿色地标、改看蓝色地标和回正复查。第一处地标被灰色障碍挡住。','本轮接着 Study16 的失败案例，检验旧环境中的墙面、门框和固定物体能否揭示共同漂移。')
h('先读三个不同的结果')
tab(['主实验，48 条路线|小车平均误差|目标平均误差|联合通过','三源一致性基线|201.17 mm|202.87 mm|24 / 48','直接激光校正回放|7.93 mm|9.03 mm|48 / 48','主动复核在线结果|24.17 mm|26.56 mm|46 / 48'],[168,118,118,108])
p('环境几何抓住了全部 24 次人为共同漂移。主动复核引入转向，两次在转动后没能完成可靠更新。','检查失败原因后增设航向搜索，另跑 12 条困难路线。结果单列，保留第一次实验的两个失败。')
h('学习路线')
p('第 2 至 4 页搭建参考图、注入故障和读配准代码。第 5 页跟随一条路线回滚并更新红箱。','第 6 至 9 页对照消融、失败、统计与论文写法。第 10 页动手复算，随后是带行号的源码。')
end('本轮使用 Gazebo 仿真、指定旧图和局部配准。评价小车平面位姿与红箱中心，未验证实车。')
page(2,'先存一份可供复核的环境记录','每张旧图增加一次独立参考采集。先保存激光轮廓，再分别转向两块固定色板。')
strip([R/'ref/m0'/k/'final.png' for k in ['base','1','-1']])
h('01    为车体安装独立测距传感器')
p('study17_sim.py 把二维 ray 传感器装在车体上，水平扫描一周，720 束、10 Hz，','量程 0.12 至 15 米，设置 5 毫米标准差的高斯测距噪声。激光不参与原三源位姿计算。')
code('a = angle_min + angle_increment * np.arange(len(ranges))\npoints = np.c_[ranges*np.cos(a), ranges*np.sin(a)]\nreference = points + [5.1, 0]')
p('这是极坐标转平面坐标的简写。参考车位预先指定在 (5.1, 0)，朝向为零。将此锚点加到扫描上，','得到旧图坐标。重访时不读取车体真值来配准。首访锚点若有系统偏差，会影响后续所有复核。')
h('02    建立固定物体的历史语义坐标')
p('按颜色提取地标，用深度和相机内参投影，取像素点坐标中位数。轮式转角提供初值，激光配准修正','观察位姿。将绿色和蓝色观测分别存入 memory.json，键为 1 和 -1。','首轮参考采集发现 IMU 到达频率不稳定。最终采用轮式转向反馈和激光修正，重采三张参考图。','因此地标和几何参考共享坐标系。它们能复核原三源，但无法相互排除共同的地图偏差。')
end('复习    如果参考车位的 Y 坐标也错了 0.30 米，历史色板与激光轮廓是否还会相互吻合？')
page(3,'怎样制造三源共同错误','三张地图 × 四种条件 × 两侧起点 × 两轮启动，共 48 条路线。每个条件含 12 条。')
tab(['条件|共同漂移|中箱移位|绿色地标遮挡','C0 正常|无|无|无','C1 仅漂移|有|无|无','C2 环境改变|无|0.38 m|有','C3 两者同时发生|有|0.38 m|有'],[157,110,106,139])
h('让三源一起偏移，同时保持它们的相对距离')
code('shift = np.array([.18*side,.35*side])*fault\nmodel.x[:2] += shift\noff = complex(*shift)/model.base.k\np = [p[0]+off.real,p[1]+off.imag,p[2]]')
p('给轮式、惯性预测共同使用的历史位置加平移。视觉先除以首访平面校准系数 k，再加到原始位置。','经校准后三个候选都平移相同向量。位移长度约 0.394 米，任意两者之间的距离保持不变。','这是对公共坐标的受控注入，没有篡改原始编码器、IMU 或激光，也没有同时破坏三个硬件。')
h('不要把移动的目标当成绝对地标')
p('启动后先记录中箱，再由 Gazebo 状态服务将它横向移动 0.38 米。目标在两帧间换位，','没有模拟连续运动。灰色障碍在改变组中从启动时就存在，遮住第一地标。','两项变化绑定，所以无法仅凭四组结果拆出遮挡和移箱各自的因果效应。两轮起始 X 相差 6 厘米。')
end('三源在 48 条路线中都报告 agree 并写入候选。24 条故障路线上的写入全部超差。')
page(4,'把实时激光轮廓对齐到历史地图','蓝色点是参考轮廓，橙色点是重访扫描。两幅图使用同一帧，只有摆放扫描的位姿不同。')
pic(R/'registration.png',505)
h('先粗搜平移，再迭代最近点配准')
code('offsets = np.mgrid[-5:6,-5:6].reshape(2,-1).T * .1\ndist = tree.query(q[::5][None,:,:]+offsets[:,None,:],\n                  distance_upper_bound=.18)[0]\nshift = offsets[np.argmin(np.mean(np.minimum(dist,.18)**2,axis=1))]')
p('以三源位姿为初值，在 X、Y 各正负 0.5 米内测试 121 个格点。每五束取一束，超过 0.18 米的','最近点距离截断，避免少量新增障碍主导结果。KD 树加速查询。之后最多迭代 26 次，','用对应点的中心和旋转修正整条扫描。前五次使用 0.18 米邻域，之后收紧到 0.075 米。')
h('怎样决定是否告警')
p('至少 42% 的扫描点在 75 毫米内找到参考点，同时激光位置与三源位置相差超过 150 毫米才告警。','参考点按已知门位与墙面范围分组，排除红箱存放区。初始告警只检查平移，没有单测纯偏航漂移。')
end('局部搜索需要较好的初值。扫描覆盖不足时本实现不会告警，不能把这种情况当作安全证明。')
page(5,'亲手追踪一次回滚和重写','打开 m0_c3_s1_r0。中间红箱从 Y = 0.12 米移到 -0.26 米，小车同时受到共同漂移。')
strip([D/k/'final.png' for k in ['start','query','return']])
tab(['版本|与当前目标的误差|该如何处理','三源候选|387.96 mm|暂存，触发环境复核','回滚到旧记录|369.59 mm|保留旧值，等待复查','回正后重新估计|27.57 mm|写入新位置'],[162,156,194])
p('该次几何位置与三源位置相差 387.89 毫米，扫描覆盖率约 87.08%。两个条件都越过门限。','恢复旧记录可以撤销错误写入。目标已经移动，旧记录也过期了，仍需要重新测量。')
code('for sign in [1,-1]:\n    goal = mem[str(sign)] - g[:2]\n    b.spin(np.arctan2(goal[1],goal[0]))')
p('先指向绿色地标。无法完整检测时转向蓝色地标。色板坐标误差需小于 120 毫米且配准覆盖率','超过 42%。回正后再检查覆盖率，重新检测三只红箱，取地图横向居中的那只。','这一条从查询到回正共 14.625 仿真秒。回滚作用于本次任务内的语义记录，旧 atlas 保持不变。')
end('查看 memory_log.csv 的 initial、tentative、rollback 和 final。四个版本均按新目标坐标评价。')
page(6,'只看红箱、只看激光与主动复核','左图为目标平均平面误差。右图为地标检查接受的次数，横轴是离线追加的 Y 方向偏差。')
pic(R/'comparison.png',500)
tab(['48 条路线|小车 mm|红箱 mm|箱子通过|联合通过','三源候选|201.17|202.87|24|24','只回滚|201.17|104.08|36|24','直接激光校正|7.93|9.03|48|48','只找第一地标|104.64|102.84|36|36','双地标主动复核|24.17|26.56|46|46'],[148,92,92,90,90])
p('联合通过要求小车位置误差不超过 150 毫米、偏航不超过 5 度、红箱中心误差不超过 100 毫米。','直接激光方案在查询帧用几何位姿重投影；单地标方案在首个地标失败后保留旧记录。','这两项是对实际记录的反事实回放。主动组使用回转后的新帧，因此也承担了转向造成的误差。','在几何参考可靠的本组数据上，直接激光校正最好，尚无证据说明每次都值得主动转向。')
end('表中小车和红箱取平面欧氏距离。两项都有阈值要求，不能用箱子通过数代替联合通过数。')
page(7,'干扰与消融：哪些信息可以信任？','共 24 条漂移路线和 24 条无漂移路线。门限固定为 150 毫米，保留同一覆盖率要求。')
tab(['复核规则|漂移检出|无漂移误报','仅检查中箱坐标变化|24 / 24|12 / 24','仅墙面|16 / 24|0 / 24','仅门框|0 / 24|0 / 24','仅固定物体子集|0 / 24|0 / 24','全部参考点|24 / 24|0 / 24','去除红箱区的静态参考|24 / 24|0 / 24'],[258,127,127])
p('仅检查中箱会把 C2 的 12 次真实移动都判成小车漂移。几何参考可以避免这类混淆。','只用门框时，平均配准位置误差为 6.74 毫米，但用于计算覆盖率的分母仍是整圈扫描。','狭窄地标不足以达到门限，不能据此说门框没有定位信息。固定物体子集为排除门墙及箱区后的点。')
h('同一套门限也有失效边界')
p('几何告警门限从 50 到 350 毫米时都检出 24 次。提高到 400 毫米只剩 4 次。','本轮注入长度接近 394 毫米，不能用这些结果推断更小漂移时也有相同灵敏度。')
h('如果旧参考也发生偏移')
p('对有告警的 24 条记录，仅将地标检查使用的几何位置沿 Y 偏移 30 厘米，接受数从 23 降到 0。','若历史地标也等量偏移，仍接受 23 次。两项误差相消，语义检查无法发现公共参考系本身的错误。')
end('右图的压力测试只重算地标检查，未重新导航。这里评价的是接受与拒绝，不是最终纠错成功率。')
page(8,'复盘两次失败，再检验修正','两次失败均发生在 C3。先对原始帧重算，再独立重跑 12 条 C3 路线。')
h('失败一    回正时实际朝向与轮式估计分离')
p('m0_c3_s-1_r1 的蓝色地标误差仅 14.77 毫米，但回正时局部配准陷入错误方向。','偏航误差 8.98 度，覆盖率 15.28%，低于 42% 要求。系统保留了已过期的旧记忆。')
h('失败二    蓝色地标核验未通过')
p('m1_c3_s1_r1 的蓝色地标坐标偏差 149.15 毫米，超过 120 毫米门限。','没有放宽门限。追加方案在轮式初值两侧搜索航向，再将匹配代价最低的方向交给原配准算法。')
code('a = prior[2] + np.arange(-12,13)*.025\nfor h in a:\n    q = scan[::2] @ rot(h).T + prior[:2]\n    cost.append(np.mean(np.minimum(tree.query(q)[0],.10)**2))')
p('共 25 个候选方向，范围为正负 0.30 弧度。原帧重算后，第一次回正偏航误差降至 0.15 度，','第二次蓝色地标偏差降至 9.14 毫米。两条都是原图回放，不能当成两次新实验。')
tab(['C3 条件|小车 mm|红箱 mm|联合通过','原始在线组|69.93|74.86|10 / 12','追加航向搜索组|6.56|9.15|12 / 12'],[180,110,110,112])
p('追加组仍使用相同场景和起点，属于看到失败之后的探索性验证。不能把 12/12 替换进主表。')
end('对照 yaw_replay.csv 与 followup.csv。前者固定原始输入，后者重新启动 Gazebo。')
page(9,'如何写进大创报告和论文','统计单位是一条完整路线。同一环境复用参考扫描和旧图，不能把所有观察点当作独立地图。')
h('用配对结果回答三个问题')
tab(['以主动复核为测试组|更好|更差|相同|双侧 p','对比三源基线|22|0|26|< 0.001','对比单地标回放|10|0|38|0.00195','对比直接激光回放|0|2|46|0.500'],[198,65,65,65,119])
p('联合通过记 1，失败记 0。去掉相同对，对两个方向的次数做双侧精确符号检验。','同图内重复有关联，也没有做多重比较调整。表中数值供探索，不能替代独立场景上的验证。','未遮挡的漂移组平均复核用时 10.79 仿真秒，遮挡漂移组为 14.48 秒。移箱与遮挡同时发生，','不能将时间差全部归于单个因素。')
h('结果段示例')
p('在三个已知场景的 48 次重访中，原三源策略接受了全部共同平移故障。使用历史静态轮廓后，','24 次注入均被检出，无漂移条件下未观察到误报。地标主动复核将联合通过数由 24 提高至 46。','在地标遮挡与目标移位同时出现的漂移组中，备用地标使 10 条路线通过。直接激光校正回放','通过全部 48 条路线，提示应进一步评估何时需要额外转向。两次失败后的航向搜索补充实验','在相同困难条件下通过 12 条路线，仍需在未参与调试的环境中独立检验。')
h('投稿前的下一项验证')
p('冻结门限，分离遮挡和目标移动，加入多种平移幅度与纯角度漂移。在独立建图环境中同时记录','检测率、误报、错误提交、复核用时和额外行程。以校准过的独立外部参考检查坐标系共同偏移。')
end('结论限定在已知地图和人工色板环境。没有测试任意自然地标、连续移动物体或开放集选图。')
page(10,'亲手复算与重新采集','解压后在包含 Study17.md 的目录打开终端。先核对一个事件，再重跑整组。')
h('第一遍    无需打开仿真')
code("bash study17_score.sh\ncd runs/study17\ngrep '^m0_c3_s1_r0,' memory_log.csv\nhead -6 summary.csv\ncat paired.csv\ncd ../..")
p('使用系统 Python 3、NumPy、SciPy、OpenCV 与 Matplotlib。先从已存 ORB 输出、轮式数据','和 IMU 再算三源结果，再做激光配准、地标复核和统计。不会重新生成 ORB 结果。','练习：在 events.csv 中检查 alarm 为 1 且 after 大于 100 的记录，找出第 8 页的两次失败。')
h('第二遍    从已有的三张旧图重新开始')
code('bash study17_repeat.sh repeat17')
p('使用尚不存在的目录。脚本建立参考记录、执行主实验和追加实验，再复算。需要兼容的旧图、','ROS 2 Humble、Gazebo Classic、激光插件和 ORB-SLAM3。具体域及路径见 Study17.md。','仿真接触、IMU 数据到达和多线程匹配会波动。请保留失败记录，使用新表报告新结果。')
h('第三遍    对照源码修改一个变量')
p('先读 geo 的 align 和 alert，再看 online 如何切换地标、暂存候选与重新写入。','score 把真值和输出按时刻对齐，stress 重算共同偏差，followup 比较两种航向初始化。','保持注入不变，检查 sweep.csv 中 350 和 400 毫米两档结果。为什么只差 50 毫米，','检出数却会变化 20 次？把阈值与 394 毫米的注入长度放在一起考虑。')
end('附录中的空行号表示接续上一行。请用压缩包里的源码运行，避免复制 PDF 时改变缩进。')
for n,(name,lines) in enumerate(pages,11):
 page(n,name,'源码附录   /   左侧为原文件行号，复现包包含同名源码和继承模块。')
 for i,s in lines:
  put(42,y,str(i),8,teal,'mono');put(69,y,s,8.35,ink,'mono');y-=11.7
 end('Study17    /    '+name)
c.save()
