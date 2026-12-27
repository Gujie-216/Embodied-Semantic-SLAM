from pathlib import Path
import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
root=Path('runs/study14')
def read(name):
    return list(csv.DictReader((root/(name+'.csv')).open()))
def export(fig,name):
    for ext in ['png','pdf']:fig.savefig(root/(name+'.'+ext),dpi=185)
    plt.close(fig)
colors=['#b74425','#96722c','#70549c','#3273ab','#00766b']
methods=['raw','fixed','scale','local','fusion']
r=read('summary')
fig,axes=plt.subplots(1,2,figsize=(10,3.7),layout='constrained')
for a,k,title in zip(axes,['pos','box'],['Robot position','Target center']):
    for m,col in zip(methods,colors):
        data=[float(t[k]) for t in r if t['ctrl']=='fusion' and t['group']=='step' and t['method']==m]
        a.plot(range(4),data,'o-',label=m,color=col)
    a.set_xticks(range(4),['3.2','4.1','5.0','5.9'])
    a.set_xlabel('Nominal X (m)');a.set_ylabel('Mean error (mm)')
    a.set_title(title);a.set_ylim(bottom=0)
    a.legend(ncol=3,fontsize=8,loc='upper left')
    a.spines[['top','right']].set_visible(False)
export(fig,'distance')
fig,(a,b)=plt.subplots(1,2,figsize=(10,3.5),layout='constrained')
for row in read('paired'):
    if all(row[k+'_stop'] for k in ['raw','fusion','scale']):
        a.plot([0,1,2],[float(row['raw_stop']),float(row['fusion_stop']),float(row['scale_stop'])],
               'o-',lw=1,alpha=.75,color=colors[int(row['scene'])+2])
a.set_xticks([0,1,2],['Raw','Fusion','Scale']);a.set_title('Paired longitudinal stop error (mm)')
a.axhline(50,ls='--',color='grey')
for mode,col in zip(['prior','revisit','both'],[colors[2],colors[4],colors[0]]):
    s=[d for d in read('stress') if d['mode']==mode]
    b.plot([int(d['pct']) for d in s],[float(d['mean_mm']) for d in s],'o-',color=col,label=mode)
b.set_title('Wheel scale perturbation / mean error (mm)')
b.set_xlabel('Injected bias (%)');b.legend(fontsize=8)
for ax in [a,b]:ax.spines[['top','right']].set_visible(False)
export(fig,'sensitivity')
