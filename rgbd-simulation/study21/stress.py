from graph import *
from concurrent.futures import ProcessPoolExecutor
def series(seed):
    rng=np.random.default_rng(2100+seed)
    d=Path(f'raw/m{seed%3}r{seed%4}')
    edges,obs,loops,_=extract(d);t,_=ground(d)
    path={m:np.zeros(3) for m in ['plain','checked']}
    gt=np.zeros(3);rows=[]
    for j in range(20):
        e=edges[:4]+rng.normal(size=(4,2,3))*[.008,.008,.005]
        o=obs[:5]+rng.normal(0,.015,(5,2))
        size=float(rng.choice([0.,.08,.16,.35],p=[.5,.15,.2,.15]))
        theta=rng.uniform(-np.pi,np.pi)
        z=loops[4]+size*np.array([np.cos(theta),np.sin(theta),0])
        alarm,dist,_=check(e,o,z)
        gt=compose(gt,t[4])
        row=dict(seed=seed,visit=j,size=size,alarm=int(alarm),dist=dist)
        for m in path:
            p=fit(e,o,{} if alarm and m=='checked' else {4:z})
            path[m]=compose(path[m],p[-1])
            row[m]=np.linalg.norm(path[m][:2]-gt[:2])
        rows.append(row)
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:rows=sum(pool.map(series,range(30)),[])
    save('long',rows)
    for s in [0,.08,.16,.35]:
        a=[x for x in rows if x['size']==s]
        print(s,len(a),sum(x['alarm'] for x in a))
    for m in ['plain','checked']:
        a=[x[m] for x in rows if x['visit']==19]
        print(m,np.mean(a),np.std(a,ddof=1),np.median(a))
