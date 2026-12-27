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
c=Canvas('Study18.pdf',pagesize=(596,842))
c.setTitle('Study18｜环境变化与语义地图维护')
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
 box(0,834,596,8,teal);put(42,794,'EMBODIED SEMANTIC SLAM     /     STUDY 18',9,teal);put(489,794,'2026-12-25',9,muted)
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
  c.drawImage('raw/m0r0/'+key+'/final.png',42+i*172,y-120,168,126)
 y-=145
def bars(data):
 global y
 for label,v in data:
  put(42,y,label,10);box(170,y-2,300,11,light);box(170,y-2,300*v,11,teal)
  put(483,y,f'{v:.1%}',10);y-=24
 y-=12
pages=[]
for name in ['memory.py','extract.py','collect.py','score.py','audit.py','long.py','live_score.py','run.sh','live.sh','reproduce.sh']:
 lines=[]
 for n,s in enumerate(Path(name).read_text().splitlines(),1):
  for j,part in enumerate(textwrap.wrap(s,96,replace_whitespace=False,drop_whitespace=False) or ['']):
   lines.append(('+' if j else str(n),part))
 count=(len(lines)+49)//50
 step=(len(lines)+count-1)//count
 for j in range(0,len(lines),step):pages.append((name,lines[j:j+step]))
total=9+len(pages)
page(1,'看不见绿柱，应该删掉它吗？','Study18    /    面向环境变化与地图失效的多层可信度评估及自主语义地图维护')
strip(['1_3','2_3','6_3'])
p('左图是挡板遮挡，中图是遮挡解除，右图是黄柱加入后绿柱重新出现。')
h('先做判断，再看实验结果')
para('相机没有检出绿柱，可能是它被挡住了，也可能是机器人朝向不对。只有旧位置在视野内，且深度显示光线穿过了那里，缺失才能支持删除。')
tab(['实验层次|规模|用途','原始采集与回放|3 张地图 × 4 次启动|同一批观测比较 8 种方法','在线维护|3 张地图 × 2 种控制|实测转角与地图写入','压力测试|30 条拼接序列|比较确认速度和错误回滚'],[150,161,190])
para('12 次主采集共 336 帧。完整方法在 84 个阶段结束时全部正确，逐帧正确率为 71.43%。两项结果之间的差距，记录了等待证据的代价。')
end('先读第 2 至 4 页并跟踪一条记录，再用第 9 页的命令复算。第 10 页起是带行号的代码。')
page(2,'把环境变化拆成七个阶段','Gazebo Classic  /  ROS 2 Humble  /  720 束激光与 RGB-D  /  沿用 Study17 历史地图')
strip(['3_3','4_3','5_3'])
p('从左至右依次是绿柱向内移动、移出实验区、黄色新地标进入实验区。')
tab(['阶段|帧号（从零开始）|环境与地图预期','base|0–3|正前方观察，保留旧绿柱','cover|4–7|挡板遮住绿柱，保留','clear|8–11|再次看见原绿柱','move|12–15|绿柱 Y 从 2.45 m 变为 1.96 m','remove|16–19|确认旧位置已空，删除','add|20–23|新增黄柱，Y 为 1.25 m','return|24–27|绿柱回到原位，两柱共存'],[103,145,260])
para('每次启动改变初始位置。通过 Gazebo 服务移动模型，移出实验区用 Y 等于 9 米实现。模型类别由颜色确定，每类只有一个实例。机器人原地转向，未做跨房间导航。')
end('评分要求两柱存在性同时正确，存在时还要与前表面中心相距不超过 12 厘米。')
page(3,'从一个像素得到地图证据','读 extract.py 的 observe，再读 memory.py 的 visible 和 gate。')
h('第一层    /    当前位姿能否用于写地图')
para('用激光点云对齐历史地图，得到位姿和内点比例 q。比例低于 0.42 就冻结。再比较几何位置、轮式推算位置和停靠区参考点，距离容差为 0.12 米。')
tab(['几何与停靠点|轮式关系|决定','相符|与几何相符|接受几何位姿','相符|与几何不符|报告定位异常，沿用几何位姿','不符|与停靠点相符|报告地图异常，暂停写入','不符|与停靠点不符|无法区分来源，冻结'],[126,141,235])
h('第二层    /    投影到旧位置检查可见性')
code('x, y = rot(yaw).T @ (old - position)\nu = round(319.5 - FX*y/x)\nfree = median(depth[u-6:u+7]) > x + 0.18')
para('先把旧点从地图系转回相机平面，再求横向像素 u。旧点在身后或图像边缘时不作删除判断。取中部 20 行的深度中位数，再检查 13 列，避免单个坏点决定结果。')
para('举例来说，预计深度 3 米，实测 2 米说明前面有遮挡；测到 3.5 米才支持旧位置为空。这里的门限是人工指定的，尚未做概率校准。')
end('轮式推算使用给定起点。停靠区提供额外位置约束，机器人离开该区域后不能直接套用。')
page(4,'亲手跟踪一次地图更新','打开 results/frames.csv，筛选 m0r0 与 full。动作栏左边是绿柱，右边是黄柱。')
h('第三层    /    候选位置、连续计数与版本回退')
code('if same(v, self.value): return "keep"\nif missing and not free: return "unknown"\nif matches_previous and n >= 2: rollback()\nif n >= 3: commit()')
p('上面是流程简写。完整判断与计数清零条件见附录 memory.py。')
tab(['帧|绿柱动作|机器人此时记住了什么','4–7|unknown|遮挡期间保留历史 Y 约 2.42 米','12、13|pending|新位置仍在等待确认','14|write|更新为 Y 约 1.93 米','16、17|pending|两次空闲证据，暂时保留','18|delete|旧版本入栈，当前记录置空','22、26|黄柱写入、绿柱写入|最后两柱同时存在'],[76,161,266])
para('注意第 26 帧。栈顶是移走前的绿柱，位置约为 1.93 米。重新出现的绿柱在 2.42 米附近，两者不同，因此走三帧写入流程。真正的两帧回滚见第 6 页。')
para('在线程序从本次观测前缀重算状态，临时文件替换 map.json，并逐帧追加 history.jsonl。历史栈在运行内维护，尚未实现跨重启自动续接。')
end('练习    /    将阈值改为 2，预判第几帧写入，再对照 two 组。答案为第 13 帧。')
page(5,'阶段末全对，为什么逐帧只有七成？','同一批数据回放    /    84 个阶段末与 336 个逐帧时刻分别评分')
s=rows('summary')
labels=['冻结旧地图','缺失即删','去可见性','单帧＋可见性','两帧＋可见性','三帧无回滚','完整 3/2','四帧＋回滚']
tab(['方法|阶段末正确|逐帧正确|误删次数|写入动作']+
 [f"{l}|{a['end']}/84|{a['frames']}/336|{a['false_delete']}|{a['writes']}" for l,a in zip(labels,s)],[140,103,102,83,77])
