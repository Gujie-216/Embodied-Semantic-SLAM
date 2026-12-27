from study16_score import read,R
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
teal,red,blue,gold,gray='#00796c','#bf531f','#315f98','#96761f','#546573'
def save(fig,name):
    for a in fig.axes:
        a.spines[['top','right']].set_visible(False)
        a.grid(axis='y',alpha=.14)
    for ext in ['png','pdf']:fig.savefig(R/(name+'.'+ext),dpi=190)
    plt.close(fig)
fig,(a,b)=plt.subplots(1,2,figsize=(10,3.5),layout='constrained')
r=read('online')
for m,c in zip(['0.85','0.2','0.06'],[teal,blue,red]):
    z=[x for x in r if x['mu']==m and x['mode']=='active']
    a.scatter([float(d['wheel_mm']) for d in z],[float(d['imu_mm']) for d in z],
              label=m,alpha=.72,color=c,s=16)
a.set(xlabel='Wheel displacement error (mm)',ylabel='IMU displacement error (mm)',title='Motion estimates / friction groups')
a.legend(fontsize=8)
for col,l,c in [('wv','Vision',blue),('ww','Wheel',red),('wi','IMU',teal)]:
    vals=[np.mean([float(d[col]) for d in r if d['mode']=='active' and d['step']==str(j)]) for j in range(1,5)]
    b.plot(range(4),vals,'o-',label=l,color=c)
b.set_xticks(range(4),['Forward','Shift','Loss','Retry']);b.set_ylim(-.04,1.04)
b.set_title('Mean weights by stage');b.legend(fontsize=8)
save(fig,'weights')
fig,(a,b)=plt.subplots(1,2,figsize=(10,3.5),layout='constrained')
r=read('ablation')
for name,l,c in [('full','Full',teal),('no_imu','No IMU',red),('equal','Equal',gold),('no_zupt','No ZUPT',blue)]:
    z=[d for d in r if d['scenario']=='online' and d['variant']==name and d['step']!='0']
    a.plot(range(4),[float(d['pos']) for d in z],'o-',label=l,color=c)
a.set_xticks(range(4),['Forward','Shift','Loss','Retry']);a.set_title('Mean position error (mm)')
a.legend(fontsize=8,ncol=2)
for j in [1,2,3]:
    z=[d for d in r if d['scenario']=='loss'+str(j) and d['step']!='0']
    b.plot(range(1,5),[float(d['pos']) for d in z],'o-',label=str(j)+' missing')
b.set_xticks(range(1,5));b.set_title('Outage replay / mean error (mm)')
b.legend(fontsize=8)
save(fig,'ablation')
