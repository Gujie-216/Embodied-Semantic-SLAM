import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
r=Path('runs/study12')
def load(name):
    return list(csv.DictReader((r/(name+'.csv')).open()))
fig,axes=plt.subplots(1,2,figsize=(10,3.6),layout='constrained')
a,b=axes
rows=[d for d in load('summary') if d['split']=='fresh']
x=np.arange(len(rows))
for offset,k,label,color in [(-.19,'correct','Known correct','#00796b'),(.19,'false_accept','Unknown accepted','#bf531f')]:
    bars=a.bar(x+offset,[int(t[k]) for t in rows],.36,label=label,color=color)
    a.bar_label(bars,padding=2)
a.set_xticks(x,['First','Rank','Count','Gap','Both','+Boxes'],fontsize=9)
a.set_ylim(0,23);a.legend(ncol=2,fontsize=8,loc='upper center')
a.set_title('Fresh views / 18 per group')
rows=load('sweep')
for k,label,color in [('correct','Known correct','#00796b'),('false_accept','Unknown accepted','#bf531f')]:
    b.plot([int(d['method']) for d in rows],[int(t[k]) for t in rows],label=label,color=color,lw=2)
b.axvline(188,ls='--',color='#243f55');b.text(192,16,'188')
b.set_xlabel('Minimum inliers');b.set_title('Sensitivity / count only')
for ax in axes:
    ax.spines[['top','right']].set_visible(False)
    ax.set_yticks(range(0,19,3))
for ext in ['png','pdf']:fig.savefig(r/('performance.'+ext),dpi=200)
