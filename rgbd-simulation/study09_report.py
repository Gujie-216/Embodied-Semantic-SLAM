"""Run after study09_eval on both groups. Write plots and audit persisted answers."""
import json,csv,sys,subprocess
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from study09_eval import save
root=Path(sys.argv[1])
def read(path):
    with path.open() as f:return list(csv.DictReader(f))
out=[]
for version in ('data','v2'):
    folder=root/version
    audit=read(folder/'audit.csv')
    assert len(audit)==30 and len(set((a['case'],a['variant']) for a in audit))==30
    for a in audit:
        if a['executed']=='0':continue
        f=folder/a['case']
        db=f/'memory.sqlite' if a['variant']=='learn' else f/a['variant']/'after.sqlite'
        answer=json.loads(subprocess.check_output([sys.executable,'study09_query.py',str(db)]))
        assert answer['state']==a['actual'] or (a['variant']=='learn' and a['correct']=='0' and answer['state']=='unknown')
        out.append(dict(version=version,case=a['case'],variant=a['variant'],state=answer['state'],
                        returned=int(answer['current'] is not None),last=answer.get('last_observed')))
save(root/'readback.csv',out)
base=root/'v2'
s=read(base/'sessions.csv')
fig,ax=plt.subplots(1,2,figsize=(10,3.5))
for v,label,c in [('same','Unchanged','#137870'),('move','Moved','#b85229')]:
    subset=[x for x in s if x['variant']==v]
    ax[0].plot([x['case'] for x in subset],[1000*float(x['error_m']) if x['error_m'] else np.nan for x in subset],marker='o',label=label,color=c)
ax[0].axhline(100,ls='--',color='gray',label='100 mm limit')
ax[0].set(ylabel='Object error (mm)',title='A   Live queries after restart',ylim=(0,130))
ax[0].legend(ncol=3,fontsize=7,frameon=False)
table=read(base/'comparison.csv')
for j,(k,name,col) in enumerate([('state_ok','State','#467ca2'),('strict','State + location','#077a6d')]):
    ax[1].bar(np.arange(len(table))+(j-.5)*.38,[int(r[k]) for r in table],.38,label=name,color=col)
ax[1].set_xticks(np.arange(len(table)),['Old','Near','ORB','Wheel','Mix','Live'])
ax[1].set(ylabel='Correct queries out of 24',title='B   Final-frame replay and live system',ylim=(0,30))
ax[1].legend(frameon=False,ncol=2,fontsize=8)
fig.tight_layout()
for ext in ('pdf','png'):fig.savefig(root/('results.'+ext),dpi=220)
fig,ax=plt.subplots(figsize=(8,2.9))
f=base/'c1'/'same'
t=np.loadtxt(f/'trajectory.csv',delimiter=',')
g=np.loadtxt(f/'truth.csv',delimiter=',')
time=t[:,0]-t[0,0]
x=np.interp(t[:,0],g[:,0],g[:,1])
for p,label,c in [(t[:,2],'ORB','#bd542a'),(t[:,6],'Wheel','#39789c'),(.3*t[:,2]+.7*t[:,6],'Mix','#00796d')]:
    ax.plot(time,1000*(p-x),label=label,color=c)
ax.axhline(0,lw=.6,color='gray')
ax.set(xlabel='Simulation time (s)',ylabel='Forward error (mm)',title='Case 1   /   same object, new process')
ax.legend(ncol=3,frameon=False)
fig.tight_layout()
for ext in ('pdf','png'):fig.savefig(root/('forward.'+ext),dpi=220)
