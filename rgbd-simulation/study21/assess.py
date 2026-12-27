from graph import *
from scipy.stats import binomtest
def detect(e,o):
    # Test two independent motion estimates against the same box.
    marks=set()
    for j,(wheel,laser) in enumerate(e):
        if not np.isfinite(o[j:j+2]).all():continue
        residual=[np.linalg.norm(x[:2]+rot(x[2])@o[j+1]-o[j])
                  for x in [wheel,laser]]
        if np.linalg.norm(wheel[:2]-laser[:2])>.12:
            if min(residual)<.09 and max(residual)>.15:
                marks.add(('wheel' if residual[0]>residual[1] else 'laser',j))
        elif min(residual)>.15:marks.add(('conflict',j))
    for j in range(1,len(o)-1):
        if all(('conflict',i) in marks for i in (j-1,j)):marks.add(('box',j))
    return sorted(x for x in marks if x[0]!='conflict')
def csvread(name):return list(csv.DictReader(open(D/(name+'.csv'))))
out=[]
for d in sorted(Path('raw').glob('m*r*')):
    edges,obs,l,s=extract(d)
    for kind in ['clean','wheel','laser','box','both']:
        e=edges.copy();o=obs.copy()
        if kind in ('wheel','both'):e[2,0,0]+=.32
        if kind in ('laser','both'):e[2,1,0]+=.32
        if kind=='box':o[2,0]+=.32
        marks=detect(e,o)
        out.append(dict(run=d.name,kind=kind,marks=str(marks),
                        exact=int(marks==([] if kind=='clean' else [(kind,2)]))))
save('anomaly',out)
for k in ['clean','wheel','laser','box','both']:
    print(k,sum(x['exact'] for x in out if x['kind']==k))
scores=csvread('scores')
def values(method,key):return np.array([float(x[key]) for x in scores if x['method']==method])
rng=np.random.default_rng(21)
rows=[]
for key in ['ate','dirty','box','worst']:
    for m in dict.fromkeys(x['method'] for x in scores):
        v=values(m,key);delta=v-values('full',key)
        b=rng.choice(delta,(10000,len(v))).mean(axis=1)
        w=int(sum(delta>0));n=int(sum(delta!=0))
        rows.append(dict(method=m,metric=key,mean=v.mean(),sd=v.std(ddof=1),
             difference=delta.mean(),lo=np.quantile(b,.025),hi=np.quantile(b,.975),
             p=binomtest(w,n).pvalue if n else 1))
save('stats',rows)
for stage in ['6','checked']:
    print(stage,[np.mean([float(x['error']) for x in csvread('trace')
                 if x['stage']==stage and x['node']==j]) for j in '456'])
