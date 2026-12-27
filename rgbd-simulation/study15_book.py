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
c=Canvas('../output/pdf/Study15-轮滑与复杂运动下的自适应语义定位.pdf',pagesize=(596,842))
c.setTitle('Study15｜轮滑与复杂运动下的自适应语义定位')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 15',9,teal);put(489,794,'2026-12-24',9,muted)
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
R=Path('runs/study15')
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
for name in ['study15_'+f+'.py' for f in ['model','probe','online','score','replay','plot']]+['study15_supplement.sh','study15_run.sh','study15_score.sh','study15_repeat.sh','study10_orb.cc']:
 lines=[]
 for i,s in enumerate(Path(name).read_text().splitlines(),1):
  while len(s)>94:
   lines.append((i,s[:94]));s=s[94:];i=''
  lines.append((i,s))
 step=(len(lines)+1)//2 if 49<len(lines)<70 else 49
 for k in range(0,len(lines),step):pages.append((name,lines[k:k+step]))
total=10+len(pages)
def find(name,**kw):
 return next(d for d in read(name) if all(d[k]==str(v) for k,v in kw.items()))
def num(x):return f'{float(x):.2f}' if x else '—'
def pct(n,d):return f'{100*int(n)/int(d):.1f}%'
page(1,'轮子转了，小车走了多远？','Study15   /   面向轮滑与复杂运动的多源定位可信度评估及自适应语义 SLAM 校正')
strip([R/f'input/m2_f2_s1_r0_{j}/final.png' for j in [0,1,2]])
p('这三张画面来自同一次启动。先拍一张，再依次发出直行和转弯指令，画面却几乎没变。','在第一次直行中，轮式里程计给出约 0.70 米的位移，车体真值只改变约 0.002 米。')
h('本轮实验检验三个问题')
p('一，视觉定位与轮式预测明显分歧时，能否识别大幅运动偏差？','二，减小轮式权重后，小车和目标箱的位置是否都变准？','三，如果出错的是视觉定位，这条规则还能否保护记忆？')
tab(['阅读任务|从哪里开始','理解场景和运动|第 2 页核对控制指令，第 3 页读轨迹','复现算法|第 4 页读坐标系，第 5 页手算融合','检查实验结论|第 6 至 8 页看对照、检测和故障注入','独立复算|第 9 至 10 页读统计和运行步骤'],[175,337])
p('先区分三个量。指令是希望小车怎样运动，编码器记录轮子转了多少，仿真真值记录车体运动。','这里只在停车观察时更新位姿和红箱位置。运动使用固定脚本，校正结果不控制轮速。')
end('研究边界    已知旧图的在线定位和语义投影。本文不评价自主驾驶、实时防滑控制或实车安全。')
page(2,'设计能复核的轮滑实验','每次启动重新生成世界。使用相同的三张旧图，固定使用改动布置及已移动的中间红箱。')
tab(['变量|水平与用途','旧地图|M0 单门、M1 货架、M2 双门','地面摩擦|0.85、0.06、0.012，另加 0.20 补充组','首个转向|左、右镜像，起始横向坐标也随之镜像','重复|每个条件两次独立重启，改变摩擦组执行顺序','观察点|首次初始化，之后四次运动各采一帧'],[127,385])
p('3 张图 × 4 档摩擦 × 2 个方向 × 2 次重启，共 48 条序列、240 次单帧探测。','初始化帧不参与主评分，保留 192 个动作后观察点。新增的 0.20 组用于检查过渡区间。')
h('动作按仿真时间执行')
tab(['阶段|线速度 m/s|角速度 rad/s|持续秒数','1   直行|0.55|0|1.35','2   弧线|0.46|方向 × 0.16|1.35','3   倒车|-0.42|0|1.25','4   反向弧线|0.42|反方向 × 0.16|1.35'],[142,113,147,110])
p('脚本修改地面接触参数 mu 与 mu2，轮胎和车体设置保持一致。运动后发出停车指令，等待','至少 1.25 仿真秒再取新帧。四段命令相同，实际位移、转角和拍摄视角会随摩擦改变。')
end('额外的 0.20 条件在查看首批结果后增加。摩擦系数是模拟器参数，不能直接换算为真实路面。')
page(3,'先核实车体到底有没有转弯','M1 正向首转、首次重启。虚线表示编码器轨迹，实线表示仿真真值。横纵轴比例不同。')
pic(R/'routes.png',506)
h('动作 2 和动作 4 的实际转角')
rows=['地面摩擦|直行净位移|首弧绝对转角|反弧绝对转角']
for m in ['0.85','0.2','0.06','0.012']:
 def avg(j,k):
  z=[abs(float(d[k])) for d in read('motion') if d['mu']==m and d['step']==str(j)]
  return sum(z)/len(z)
 rows.append(f"{m}|{avg(1,'body_m'):.3f} m|{avg(2,'turn_deg'):.2f}°|{avg(4,'turn_deg'):.2f}°")
