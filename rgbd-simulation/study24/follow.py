from report import *
# Post-hoc sensitivity test, not a new holdout.
def investigate(name):
    data=np.load('public/'+name+'.npz')
    poses=data['poses'];A=R.from_quat(poses[:,4:]).as_matrix()
    gt=data['truth'][:,1:4];p=poses[:,1:4];rows=[]
    m=np.load('public/'+name+'.npy')
    for trial in range(-1,10):
        loops=data['loops'].copy();bad=np.zeros(len(loops),bool)
        if trial>=0:
            rng=np.random.default_rng(2300+trial)
            ids=rng.choice(len(loops),3,replace=False);bad[ids]=True
            noise=rng.normal(size=(3,3))
            loops[ids,2:5]+=.35*noise/np.linalg.norm(noise,axis=1)[:,None]
        E=np.array(backbone(p,A)+[[*l[:8],.025,.018,1] for l in loops])
        F=support(loops,m,p,A);n,r,frac,h,c,d=F.T
        base=solve(p,A,E,'joint')[2]
        for count in (6,10,12,20):
            eligible=(n>=count)&(r>=.30)&(base<.5)
            # Stress-test constant rescue strength for all supported conflicts.
            lam=np.where(eligible,400.,9.)
            q,_,s,_,it=solve(p,A,E,'joint',lam=lam)
            rows.append(dict(name=name,trial=trial,count=count,ate=ate(q,gt),
                low=sum(s<.5),hit=sum(bad&(s<.5)),iterations=it))
    return rows
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:rows=sum(pool.map(investigate,names),[])
    save('follow',rows)
