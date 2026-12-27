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

