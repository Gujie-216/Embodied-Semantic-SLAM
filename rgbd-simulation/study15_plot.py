from study15_score import read,R
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
teal,red,blue,gold,gray='#00786c','#bc501e','#315f98','#98741b','#526372'
def export(fig,name):
    for a in fig.axes:
        a.spines[['top','right']].set_visible(False)
        a.grid(axis='y',alpha=.16)
    for ext in ['pdf','png']:fig.savefig(R/(name+'.'+ext),dpi=190)
    plt.close(fig)
mu=['0.85','0.2','0.06','0.012']
s=read('summary');slip=read('slip')
fig,axes=plt.subplots(1,2,figsize=(10,3.6),layout='constrained')
for a,k,title in zip(axes,['pos','box'],['Robot position','Box center']):
    for m,col in zip(['raw','visual','wheel','fixed','adaptive'],[gray,blue,gold,red,teal]):
        q=[d for d in s if d['group']=='mu' and d['method']==m]
        a.plot(mu,[float(d[k]) for d in q],'o-',label=m,color=col)
    a.set_yscale('log');a.set_title(title+' / mean error (mm, log scale)')
    a.set_xlabel('Floor friction coefficient');a.legend(fontsize=8,ncol=3)
export(fig,'errors')
fig,(a,b)=plt.subplots(1,2,figsize=(10,3.5),layout='constrained')
q=[d for d in slip if d['group']=='mu']
for k,col,name in [('wheel',red,'Wheel odometry'),('body',teal,'Body truth')]:
    a.plot(mu,[float(d[k]) for d in q],'o-',color=col,label=name)
a.set_title('Mean displacement per action (m)');a.legend(fontsize=9)
a.set_xlabel('Floor friction coefficient')
moves=read('motion')
for m,col in zip(mu,[teal,blue,gold,red]):
    q=[d for d in moves if d['mu']==m and d['gain']]
    b.scatter([float(d['mismatch_m']) for d in q],[float(d['gain']) for d in q],
              label=m,alpha=.65,color=col,s=15)
b.set_title('Wheel weight vs. measured discrepancy')
b.axvline(.15,ls='--',lw=1,color=gray);b.legend(fontsize=8,ncol=2)
b.set_xlabel('Endpoint discrepancy (m)')
export(fig,'motion')
fig,axes=plt.subplots(1,2,figsize=(10,3.5),layout='constrained')
for a,m in zip(axes,['0.85','0.06']):
    tag=next(d['tag'] for d in moves if d['mu']==m and d['scene']=='1' and d['side']=='1' and d['repeat']=='0')
    g=np.loadtxt(R/'worlds'/tag/'truth.csv',delimiter=',')
    w=np.loadtxt(R/'worlds'/tag/'encoder.csv',delimiter=',')
    a.plot(w[:,3]+g[0,1],w[:,4]+g[0,2],ls='--',color=red,label='Encoder')
    a.plot(g[:,1],g[:,2],color=teal,label='Gazebo truth')
    for d in moves:
        if d['tag']==tag:
            x,y=float(d['x']),float(d['y'])
            a.scatter(x,y,color=teal,s=22)
            a.annotate(d['step'],(x,y),xytext=(3,5 if int(d['step'])%2 else -12),textcoords='offset points')
    a.set_title('M1 / friction '+m);a.set_xlabel('X (m)');a.set_ylabel('Y (m)')
    a.legend(fontsize=8);a.set_ylim(-.24,.2)
export(fig,'routes')
