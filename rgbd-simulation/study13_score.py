"""Audit the sensors, replay policies and score against offline truth."""
from study13_policy import *
from pathlib import Path
import json,math,csv,cv2
R=Path('runs/study13')
def save(name,rows):
    with (R/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def load(path):
    return json.loads(path.read_text())
def predict(h):
    k,e,g,_=feature(h[-1],False)
    return {'rank':k if h[-1][k]>0 else -1,
            'old_gate':k if e>=0 and g>=.25 else -1,
            'fixed_one':choose(h,False,False),
            'adaptive_one':choose(h,True,False),
            'fixed_fuse':choose(h,False,True),
            'adaptive_fuse':choose(h)}
def replay():
    result={}
    for r in csv.DictReader(open('runs/study12/probes.csv')):
        f=r['frame']
        if '_g' not in f:continue
        key,j=f.rsplit('_',1)
        h=result.setdefault(key,[{} for _ in range(3)])
        h[int(j)][int(r['destination'])]=int(r['matched'])*int(r['inliers'])
    assert len(result)==12
    for key,h in sorted(result.items()):
        yield 'archive',int(key[1]),int(key[-1]),h,None,None
def online():
    frames=[]
    for mode in ['active','fixed']:
        for i in [0,1,2,6,7,8]:
            for side in [-1,1]:
                tag=f'{mode}_{i}_{side}'
                truth=np.loadtxt(R/'worlds'/tag/'truth.csv',delimiter=',')
                h=[]
                for j in range(3):
                    name=f'{tag}_{j}'
                    f=R/'input'/name
                    a=load(f/'choice.json')
                    rgb=cv2.imread(str(f/'final.png'))
                    if not j:sign=1 if bearing(rgb)>0 else -1
                    logs=[load(R/'log'/name/str(d)/'result.json') for d in range(3)]
                    for d,b in enumerate(logs):
                        assert b['frame']==name and b['destination']==d
                        assert bool(b['matched'])==(b['pose'] is not None)
                    s={d:b['inliers']*b['matched'] for d,b in enumerate(logs)}
                    h.append(s)
                    assert choose(h)==a['pred'] and s=={int(k):v for k,v in a['scores'].items()}
                    cmd=turn(rgb,h,mode,sign) if j<2 else 0
                    assert abs(cmd-a['cmd'])<1e-7
                    t=a['t']
                    gt=truth[np.argmin(abs(truth[:,0]-t))]
                    assert abs(gt[0]-t)<.1
                    k,v,g,T=feature(s)
                    frames.append(dict(tag=tag,step=j,time=t,yaw=np.degrees(gt[3]),
                       cmd=np.degrees(cmd),M0=s[0],M1=s[1],M2=s[2],best=k,
                       threshold=T,surplus=v,gap=g,pred=a['pred']))
                yield mode,i,side,h,logs,gt
    save('frames',frames)
def run():
    rows=[]
    for mode,i,side,h,logs,gt in [*replay(),*online()]:
        y=i if i<3 else -1
        for method,p in predict(h).items():
            ok=int(y>=0 and y==p)
            mm=deg=joint=None
            if logs:
                joint=0
                if ok:
                    x,z,b=logs[p]['pose']
                    mm=1000*math.hypot(x-gt[1],z-gt[2])
                    deg=abs(math.degrees(math.remainder(b-gt[3],2*math.pi)))
                    joint=int(mm<=150 and deg<=5)
            rows.append(dict(mode=mode,scene=i,side=side,method=method,label=y,
                pred=p,correct=ok,wrong=int(y>=0 and p>=0 and p!=y),
                rejected=int(y>=0 and p<0),false_accept=int(y<0 and p>=0),
                mm=mm,deg=deg,joint=joint))
    save('trials',rows)
    summary=[]
    for mode in ['archive','active','fixed']:
        for m in predict([{0:0,1:0,2:0}]):
            r=[a for a in rows if a['mode']==mode and a['method']==m]
            assert len(r)==12 and sum(a['label']>=0 for a in r)==6
            summary.append(dict(mode=mode,method=m,**{k:sum(a[k] for a in r)
                for k in ['correct','wrong','rejected','false_accept']},
                joint=sum(a['joint'] for a in r) if mode!='archive' else None))
    save('summary',summary)
    tests=[]
    for m,n in [('active','fixed'),('adaptive_fuse','fixed_fuse'),
                ('adaptive_fuse','adaptive_one'),('adaptive_fuse','old_gate')]:
        def group(key):
            return {(a['scene'],a['side']):a for a in rows if
                (a['mode'],a['method'])==((key,'adaptive_fuse') if key in ['active','fixed'] else ('active',key))}
        A,B=group(m),group(n)
        for metric in ['correct','joint','false_accept']:
            diff=[A[k][metric]-B[k][metric] for k in A if (k[0]<3)==(metric!='false_accept')]
            w,l=diff.count(1),diff.count(-1)
            p=min(1,2*sum(math.comb(w+l,j) for j in range(min(w,l)+1))/2**(w+l))
            tests.append(dict(A=m,B=n,metric=metric,increase=w,decrease=l,tie=diff.count(0),p=p))
    save('paired',tests)
if __name__=='__main__':run()
