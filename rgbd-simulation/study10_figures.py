import sys,json,csv,subprocess
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from study10_eval import save
root=Path(sys.argv[1])
def read(name):
    with (root/name).open() as f:return list(csv.DictReader(f))
def export(fig,name):
    fig.tight_layout()
    for ext in ['pdf','png']:fig.savefig(root/(name+'.'+ext),dpi=240)
    plt.close(fig)
rows=read('sessions.csv')
assert len(rows)==42
checks=[]
for r in rows:
    db=root/('chain'+r['chain'])/'history.sqlite'
    response=json.loads(subprocess.check_output([sys.executable,'study10_query.py',str(db),r['seq']]))
    assert response['state']==r['status'] and (response['current'] is not None)==bool(int(r['current']))
    checks.append(dict(chain=r['chain'],seq=r['seq'],state=response['state'],current=response['current']))
save(root/'readback.csv',checks)
angles=[]
for a in [0,15,45,90,180]:
    d=root/'angles'/str(a)
    data=json.loads((d/'result.json').read_text())
    log=(d/'orb.log').read_text(errors='replace')
    pose,truth=data['pose'],data['gt']
    ok=pose is not None and pose[0]==2 and 'Relocalized!!' in log
    err=1000*np.linalg.norm(np.subtract(pose[1:3],truth[:2])) if ok else None
    angle=np.degrees(np.arccos(np.cos(pose[3]-truth[2]))) if ok else None
    angles.append(dict(yaw=a,success=int(ok and err<=150 and angle<=5),mm=err,deg=angle,
                       exit_code=data['exit_code']))
save(root/'angles.csv',angles)
fig,axes=plt.subplots(1,2,figsize=(10,3.6))
for i in range(6):
    g=[r for r in rows if int(r['chain'])==i]
    axes[0].scatter([float(r['start']) for r in g],[float(r['init_mm'] or 'nan') for r in g],s=20,alpha=.65)
    axes[1].plot(range(1,8),[float(r['saved_y']) for r in g],marker='o',alpha=.65,lw=1.4)
axes[0].set(xlabel='Start X (m)',ylabel='Initial XY error (mm)',title='A   Relocalization in prior map')
axes[1].set(xlabel='Session',ylabel='Last observed Y (m)',title='B   Persistent object memory',xticks=range(1,8))
for j in [2,5,6]:axes[1].axvspan(j-.35,j+.35,color='#adbcc7',alpha=.3)
export(fig,'memory')
fig,ax=plt.subplots(figsize=(8,3.2))
for i,(r,name,col) in enumerate(zip(read('summary.csv'),['Frozen','Reset on loss','Carry','Live'],['#b1512d','#8b688f','#40769c','#08786c'])):
    ax.bar(np.arange(1,8)+(i-1.5)*.19,[int(r['step'+str(k)]) for k in range(1,8)],.18,color=col,label=name)
ax.set_xticks(range(1,8),['Same','Hidden','Move','Hold','Hidden','Clear','Return'])
ax.set(ylim=(0,7.8),ylabel='Correct states / 6')
ax.legend(ncol=4,frameon=False,loc='upper center')
export(fig,'policies')
