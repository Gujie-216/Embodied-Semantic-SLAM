from evaluate import *
rows=[]
for d in sorted(Path('data').glob('m*r*/1')):
    i=int(d.parent.name[1])
    old=np.load(d.parent/'0/map.npz')['cloud']
    new=np.load(d/'map.npz')['cloud']
    a=load(d,'online')
    gt=load(d,'truth')
    for shift in [0.,.1,.2,.3,.45]:
        for direction in [-1,1]:
            delta=np.array([direction*shift,0])
            for j in [3,4]:
                scan=np.load(d/str(j)/'scan.npy')
                prior=np.array([5.2,0.,0.]);prior[:2]+=delta
                raw,q=align(scan,old+delta,i,prior,mode='all')
                beacon=np.array(a['pose'][j])
                fixed,_=align(scan,new,i,beacon,mode='all')
                truth=np.array(gt['truth'][j][:2])
                def error(p):return np.linalg.norm(p[:2]-truth)
                alarm=np.linalg.norm(raw[:2]-beacon[:2])>.15
                rows.append(dict(run=d.parent.name,shift=shift,sign=direction,j=j,
                    alarm=int(alarm),raw=error(raw),fixed=error(fixed),
                    shared_alarm=int(np.linalg.norm(raw[:2]-beacon[:2]-delta)>.15)))
save('drift',rows)
for s in [0,.1,.2,.3,.45]:
    group=[r for r in rows if r['shift']==s]
    print(s,sum(r['alarm'] for r in group),sum(r['shared_alarm'] for r in group),
          np.mean([r['raw'] for r in group]),np.mean([r['fixed'] for r in group]))
