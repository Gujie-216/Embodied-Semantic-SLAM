from pathlib import Path
import json,csv,numpy as np
from scipy.stats import binomtest
from lidar import walls
modes='clean visual laser blend frozen fusion halt moved'.split()
def read(p):return json.loads(p.read_text())
def save(n,r):
    with open(n+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=r[0]);w.writeheader();w.writerows(r)
def sample(d):
    a=read(d/'run.json');t=np.loadtxt(d/'truth.csv',delimiter=',')
    end=a['events'][-1];start,time=a['start']
    path=t[start:end['idx']+1,1:3]
    arr=next((e for e in a['events'] if e['label']=='arrival'),None)
    def success(e):
        return int(e is not None and 'tall' in e['obs'] and
                   .8<=np.linalg.norm(t[e['idx'],1:3]-a['goal'])<=1.3)
    err=angle=None
    if 'pos' in a:
        g=t[a['idx']]
        err=np.linalg.norm(a['pos']-g[1:3])
        angle=abs(np.degrees(np.angle(np.exp(1j*(a['yaw']-g[3])))))
    return dict(mode=d.name,seed=int(d.parent.name),
        located=int(err is not None and err<=.15 and angle<=5),
        reject=a.get('reject',0),recovered=a.get('recovered',0),
        via=int('via' in a),replan=a.get('replan',0),changed=int((d/'change.json').exists()),
        blocked=a.get('blocked',0),detour=int('detour' in a),timeout=a.get('timeout',0),
        direct=success(arr),final=success(end) if end['label']=='final' else 0,
        err=err,angle=angle,obs_error=np.linalg.norm(np.subtract(a['center'],a['obstacle'])) if 'center' in a else None,
        path=np.linalg.norm(np.diff(path,axis=0),axis=1).sum(),seconds=end['time']-time)
def main():
    groups={};summary=[];pairs=[];stress=[]
    for m in modes:
        z=[sample(Path('raw')/str(i)/m) for i in range(12)]
        groups[m]=z;r=dict(mode=m)
        for k in list(z[0])[2:]:
            a=[x[k] for x in z if x[k] is not None]
            r[k]=(np.mean(a) if a else '') if k in ['err','angle','obs_error','path','seconds'] else sum(a)
        r['estimates']=sum(x['err'] is not None for x in z)
        summary.append(r)
    for m,n in [('fusion','visual'),('fusion','laser'),('fusion','blend'),('fusion','frozen'),('moved','halt')]:
        for k in ('direct','final'):
            v=np.array([x[k]-y[k] for x,y in zip(groups[m],groups[n])])
            w=int(sum(v>0));l=int(sum(v<0))
            pairs.append(dict(method=m,reference=n,metric=k,wins=w,losses=l,
                p=binomtest(w,w+l).pvalue if w+l else 1))
    for i in range(12):
        d=Path('raw')/str(i)/'laser'
        a=read(d/'run.json');t=np.loadtxt(d/'truth.csv',delimiter=',')[a['idx']]
        X=np.load(d/'start.npy')
        for fov in (360,270,180,120):
            z=walls(X[abs(np.arctan2(X[:,1],X[:,0]))<=np.radians(fov/2)])
            err=angle=None
            if z is not None:
                err=np.linalg.norm(t[1:3]-z[0])
                angle=abs(np.degrees(np.angle(np.exp(1j*(t[3]-np.arctan2(z[1][1,0],z[1][0,0]))))))
            stress.append(dict(seed=i,fov=fov,err=err,angle=angle,accepted=int(z is not None),
                ok=int(err is not None and err<=.15 and angle<=5)))
    save('trials',sum(groups.values(),[]));save('summary',summary)
    save('paired',pairs);save('fov',stress)
if __name__=='__main__':main()