h('为什么要把遮挡单独拿出来')
para('去掉可见性后，绿柱在初始视野外就已被误删。因此另从同一份正确旧地图开始，分别重放遮挡、清晰和移除片段。遮挡时，无可见性组误删 12/12，完整组为 0/12。真正移除时两组都删除了 12/12。')
h('统计单位是整次运行')
para('完整组比去可见性组的阶段末正确率高 28.57 个百分点。12 次配对均改善，双侧精确符号检验原始 p 为 0.000488。每张图仅四次，且动作顺序固定，探索性比较没有多重校正，不能把 84 个阶段当独立样本。')
end('本组干净数据上，带可见性的单帧更新最快。完整组每次真实变化要等待两帧，共损失 96 帧。')
page(6,'错误持续多久，版本回退才有用？','以下两组均为离线注入。相机原图没有改变，改动的是检测器输出坐标。')
h('实验 A    /    让错误检测连续出现 1 至 5 帧')
para('把清晰片段循环三次，前几帧把绿柱坐标替换为移动位置。第 3 帧足以写错，随后恢复原观测。表中是错误记忆持续的总帧数，包括恢复期间仍答错的帧。')
tab(['连续错误长度|1 帧|2 帧|3 帧|4 帧|5 帧','单帧更新|1|2|3|4|5','三帧无回滚|0|0|3|4|5','三帧写入、两帧回滚|0|0|2|3|4'],[182,64,64,64,64,64])
para('连续错三帧时，无回滚组在恢复后的第 3 个正确观测才改正。完整组在第 2 个就改正。若从首个正确观测按零起算，延迟分别为 2 帧和 1 帧。')
h('实验 B    /    30 个随机种子的长序列逐帧正确率')
a=rows('long')
bars([(l,sum(float(r['rate']) for r in a[j::5])/30) for j,l in enumerate(['单帧','两帧','三帧无回滚','完整 3/2','四帧＋回滚'])])
para('每条序列拼接 10 轮，每阶段 5 至 12 帧，末尾注入 0 至 4 帧假坐标。合计 17,747 帧。完整组平均 78.69%，种子间标准差 2.43 个百分点。')
end('单帧组在这种分布下仍领先。回滚减少部分错误持续时间，无法保证所有场景的平均正确率最高。')
page(7,'地图错了，还是机器人定位错了？','先在估计结果上注入偏移，再实际平移参考点云并重新做激光配准。')
h('第一步    /    让不同信息来源偏移 30 厘米')
tab(['偏移来源|每种 84 次检查的决定|超限放行','仅轮式先验|84 次报告定位异常|0','仅几何结果|84 次报告地图异常|0','先验与几何同时偏移|84 次冻结|0','再加上停靠点一起偏移|84 次接受|84'],[175,221,100])
para('多个来源一起发生相同偏移时，相对距离保持不变。即使三个位置完全一致，也不能推出它们位于正确的世界坐标。')
h('第二步    /    平移历史点云，比较两种停靠点设定')
tab(['偏移量|统一参考拦截|超限放行|逐次标定拦截|超限放行','0 cm|0|0|0|0','10 cm|32|0|0|0','15 cm|42|19|84|0','20、30、45 cm 各|84|0|84|0'],[124,109,86,110,80])
para('超限指几何位置与仿真真值相差超过 15 厘米。每档 84 次。统一参考用 (5.1, 0)，逐次标定用已知生成起点修正轮式先验和停靠点。该追加分析复用相同扫描，标定值理想化，不能视作独立盲测。')
end('这里检测并隔离可疑地图。系统没有自动重建整张几何地图，也不能识别所有来源一起漂移。')
page(8,'主动复核要转多少次？','在线对照    /    每张地图各启动两次，共 6 次，控制器直接读取传感器并写入地图。')
h('两种控制方式')
para('保持朝向组把激光点投到历史坐标，检查地标带中的横向占用格。格宽 24 厘米，变化达到两格时转向约 0.58 弧度。转过去后继续观察。回正组每阶段都转过去，拍完四帧再转回来。')
tab(['方案|地图 0|地图 1|地图 2|平均累计转角|平均时长','保持朝向|7/7|7/7|7/7|0.570 rad|21.30 s','每次回正|5/7|3/7|7/7|7.883 rad|47.96 s'],[96,65,65,65,128,84])
p('表中前三列为阶段末正确数，转角来自轮编码器增量绝对值之和，时长是仿真时间。')
h('如何定位一次失败')
code('grep "hold" reset/m1r1/history.jsonl\ncat stay/m1r1/map.json\ncat results/live.csv')
para('地图 1 的回正组从移动阶段开始持续暂停更新，地图 0 在新增和返回阶段也出现 hold。冻结可以避免可疑写入，但旧记录会过时。日志能定位暂停发生的时刻，无法仅凭这一点断定是哪种传感器故障。')
para('两组最终朝向不同，保持朝向组省去了最后一次回正。这里比较的是整套观察策略。转角不是实测电量，三对运行也不足以证明在其他环境下同样有效。')
end('对照指标    /    保持朝向 21/21，回正 15/21。逐帧分别为 60/84 和 48/84。')
page(9,'复算、改代码，再写进大创报告','复现包根目录打开终端。先复算保存的结果，再在独立目录尝试新采集。')
h('01    复算全部表格')
code('bash reproduce.sh\ncat results/summary.csv\ngrep "m0r0,full" results/frames.csv')
para('系统依赖和重新采集方法见 README.md。extract.py 读取原始深度、图像和扫描，score.py 比较策略，audit.py 重配准，long.py 生成长序列，live_score.py 检查在线历史与最终地图是否一致。')
h('02    自己做一个反例')
para('在副本中打开 memory.py，把 visible 的返回条件暂改为恒真，再单独运行 score.py。检查 isolated.csv 的 cover 行。原本应保留的绿柱会被删除。还原代码后再次复算。')
h('03    可用于阶段报告的实验分析')
para('在三种室内仿真布局的 12 次运行中，加入可见性判断后，三帧确认策略的阶段末地图正确率由 71.43% 提升至 100%。从正确记忆开始的遮挡测试表明，该判断消除了本组 12 次误删，同时保留了全部真实移除操作。')
para('当环境快速变化时，连续确认增加了更新等待时间。对持续三帧的错误检测，版本回退缩短了一帧恢复延迟。未来应在未知停靠误差、自然物体及跨会话移动条件下检验适用性。')
end('附录保留原文件行号。“+”代表排版续行。复算 PDF 的正文记录本次实验，重采成绩请以 CSV 为准。')
for n,(name,lines) in enumerate(pages,10):
 page(n,name,'源码附录    /    Study18 新增代码。继承的仿真与几何配准模块见复现包。')
 for i,s in lines:
  put(42,y,i,8,teal,'mono');put(69,y,s,8.2,ink,'mono');y-=11.5
 end('Study18    /    '+name)
c.save()
