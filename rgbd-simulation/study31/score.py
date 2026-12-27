from pathlib import Path
from scipy.stats import binomtest
import json,csv,numpy as np
from hypotheses import *
from lidar import walls
modes='clean passive fixed active narrow corridor still screen lost bias mirror'.split()
def read(p):return json.loads(p.read_text())
def save(n,z):
    with open(n+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=z[0]);w.writeheader();w.writerows(z)
def error(p,t):
    e=np.linalg.norm(np.subtract(p[:2],t[1:3]))
    a=abs(np.degrees(np.angle(np.exp(1j*(p[2]-t[3])))))
    return e,a,int(e<=.15 and a<=5)
def archive():
    z=[]
    for i in range(12):
        d=Path('archive')/str(i);a=read(d/'run.json')
        t=np.loadtxt(d/'truth.csv',delimiter=',')[a['idx']]
        obs={k:v for k,v in a['events'][0]['obs'].items() if k in keys}
        M=read(Path(f'maps/{i}.json'))['landmarks']
        for f in [360,270,180,120]:
            X=clip(np.load(d/'start.npy'),f)
            old=walls(X);C=candidates(X,obs,M,3.35)
            for m,p in [('old',None if old is None else [*old[0],np.arctan2(old[1][1,0],old[1][0,0])]),
                        ('top',C[0]['p'] if C else None),('gate',C[0]['p'] if decide(C,obs) else None)]:
                e,b,ok=error(p,t) if p is not None else (None,None,0)
                z.append(dict(seed=i,fov=f,method=m,accepted=int(p is not None),err=e,angle=b,ok=ok,
                    flipped=int(b is not None and b>150)))
    save('archive',z)
def evaluate(i,m):
    d=Path('raw')/str(i)/m;a=read(d/'run.json');t=np.loadtxt(d/'truth.csv',delimiter=',')
    events=a['events'];looks=[x for x in events if 'C' in x]
    first=looks[0];last=looks[-1];end=events[-1]
    assert all(decide(x['C'],x['used'])==(x is last and 'pos' in a) for x in looks)
    e,angle,ok=error([*a['pos'],a['yaw']],t[a['idx']]) if 'pos' in a else (None,None,0)
    start,ts=a['start'];xy=t[start:end['idx']+1,1:3]
    def hit(x):
        return int('tall' in x['obs'] and .8<=np.linalg.norm(t[x['idx'],1:3]-a['goal'])<=1.3)
    C=first['C']
    return dict(mode=m,seed=i,accepted=int('pos' in a),ok=ok,wrong=int(e is not None and not ok),
        reject=a.get('refused',0),direct=sum(hit(x) for x in events if x['label']=='arrival'),
        final=int(end['label']=='final' and hit(end)),missing=a.get('no_obstacle_fit',0),
        timeout=a.get('timeout',0),views=len(looks),time=end['time']-ts,
        loc_time=last['time']-ts,path=np.linalg.norm(np.diff(xy,axis=0),axis=1).sum(),
        err=e,angle=angle,margin=C[0]['score']-C[1]['score'] if len(C)>1 else None,
        first_top=error(C[0]['p'],t[first['idx']])[2] if C else 0)
def main():
    rows=[];summary=[];pairs=[]
    for m in modes:
        z=[evaluate(i,m) for i in range(12)];rows.extend(z);r=dict(mode=m)
        for k in list(z[0])[2:]:
            v=[a[k] for a in z if a[k] is not None]
            r[k]=sum(v) if k in 'accepted ok wrong reject direct final missing timeout first_top'.split() else (np.mean(v) if v else '')
        summary.append(r)
    for u,v in [('active','fixed'),('active','passive'),('screen','still'),('narrow','active')]:
        for k in ['ok','final','views','loc_time']:
            x,y=[np.array([a[k] for a in rows if a['mode']==m]) for m in [u,v]]
            diff=x-y;n=int(sum(diff!=0));w=int(sum(diff>0))
            lo,hi=np.percentile(np.random.default_rng(31).choice(diff,(5000,12)).mean(1),[2.5,97.5])
            pairs.append(dict(a=u,b=v,metric=k,delta=diff.mean(),lo=lo,hi=hi,
                positive=w,negative=n-w,p=binomtest(w,n).pvalue if n else 1))
    save('trials',rows);save('summary',summary);save('paired',pairs)
if __name__=='__main__':archive();main()
