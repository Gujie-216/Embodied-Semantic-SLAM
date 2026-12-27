from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
root=Path('runs/study13')
def read(name):
    return list(csv.DictReader((root/(name+'.csv')).open()))
def output(fig,name):
    for ext in ['png','pdf']:fig.savefig(root/(name+'.'+ext),dpi=180)
    plt.close(fig)
teal='#007971';red='#b94b21';blue='#315c8b'
fig,ax=plt.subplots(1,2,figsize=(10,3.4),layout='constrained',sharey=True)
for a,mode in zip(ax,['active','fixed']):
    r=[d for d in read('summary') if d['mode']==mode]
    x=np.arange(6)
    for j,(k,color,label) in enumerate([('correct',teal,'Correct ID'),('false_accept',red,'False accept'),('joint',blue,'ID + pose')]):
        bars=a.bar(x+(j-1)*.25,[int(d[k]) for d in r],.24,label=label,color=color)
        a.bar_label(bars,padding=2,fontsize=8)
    a.set_xticks(x,['Rank','Old','F1','A1','F2','A2'])
    a.set_ylim(0,7.7);a.set_yticks(range(7))
    a.set_title(mode.title()+' turns / 6 known + 6 unknown')
    a.legend(ncol=3,fontsize=8,loc='upper center')
    a.spines[['top','right']].set_visible(False)
output(fig,'comparison')
fig,(a,b)=plt.subplots(1,2,figsize=(10,3.4),layout='constrained')
for m,col in [(.12,blue),(.18,teal),(.24,red)]:
    r=[d for d in read('sweep') if d['mode']=='active' and float(d['margin'])==m]
    for k,style in [('correct','-'),('false_accept','--')]:
        a.plot([int(d['base']) for d in r],[int(d[k]) for d in r],ls=style,color=col,label=str(m) if style=='-' else None)
a.set_title('Correct ID (solid) / false accept (dashed)')
a.axvline(155,color='gray',lw=1);a.set_xlabel('Threshold base');a.legend(ncol=3,fontsize=8)
r=[d for d in read('correction') if d['mode']=='active' and int(d['scene'])<3 and d['scene']==d['pred']]
for i,d in enumerate(r):
    b.plot([0,1],[float(d['raw']),float(d['corrected'])],'-o',color=[blue,teal,red][int(d['scene'])],alpha=.8)
b.axhline(150,color='gray',ls='--');b.set_xticks([0,1],['Raw','Local correction'])
b.set_title('Accepted correct IDs / position error (mm)')
for x in [a,b]:x.spines[['top','right']].set_visible(False)
output(fig,'diagnostics')
