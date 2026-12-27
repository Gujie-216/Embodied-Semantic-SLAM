from prior import *
names='fr1 sitting sitting_static walking walking_static walking_halfsphere walking_rpy'.split()
modes='pose naive iso frozen full guarded'.split()

def graph(n):
    d=np.load('public/'+n+'.npz')
    if n.startswith('box'):
        return tuple(d[k] for k in ['p','A','E'])+(9.,d)
    x=d['poses'];p=x[:,1:4];A=R.from_quat(x[:,4:]).as_matrix()
    l=d['loops'];m=np.load('public/'+n+'.npy')
    W,_=weights(l,[verify(m[m[:,0]==k],2500+k) for k in range(len(l))])
    L=np.array([[*u[:8],.025,.018,1] for u in l])
    T=L.copy();T[:,9]=np.inf;L[:,8]=np.inf
    return p,A,np.vstack([backbone(p,A),T,L]),W.T.ravel(),d

def simulate(d,rng,scene):
    x=d['truth'];P=x[:,1:4];G=R.from_quat(x[:,4:]).as_matrix()
    # Virtual targets in the initial camera frame, last pose reserved for evaluation.
    B=P[0]+np.array([[-.5,0,2],[.5,.1,2.3],[0,-.4,1.8]])@G[0].T
    last=B.copy()
    if scene in ('move','mixed'):last[0]+=G[0]@np.array([.6,0,0])
    obs=[]
    for k in range(len(P)-1):
        truth=last if k>=len(P)*.6 else B
        for j in range(3):
            wrong=rng.random()<.15 and scene in ('swap','mixed')
            target=truth[(j+int(wrong))%3]
            v=G[k].T@(target-P[k])+rng.normal(size=3)*[.02,.02,.06]
            obs.append([k,j,*v])
    return np.array(obs),P,mv(np.repeat(G[-1:].transpose(0,2,1),3,0),last-P[-1])

def project(q,H,o):
    i=o[:,0].astype(int)
    return q[i]+mv(H[i],o[:,2:])

def maintain(q,H,o,guard):
    # Look for a sustained displacement in two adjacent four-observation windows.
    y=project(q,H,o);keep=np.ones(len(y),bool);changes=[]
    for j in np.unique(o[:,1]):
        ix=np.where(o[:,1]==j)[0];z=y[ix]
        ref=np.median(z[:8],0)
        for t in range(8,len(z)-7):
            a,b=np.median(z[t:t+8].reshape(2,4,3),axis=1)
            if np.linalg.norm(a-ref)>.32 and np.linalg.norm(a-b)<.14:
                if guard:
                    center=np.median(z[t:t+8],0)
                    if sum(np.linalg.norm(z[t:t+8]-center,axis=1)<.18)<6:continue
                    if sum(np.linalg.norm(z[:8]-ref,axis=1)<.18)<5:continue
                keep[ix[:t]]=False;changes.append((int(j),t));break
    return o[keep],changes

def run(n):
    p,A,E,w,d=graph(n);box=n.startswith('box');rows=[]
    for scene in (['clean','outlier'] if box else ['clean','swap','move','mixed']):
        for trial in range(1 if box and scene=='clean' else 20):
            rng=np.random.default_rng(26000+trial)
            if box:
                O=d['O'];o=np.insert(O,1,0,axis=1);P=d['T'];target=d['B'][None,:]
                if scene=='outlier':o[rng.choice(len(o),10,False),2]+=.6
            else:o,P,target=simulate(d,rng,scene)
            for mode in modes:
                def fit(v):
                    return solve(p,A,E,'joint',v,lam=w,robust=mode!='naive',
                                 directional=mode!='iso' and not box)
                q,H,_,L,it=fit(None if mode=='pose' else o)
                if L is None:
                    y=project(q,H,o)
                    L=np.array([np.median(y[o[:,1]==j],0) for j in range(len(target))])
                changes=[]
                if mode in ('iso','full','guarded'):
                    new,changes=maintain(q,H,o,mode=='guarded')
                    if changes:
                        q,H,_,L,it2=fit(new);it=max(it,it2)
                pred=L[:,:2] if box else (L-q[-1])@H[-1]
                err=np.linalg.norm(pred-target,axis=1)
                path=np.mean(np.sum((q[:,:2]-P)**2,1))**.5 if box else ate(q,P)
                moved=scene in ('move','mixed')
                rows.append(dict(name=n,scene=scene,trial=trial,mode=mode,
                    ate=1000*path,mm=1000*err.mean(),first=1000*err[0],success=np.mean(err<=.15),
                    hit=int(moved and 0 in dict(changes)),false=sum(not moved or j!=0 for j,t in changes),
                    changes=str(changes),iterations=it))
    save(n,rows)
if __name__=='__main__':run(sys.argv[1])