tab(rows,[112,130,143,127])
p('每个均值来自 12 条序列。位移是起止点间的直线距离。小车沿弧线行驶时，位移小于路径长度。','在低摩擦条件下，编码器可能画出弯道，车体却几乎没有完成转向。','比较不同摩擦条件时，误差也受到实际拍摄位置变化影响。不能把较小的定位误差当成更强的机动性。')
end('复核    打开 motion.csv，先筛选 step=2，再比较 wheel_m、body_m 和 turn_deg。')
page(4,'从直线修正扩展到平面运动','打开 study15_model.py。每个房间用自己的首访记录，估计统一比例和绕原点的旋转。')
h('01    用复数保存平面坐标')
code('v = t[:,2] + 1j*t[:,3]\nw = t[:,6] + 1j*t[:,7]\nk = np.vdot(v,w) / np.vdot(v,v)\nz = complex(*p[:2]) * k')
p('实部存 X，虚部存 Y。v 为首访视觉位置，w 为同步轮式位置。只使用视觉跟踪状态 2 的记录。','vdot 对第一个向量取共轭。系数 k 令全部 |k v - w| 的平方和最小。模长对应尺度，','相角对应旋转。用相角同步调整视觉偏航。这个模型假设共用原点，不拟合平移。')
h('02    从上次位姿推算本次位置')
code('xy = x[:2] + rot(x[2]-a[2]) @ (b[:2]-a[:2])\nyaw = wrap(x[2]+b[2]-a[2])')
p('x 是上一次估计，a 和 b 是两次拍摄对应的轮式位姿。先将轮式增量转到旧图方向再相加。','角度差使用 atan2(sin, cos) 归一化。例如从 179 度转到 -179 度，只相差约 2 度。')
h('03    用更新后的位姿投影目标')
p('检测红色区域，利用深度拟合箱体表面并估计中心。将局部坐标旋转到地图方向，加上小车位置。','只有恰好三个候选时才取横向居中的箱子。这依赖三箱可见且横向顺序稳定。','如果朝向错了 5 度，5 米外的目标仅因旋转就可能偏约 0.44 米。')
end('旧图来源是近直线首访。本轮考察局部弧线和倒车，尚未证明大角度或回环下的适用性。')
page(5,'手算一次自适应融合','visual 是校正后的视觉观测，pred 是轮式预测。两者差异由平移和偏航共同决定。')
code('d = delta(pred, visual)\nr = hypot(norm(d[:2]), .8*d[2])\nqv = clip(inliers/200, .15, 1)\nqw = 1/(1+(r/.06)**2)\ngain = qw/(qw+3*qv)\ncorrected = visual + gain*d')
p('伪代码省略了最后的角度归一化。r 用每弧度 0.8 米给偏航差换算权重。qv 和 qw 是启发式分数，','不是正确概率。gain 是轮式预测的权重，视觉权重为 1 减去 gain。')
h('内点数足够多时，残差越大，越靠近视觉')
tab(['残差 r|视觉分数|轮式分数|轮式权重','0 m|1.00|1.000|25.00%','0.06 m|1.00|0.500|14.29%','0.30 m|1.00|0.038|1.27%','0.60 m|1.00|0.010|0.33%'],[124,126,132,130])
p('例如直行时相差 0.60 米，轮式预测只会把结果从视觉位置拉动约 2 毫米。','视觉完全缺失时没有可以比较的残差。此时从上一估计继续使用轮式增量，可能迅速漂移。')
h('需要特别警惕的假设')
p('大残差只能证明两个来源不一致。算法优先下调轮式分数，因此当视觉给出错误位置时可能失败。','第 8 页专门注入这一故障。0.06 米、0.8 和权重系数 3 均为预设参数。')
end('模型里的 0.06 控制连续权重。第 7 页的 0.15 是用于检测评估的门限，两者用途不同。')
page(6,'五种方法在同一帧上的表现','每个方法使用 192 个动作后观察点。图中纵轴为对数刻度，越低表示平均误差越小。')
pic(R/'errors.png',500)
rows=['方法|位置 mm|偏航 °|箱子 mm|联合通过']
for m,label in [('raw','原始视觉'),('visual','校正视觉'),('wheel','轮式推算'),('fixed','固定各半'),('adaptive','自适应融合')]:
 d=find('summary',group='all',method=m)
 rows.append('|'.join([label,num(d['pos']),num(d['yaw']),num(d['box']),d['joint']+' / 192']))
