from adaptive import *
import sys

def verify(f,seed):
    # Independent rigid fit from non-human ORB pairs, with deterministic sampling.
    f=f[f[:,7]==0]
    a,b=f[:,1:4],f[:,4:7]
    if len(a)<10:return None
    rng=np.random.default_rng(seed)
    best=np.zeros(len(a),bool)
    for _ in range(128):
        idx=rng.choice(len(a),3,replace=False)
        U,t=transform(a[idx],b[idx])
        ok=np.linalg.norm(a@U.T+t-b,axis=1)<.065
        if ok.sum()>best.sum():best=ok
    if best.sum()<10 or best.mean()<.30:return None
    x=a[best]
    U,t=transform(x,b[best])
    # Rotational information after eliminating translation.
    X=x-x.mean(0)
    C=X.T@X/len(x)
    strength=np.linalg.eigvalsh(np.trace(C)*np.eye(3)-C)
    return U,t,len(x),best.mean(),strength

def weights(loops,checks):
    W=[];diag=[]
    for k,(l,v) in enumerate(zip(loops,checks)):
        if v is None:
            W.append([2.,2.]);diag.append([0,0,0,0,-1,-1]);continue
        U,t,n,r,e=v
        dt=np.linalg.norm(l[2:5]-t)
        dr=np.linalg.norm(R.from_matrix(U.T@R.from_rotvec(l[5:8]).as_matrix()).as_rotvec())
        g=min(1,e[0]/.04)
        W.append([400 if dt<.13 else 2,2+398*g if dr<.07 else 2])
        diag.append([n,r,e[0],e[-1],dt,np.degrees(dr)])
    return np.array(W),diag

def split(p,A,E,W):
    # Duplicate loops and remove the opposite residual in each copy.
    L=E[E[:,10]>0]
    T=L.copy();T[:,9]=np.inf
    B=L.copy();B[:,8]=np.inf
    return solve(p,A,np.vstack([E[E[:,10]==0],T,B]),'joint',lam=W.T.ravel())

def unit(r):
    v=r.normal(size=3)
    return v/np.linalg.norm(v)

def run(name):
    d=np.load('public/'+name+'.npz')
    x=d['poses'];gt=d['truth'];m=np.load('public/'+name+'.npy')
    checks=[verify(m[m[:,0]==k],2500+k) for k in range(len(d['loops']))]
    rows=[];edges=[]
    for scene in ['native','translation','rotation','combined','badT','badR','mixed']:
        for trial in range(1 if scene=='native' else 15):
            rng=np.random.default_rng(25000+trial)
            p=x[:,1:4].copy();A=R.from_quat(x[:,4:]).as_matrix()
            l=d['loops'].copy();ramp=np.linspace(0,1,len(x))[:,None]
            t=.60*unit(rng);rot=np.radians(25)*unit(rng)
            if scene in ('translation','combined','mixed'):p+=ramp*t
            if scene in ('rotation','combined','mixed'):A=A@R.from_rotvec(ramp*rot).as_matrix()
            bad=np.zeros((len(l),2),bool)
            if scene in ('badT','badR','mixed'):
                for h,k in enumerate(rng.choice(len(l),3,replace=False)):
                    b=int(scene=='badR' or (scene=='mixed' and (h+trial)%2))
                    bad[k,b]=True
                    if b:
                        B=R.from_rotvec(l[k,5:8])*R.from_rotvec(np.radians(20)*unit(rng))
                        l[k,5:8]=B.as_rotvec()
                    else:l[k,2:5]+=.35*unit(rng)
            E=np.array(backbone(p,A)+[[*v[:8],.025,.018,1] for v in l])
            W,diag=weights(l,checks)
            flat=np.where(W>2,400.,2.)
            base=solve(p,A,E,'joint')
            old=priors(support(l,m,p,A),base[2]<.5,'selective')
            methods=dict(plain=solve(p,A,E,'plain'),fixed=base,
                study24=solve(p,A,E,'joint',lam=old),
                coupled=solve(p,A,E,'joint',lam=W.min(1)),
                no_geom=split(p,A,E,flat),split9=split(p,A,E,np.full_like(W,9)),
                proposed=split(p,A,E,W))
            for mode,(q,H,w,_,it) in methods.items():
                S=w.reshape(2,-1).T if len(w)==2*len(l) else np.repeat(w[:,None],2,1)
                G=R.from_quat(gt[:,4:]).as_matrix()
                err=R.from_matrix(tr(tr(G[:-1])@G[1:])@tr(H[:-1])@H[1:]).magnitude()
                rows.append(dict(name=name,scene=scene,trial=trial,mode=mode,
                    mm=1000*ate(q,gt[:,1:4]),deg=np.degrees(np.mean(err**2)**.5),
                    rejected=int(((S<.5)&bad).sum()),kept=int(((S>=.5)&bad[:,::-1]).sum()),
                    both=int(((S<.5)&bad&(S[:,::-1]>=.5)).sum()),low=int((S<.5).sum()),it=it))
                if scene=='native' and mode=='proposed':
                    for k,z in enumerate(diag):
                        edges.append(dict(zip('name k n ratio weakest strongest dt dr_deg lambdaT lambdaR fixed old T R'.split(),
                            [name,k,*z,*W[k],base[2][k],methods['study24'][2][k],*S[k]])))
                    np.savez(D/(name+'_path.npz'),gt=gt[:,1:4],**{k:v[0] for k,v in methods.items()})
    save(name,rows);save(name+'_edges',edges)
if __name__=='__main__':run(sys.argv[1])
