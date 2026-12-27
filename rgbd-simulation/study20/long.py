from common import *
from concurrent.futures import ProcessPoolExecutor
def one(seed):
    rng=np.random.default_rng(2000+seed)
    root=Path(f'data/m{seed%3}r{seed%4}')
    ref=np.load(root/'0/map.npz')['cloud']
    rows=[]
    for visit in range(20):
        d=root/str(rng.integers(1,3))
        j=int(rng.integers(3))
        t=truth(d)[0][j]
        s=np.load(d/str(j)/'scan.npy')
        s+=rng.normal(0,.012,s.shape)
        width=int(rng.choice([0,120,240,420]))
        start=int(rng.integers(len(s)))
        s=np.delete(s,(start+np.arange(width))%len(s),axis=0)
        init=t+rng.uniform(-1,1,3)*[1.2,1.2,.20]
        p,q,v=recover(s,ref,init)
        ok=passing(p,t)
        accept=q>.58 and sum(x>.55 for x in v)>=5
        if accept:ref=fuse(ref,world(structural(s),p))
        rows.append(dict(seed=seed,visit=visit,missing=width,ok=ok,
            accept=int(accept),bad=int(accept and not ok),confidence=q))
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        rows=sum(pool.map(one,range(30)),[])
    save('long',rows)
    for w in [0,120,240,420]:
        sub=[r for r in rows if r['missing']==w]
        print(w,len(sub),*[sum(x[k] for x in sub) for k in ['ok','accept','bad']])