tab(rows,[132,95,82,96,107])
p('轮式推算使用首帧校正视觉初始化。固定各半与自适应分别维护上一帧状态，以免混用历史。','联合通过要求小车位置误差不超过 150 毫米、绝对偏航误差不超过 5 度、目标误差不超过','100 毫米。均值使用有输出的观察点，缺失输出记为未通过。','请同时比较校正视觉与自适应。只比原始视觉更好，无法区分首访校准的作用和在线融合的作用。')
end('对应文件    summary.csv 中 group=all 是汇总，mu、step、scene、repeat 分别给出分组。')
page(7,'从运动分歧到轮滑告警','评分器使用仿真真值构造大偏差标签。在线算法只看到两种估计，不使用真值。')
pic(R/'motion.png',505)
rows=['地面摩擦|位移差 mm|轮式平均权重|检出 / 正例|误报']
for m in ['0.85','0.2','0.06','0.012']:
 d=find('slip',group='mu',value=m)
 rows.append('|'.join([m,num(1000*float(d['gap'])),f"{100*float(d['gain']):.2f}%",d['tp']+' / '+d['positive'],d['fp']]))
tab(rows,[100,109,126,100,77])
d=find('slip',group='all')
p('先把轮式位移旋转到上一时刻的真实朝向，与真实平面位移做向量差。差值超过 0.15 米记正例。','再用视觉与轮式预测的混合残差是否超过 0.15 做告警。检测阈值只用于事后评价。',f"共 {d['valid']} 个有效动作，正确告警 {d['tp']} 次，正确静默 {d['tn']} 次，误报 {d['fp']} 次，漏报 {d['fn']} 次。",'该标签衡量相邻观察点间的运动不一致。传感器时延、轮径偏差或转向误差也可能导致告警。','它不能测量轮胎接触点的瞬时滑移率。图中未检测到异常也不表示轮胎全程无滑动。')
end('练习    打开 thresholds.csv。真实标签固定，改变告警阈值后，哪些误报和漏报发生了变化？')
page(8,'遮住视觉，或者让视觉报错','故障都在保存的位姿接口上注入。运动与 RGB-D 目标检测保持原样。每个动作有 48 个样本。')
h('第二步注入故障，观察第三和第四步')
rows=['自适应平均位置误差|动作 2|动作 3|动作 4']
for s,name in [('clean','原始记录'),('drop2','只丢第 2 步'),('drop23','丢第 2 和第 3 步'),('shift2','视觉 X 加 0.30 米'),('shift2_low','偏移并把内点改为 40')]:
 rows.append('|'.join([name]+[num(find('ablation',scenario=s,variant='full',step=j)['pos']) for j in [2,3,4]]))
tab(rows,[215,99,99,99])
p('表内单位均为毫米。丢失时继续轮式推算。视觉恢复后重新计算残差，当前观测可以修正累积误差。','偏移时保留错误的视觉位置，算法可能把分歧归咎于轮式预测。这暴露出一致性规则的局限。')
h('分别移除两个分数，检查哪一个起作用')
rows=['无注入回放|位置 mm|目标 mm|联合通过']
for variant,name in [('full','完整规则'),('no_visual','视觉分数固定为 1'),('no_wheel','轮式分数固定为 1'),('constant25','两者固定，轮式占 25%')]:
 d=find('ablation',scenario='clean',variant=variant,step=0)
 rows.append('|'.join([name,num(d['pos']),num(d['box']),d['joint']+' / 192']))
