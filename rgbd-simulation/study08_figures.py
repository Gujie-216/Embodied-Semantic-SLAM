"""Create paired summary and ground-truth route figures from saved trials."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import csv,json,sys
from study08_eval import save
root=Path(sys.argv[1])
def read(name):
    with (root/name).open() as f:return list(csv.DictReader(f))
online=read('online.csv')
groups=['fixed','active','smooth','robust']
assert len(online)==32 and all({int(x['pair']) for x in online if x['policy']==g}==set(range(1,9)) for g in groups)
colors=['#708595','#cd622d','#367fb0','#087565']
def export(fig,name):
    fig.tight_layout()
    for ext in ['pdf','png']:fig.savefig(root/(name+'.'+ext),dpi=230)
    plt.close(fig)
details=[]
for row in online:
    f=root/row['run']
    data=json.loads((f/'result.json').read_text())
    gt=np.loadtxt(f/'truth.csv',delimiter=',')
    enc=np.loadtxt(f/'encoder.csv',delimiter=',')
    ti=data['initial']['time']
    truth_yaw=np.unwrap(gt[:,3])
    z=gt[gt[:,0]>=data['blocked']['time']]
    details.append(dict(run=f.name,policy=row['policy'],mu=row['mu'],
        initial_truth_x=np.interp(ti,gt[:,0],gt[:,1]),
        initial_encoder_x=data['initial']['wheel'][0],
        peak_turn_deg=np.degrees(np.max(abs(np.unwrap(z[:,3])-z[0,3]))),
        initial_memory_error_mm=1000*np.linalg.norm(np.array(data['memory'])-[10,0]),
        feedback_retry=row['retry'],encoder_samples=len(enc)))
save(root/'motion.csv',details)
fig,ax=plt.subplots(1,2,figsize=(10,3.7))
for j,m in enumerate(['0.85','0.105']):
    ax[0].bar(np.arange(4)+.34*(j-.5),[sum(int(x['success']) for x in online if x['policy']==g and x['mu']==m) for g in groups],.34,color=['#00776b','#cf632c'][j],label=f'mu = {m}')
ax[0].set(ylim=(0,5.1),title='A   Joint successes by surface',ylabel='Successes out of four')
ax[0].set_xticks(range(4),groups);ax[0].legend(ncol=2,frameon=False,fontsize=8)
for i in range(1,9):
    times=[float(next(x['duration_s'] for x in online if x['run']==g+str(i))) for g in groups]
    ax[1].plot(groups,times,color=('#00776b' if (i-1)%4<2 else '#cf632c'),alpha=.55,marker='o',ms=3)
ax[1].set(title='B   Duration by paired scene',ylabel='Simulation time (s)')
export(fig,'outcomes')
fig,ax=plt.subplots(figsize=(10,3.6))
for i,g in enumerate(groups):
    f=root/(g+'3')
    t=np.loadtxt(f/'truth.csv',delimiter=',')
    ax.plot(t[:,1],t[:,2],color=colors[i],label=g,lw=2)
    ax.scatter(*t[-1,1:3],color=colors[i],s=25)
for j in (-1,1):
    ax.add_patch(Rectangle((3.425,j*2.2-1.25),.15,2.5,color='#777'))
gap=json.loads((root/'active3/result.json').read_text())['gap']
for y in [-gap,0,gap]:ax.add_patch(Rectangle((9.7,y-.3),.6,.6,color='#c52c29'))
ax.add_patch(Rectangle((7.52,-.25),.06,.84,color='royalblue'))
ax.set(xlim=(-.5,10.8),ylim=(-1.9,1.9),xlabel='World X (m)',ylabel='World Y (m)',title='Scene 3   /   Low friction, left-side occluder')
ax.set_aspect('equal');ax.legend(ncol=4,fontsize=8,frameon=False,loc='lower left')
export(fig,'routes')
