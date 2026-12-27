"""Plot paired results and test the lateral blind spot with labelled synthetic offsets."""
import csv,sys,json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from study06_associate import boxes,gates,poses,save,np
root=Path(sys.argv[1])
def read(name):
    with (root/name).open() as f:
        return list(csv.DictReader(f))
def export(fig,name):
    fig.tight_layout()
    for ext in ['pdf','png']:
        fig.savefig(root/(name+'.'+ext),dpi=300)
    plt.close(fig)
summary=read('ablation.csv')
ret=[r for r in read('decisions.csv') if r['method']=='adaptive' and r['stage']=='return']
names=[r['run'] for r in ret]
fig,ax=plt.subplots(figsize=(8,3.2))
x=np.arange(len(summary))
for dx,key,label,color in [(-.18,'correct','Recovered','#6598bc'),(.18,'both','Rejected distractor and recovered','#00776e')]:
    ax.bar(x+dx,[int(r[key]) for r in summary],.36,label=label,color=color)
ax.set_xticks(x,['No gate','10','20','50','100','No rot.','No trans.','Adaptive','GT','Static'],fontsize=8)
ax.set_ylabel('Successful sequences')
ax.set_xlabel('Method (fixed gates in mm)')
ax.legend(frameon=False,ncol=2,loc='upper center',fontsize=9)
ax.set_ylim(0,len(ret)+1.7)
export(fig,'ablation')
fig,ax=plt.subplots(figsize=(8,3))
for k,label,c in [('gate_mm','Adaptive gate','#00776e'),('distance_mm','Memory residual','#ba4c21')]:
    ax.scatter(names,[float(r[k]) for r in ret],label=label,color=c,s=42)
ax.axhline(50,color='#607582',ls='--',label='Fixed 50 mm')
ax.set_ylabel('Distance (mm)')
ax.legend(frameon=False,ncol=3,fontsize=9,loc='upper center')
ax.set_ylim(0,120)
export(fig,'residual')
stress=[]
for name in names:
    f=root/name
    info=json.loads((f/'summary.json').read_text())
    stamps=[l.split()[0] for l in (f/'associations.txt').read_text().splitlines()]
    a,b=[round(float(stamps[i]),6) for i in (0,-1)]
    gt=poses(f/'groundtruth.txt')
    orb=poses(f/'orb/CameraTrajectory.txt')
    if a not in orb or b not in orb:
        continue
    start=gt[a]
    T=start@np.linalg.inv(orb[a])@orb[b]
    p=boxes(f,stamps[0],info)[0]
    memory=(start@p)[:3]
    candidates=boxes(f,stamps[-1],info)
    for shift in [-100,-50,-25,0,25,50,100]:
        shifted=T.copy()
        shifted[1,3]+=shift/1000
        rules,_,_=gates(shifted,start,np.linalg.norm(p[:3]))
        pos=np.array([(shifted@q)[:3] for q in candidates])
        d=np.linalg.norm(pos-memory,axis=1)
        j=np.argmin(d)
        valid=np.linalg.norm(pos[j]-[-.35,0,.4])<=.1 and np.linalg.norm((gt[b]@candidates[j])[:3]-[-.35,0,.4])<=.1
        stress.append(dict(run=name,shift_mm=shift,gate_mm=rules['adaptive']*1000,
                           **{k:int(valid and d[j]<=rules[k]) for k in ('fixed50','fixed100','adaptive')}))
save(root/'synthetic.csv',stress)
fig,ax=plt.subplots(figsize=(8,3))
for method,marker,c in [('fixed100','s','#6598bc'),('fixed50','^','#ba4c21'),('adaptive','o','#00776e')]:
    shifts=sorted(set(r['shift_mm'] for r in stress))
    ax.plot(shifts,[sum(r[method] for r in stress if r['shift_mm']==s) for s in shifts],
            marker=marker,label=method,color=c,fillstyle='none')
ax.set_xticks(shifts)
ax.set_xlabel('Synthetic lateral offset (mm)')
ax.set_ylabel('Recovered sequences')
ax.legend(frameon=False,ncol=3,fontsize=9)
ax.set_ylim(-.3,len(ret)+1.6)
export(fig,'lateral')