tab(rows,[210,97,96,109])
p('每种变体都从第一帧开始重放。固定某个分数仍保留该传感器的位姿输入。','tight 和 loose 另把残差尺度改为 0.03 与 0.12 米，结果见 ablation.csv。')
end('故障注入是离线压力测试。相机完全失效时，红箱检测也可能丢失，本轮没有模拟这种联合故障。')
page(9,'论文应当报告什么结论？','按同一条路线配对，每条路线先对四次运动后的定位误差取均值，再判断哪种方法更低。')
tab(['参照方法|自适应更低|更高|均值降低量','原始视觉|48|0|133.74 mm','校正视觉|15|33|-0.03 mm','轮式推算|48|0|560.90 mm','固定各半|42|6|145.28 mm'],[150,126,86,150])
p('与校正视觉相比，自适应在 33 条路线上误差略高，双侧符号检验 p 约为 0.0133。','符号检验只看方向。平均差仅约 0.034 毫米，且同图内观测相关、进行了多项比较。','这里保留探索性统计。数据不足以声称自适应定位全面优于校正视觉。')
h('把唯一的目标缺失保留在分母中')
p('打开 m2_f3_s-1_r1_3。倒车后自适应位置误差为 8.56 毫米，检测结果未满足三箱条件。','因此该点位置通过、目标无输出、联合失败。箱子均值分母为 191，联合通过分母为 192。')
h('大创阶段报告可采用的结果段')
p('在三个已建图场景、四档地面摩擦和两种镜像动作下，完成 48 次仿真重访。固定各半融合与','自适应融合的平均平面误差分别为 159.92 和 14.64 毫米。校正视觉为 14.61 毫米，','其目标误差为 16.55 毫米，低于自适应的 18.92 毫米。自适应主要减轻了轮式异常对融合的','影响。视觉位置被人为偏移 0.30 米时，第二步的 48 个联合评价全部失败，仍需独立的视觉核验。')
end('下一步    预先冻结权重和门限，增加独立地图、实车接触测量与强转弯，再评估误差来源。')
page(10,'从一条记录开始复现','在解压根目录中打开终端。先在已有数据上复算，再独立启动仿真。')
h('01    不启动仿真，核对在线算法')
code("bash study15_score.sh\ncd runs/study15\ncat input/m2_f2_s1_r0_1/output.json\ngrep '^m2_f2_s1_r0,' motion.csv\ncd ../..")
p('需要系统 Python 3、NumPy、OpenCV 和 Matplotlib。计分程序用原始观测和 ORB 返回值，','重算位姿及箱子位置，并与在线输出核对。检查第一步的 wheel_m 和 body_m 是否相差明显。','再读 diag 中的 residual、qv、qw 和 gain。按第 5 页公式手算一次，注意弧度与米的单位。')
h('02    重新运行 48 条路线')
code('bash study15_repeat.sh repeat15')
p('需要全新的相对目录，程序会分别复制三张旧图及参考轨迹，编译探测器，再运行主组与补充组。','系统须有 ROS 2 Humble、Gazebo Classic、兼容的 ORB-SLAM3 和图形显示。','六个进程组使用 ROS 域 80 至 85，环境依赖见 Study15.md。仿真时序变化会影响复跑数字。')
h('03    推荐的源码阅读顺序')
p('先看 model 中的 advance、align、update，再看 online 如何发出动作、取帧和对齐编码器。','probe 与末尾 C++ 文件负责加载旧图。score 读取真值，replay 执行消融，plot 生成图。','练习时只改变一个参数。例如把残差尺度从 0.06 改到 0.12，先读 loose 的回放结果，','再解释中等摩擦下轮式权重为何改变。不要修改随包原始输出以迎合新的参数。')
end('第 11 页起为带行号源码。空白行号代表长行续排。运行请使用复现包文件，避免复制时丢失缩进。')
for n,(name,lines) in enumerate(pages,11):
 page(n,name,'源码附录   /   左侧为原文件行号。继承的仿真与视觉模块随复现包提供。')
 for i,s in lines:
  put(42,y,str(i),8,teal,'mono');put(69,y,s,8.35,ink,'mono');y-=11.7
 end('Study15    /    '+name)
c.save()
