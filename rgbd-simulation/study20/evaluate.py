from common import *
from scipy.stats import binomtest
import tempfile
sessions=[];ablation=[];sectors=[]
for group in ['data','extra']:
    roots=sorted(Path(group).glob('m*r*'));assert len(roots)==12
    for root in roots:
        with tempfile.TemporaryDirectory() as tmp:
            prev=None
            for k in range(3):
                d=root/str(k);inputs=read(d,'inputs')
                init=inputs['prior'];steps=inputs['steps']
                a,cloud,obj=solve(d,prev,init,steps,group=='extra')
                assert a==read(d,'online'),d
                mp=np.load(d/'map.npz')
                assert np.array_equal(mp['cloud'],cloud) and np.array_equal(mp['obj'],obj)
                t,box=truth(d);p=np.array(a['poses'])
                err=np.linalg.norm(p[:,:2]-t[:,:2],axis=1)
                e=np.linalg.norm(obj-box)
                ok=int(a['accept'] and all(map(passing,p,t)))
                sessions.append(dict(group=group,run=root.name,k=k,active=int(inputs['active']),
                    accepted=int(a['accept']),votes=min(a['votes']),pose_ok=ok,
                    pos=err.mean(),obj=e,det=a['detections'],joint=int(ok and e<.12),
                    travel=np.linalg.norm(np.diff(t[:,:2],axis=0),axis=1).sum(),
                    closure=np.linalg.norm(t[-1,:2]-t[0,:2])))
                if k:
                    s=np.load(d/'0/scan.npy')
                    ref=np.load(prev/'map.npz')['cloud']
                    assert inputs['active']==trigger(s,ref,init)
                    fixed=np.load(root/'0/map.npz')['cloud']
                    pre=quality(structural(s),ref,init)[1]
                    post=quality(structural(s),ref,p[0])[1]
                    for j in range(12):
                        sectors.append(dict(group=group,run=root.name,k=k,sector=j,
                            initial=pre[j],final=post[j],selected=int(post[j]>.55)))
                    for mode,x in [('prior',np.array(init)),('local',local(s,ref,init)),
                          ('all',recover(s,ref,init,False)[0]),
                          ('frozen',recover(s,fixed,init)[0]),('full',p[0])]:
                        ablation.append(dict(group=group,run=root.name,k=k,mode=mode,
                            pos=np.linalg.norm(x[:2]-t[0,:2]),ok=passing(x,t[0])))
                    if group=='data':
                        revised=solve(d,prev,init,steps,True)[2]
                        sessions[-1]['split_error']=np.linalg.norm(revised-box)
                sessions[-1].setdefault('split_error','')
                prev=Path(tmp)/str(k);prev.mkdir()
                np.savez(prev/'map.npz',cloud=cloud,obj=obj)
save('sessions',sessions);save('ablation',ablation);save('sectors',sectors)
for g in ['data','extra']:
    a=[x for x in sessions if x['group']==g and x['k']]
    print(g,*[sum(x[k] for x in a) for k in ['active','accepted','pose_ok','joint']],
          np.mean([x['pos'] for x in a]),np.mean([x['obj'] for x in a]))
    for m in ['prior','local','all','frozen','full']:
        v=[x for x in ablation if x['group']==g and x['mode']==m]
        print(m,sum(x['ok'] for x in v),np.mean([x['pos'] for x in v]))
    both=[sum(x['joint'] for x in a if x['run']==r)==2 for r in sorted(set(x['run'] for x in a))]
    if g=='data':base=both
    else:
        w=sum(y and not x for x,y in zip(base,both));l=sum(x and not y for x,y in zip(base,both))
        print('paired chains',w,l,binomtest(w,w+l).pvalue if w+l else 1)
