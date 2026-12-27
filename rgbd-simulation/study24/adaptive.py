from tum import *
def backbone(p,A):
    rows=[]
    for j in range(1,len(p)):
        i=j-1
        rows.append([i,j,*(A[i].T@(p[j]-p[i])),
             *R.from_matrix(A[i].T@A[j]).as_rotvec(),.008,.006,0])
    return rows
def support(loops,matches,p,A,mask=True):
    # Verify SIFT proposals with separately matched ORB depth points.
    features=[];history=[]
    for k,l in enumerate(loops):
        i,j=l[:2].astype(int)
        f=matches[matches[:,0]==k]
        frac=np.mean(f[:,7]) if len(f) else 0.
        if mask:f=f[f[:,7]==0]
        err=np.linalg.norm(f[:,1:4]@R.from_rotvec(l[5:8]).as_matrix().T+
                           l[2:5]-f[:,4:7],axis=1)
        count=int(sum(err<.065));ratio=count/max(1,len(f))
        # Look for repeated corrections in a common world frame.
        delta=p[i]+A[i]@l[2:5]-p[j]
        consistent=any(np.linalg.norm(delta-v)<.15 for v in history[-4:])
        if count>=10 and ratio>.25:history.append(delta)
        confidence=min(1,count/40)*min(1,ratio/.6)*min(1,l[8]/15)
        features.append([count,ratio,frac,consistent,confidence,np.linalg.norm(delta)])
    return np.array(features)
def priors(F,low,mode):
    n,r,frac,h,c,d=F.T
    reliable=(n>=12)&(r>=.30)
    if mode=='no_history':h=np.zeros_like(h)
    if mode=='no_visual':return np.where(h>.5,200.,9.)
    lam=np.where(reliable,9+40*c,2.)
    reactivate=low & reliable & (c>=.45)
    if mode!='no_reactivation':
        lam[reactivate]+=c[reactivate]*(180+250*h[reactivate])
    if mode=="selective" and np.mean(reactivate)<.25:
        lam=np.where(reliable,9.,2.)
    return lam
def test(name,detail=False):
    data=np.load('public/'+name+'.npz')
    poses=data['poses'];A=R.from_quat(poses[:,4:]).as_matrix()
    gt=data['truth'][:,1:4];orig=poses[:,1:4]
    m=np.load('public/'+name+'.npy')
    rows=[];diag=[]
    for scenario in ['native','drift','false','mixed']:
        for trial in range(1 if scenario=='native' else 10):
            rng=np.random.default_rng(2300+trial)
            p=orig.copy();loops=data['loops'].copy()
            bad=np.zeros(len(loops),bool)
            if scenario in ('false','mixed'):
                ids=rng.choice(len(loops),3,replace=False);bad[ids]=True
                noise=rng.normal(size=(3,3))
                loops[ids,2:5]+=.35*noise/np.linalg.norm(noise,axis=1)[:,None]
            if scenario in ('drift','mixed'):
                v=np.random.default_rng(2400+trial).normal(size=3)
                p+=np.linspace(0,.60,len(p))[:,None]*v/np.linalg.norm(v)
            E=np.array(backbone(p,A)+[[*l[:8],.025,.018,1] for l in loops])
            F=support(loops,m,p,A)
            base=solve(p,A,E,'joint')
            methods=['plain','huber','dcs','joint','adaptive','selective']
            if detail:methods+=['no_mask','no_history','no_reactivation','no_visual']
            for mode in methods:
                lam=np.full(len(loops),9.)
                if mode=='joint':result=base
                elif mode in ['plain','huber','dcs']:result=solve(p,A,E,mode)
                else:
                    feats=support(loops,m,p,A,False) if mode=='no_mask' else F
                    lam=priors(feats,base[2]<.5,mode)
                    result=solve(p,A,E,'joint',lam=lam)
                q,H,w,L,it=result
                rows.append(dict(name=name,scenario=scenario,trial=trial,mode=mode,
                    baseline=ate(p,gt),ate=ate(q,gt),low=int(sum(w<.5)),
                    hit=int(sum(bad&(w<.5))),react=int(sum((base[2]<.5)&(w>=.5))),
                    iterations=it))
                if mode=='adaptive' and scenario=='native':
                    np.savez(D/(name+'.npz'),orig=p,gt=gt,joint=base[0],adaptive=q)
                    for k,f in enumerate(F):
                        diag.append(dict(name=name,k=k,n=f[0],ratio=f[1],human=f[2],
                            history=f[3],confidence=f[4],gap=f[5],before=base[2][k],
                            prior=lam[k],after=w[k]))
    save(name,rows);save(name+'_edges',diag)
if __name__=='__main__':
    import sys
    test(sys.argv[1],True)
