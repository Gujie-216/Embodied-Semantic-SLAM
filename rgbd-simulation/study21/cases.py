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
        if accept and not ok:print(seed,visit,p,t,flush=True)
        if accept and not ok:np.savez(D/f"case{seed}_{visit}.npz",pose=p,truth=t,scan=s,reference=ref)
        if accept:ref=fuse(ref,world(structural(s),p))
        rows.append(dict(seed=seed,visit=visit,missing=width,ok=ok,
            accept=int(accept),bad=int(accept and not ok),confidence=q))
    return rows
rows=one(2)+one(24)
src=[x for x in csv.DictReader(open('source20.csv')) if int(x['seed']) in (2,24)]
assert len(src)==len(rows)==40
for a,b in zip(rows,src):
    assert all(np.isclose(float(b[k]),v) for k,v in a.items())
save('cases',rows)
