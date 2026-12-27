import csv,json,copy
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
def read(p):return json.loads(p.read_text())
def save(n,a):
    with open(n+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=a[0]);w.writeheader();w.writerows(a)
def rmse(x):return np.mean(np.sum(x*x,axis=1))**.5
def evaluate(d):
    m=read(d.parent/'first/memory.json')
    a=read(d/'events.json');events=a['events'];goal=np.array(a['goal'])
    t=np.loadtxt(d/'truth.csv',delimiter=',')
    last=events[-1];end=last['idx']
    path=t[a['start'][1]:end+1,1:3]
    gap=np.linalg.norm(path[-1]-goal)
    first=d.name=='first'
    if not first:assert np.allclose(a['dest'],m[d.name])
    xy=t[[e['idx'] for e in events],1:3]
    od=np.array([e['pose'][:2] for e in events])
    return dict(group=d.parts[0]+'_'+d.name,seed=int(d.parent.name),
        success=int('tall' in last['obs'] and .8<=gap<=1.3),
        visible=int('tall' in last['obs']),gap=gap,stop_error=abs(gap-1.1),
        input_error=np.linalg.norm(goal-a['dest']),
        path=np.linalg.norm(np.diff(path,axis=0),axis=1).sum(),
        seconds=last['time']-a['start'][0],odo=rmse(od-xy),
        corrected=rmse(np.array(m['corrected'])-xy) if first else '',
        views=m['views'],scans=sum(e['label'].startswith('scan') for e in events))
if __name__=='__main__':
    groups={};rows=[]
    for root,phases in [('raw','first single mean joint'),('active','first joint')]:
        for phase in phases.split():
            z=[evaluate(Path(root)/str(i)/phase) for i in range(12)]
            rows+=z;groups[z[0]['group']]=z
    save('trials',rows)
    def vec(g,k):return np.array([r[k] for r in groups[g]])
    save('summary',[dict(group=g,**{k:sum(vec(g,k)) if k in ('success','visible')
        else np.mean(vec(g,k)) for k in z[0] if k not in ('group','seed') and z[0][k]!=''},
        **({'corrected':''} if z[0]['corrected']=='' else {})) for g,z in groups.items()])
    paired=[]
    for g,h in [('raw_joint','raw_first'),('raw_joint','raw_single'),('raw_joint','raw_mean'),
                ('active_joint','raw_joint'),('active_joint','active_first')]:
        for k in ['input_error','path','seconds','stop_error']:
            v=vec(g,k)-vec(h,k)
            lo,hi=np.percentile(np.random.default_rng(28).choice(v,(10000,12)).mean(1),[2.5,97.5])
            paired.append(dict(a=g,b=h,metric=k,delta=v.mean(),lo=lo,hi=hi,
                wins=sum(v<0),p=binomtest(sum(v<0),sum(v!=0)).pvalue if any(v) else 1))
    save('paired',paired)
