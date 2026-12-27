import numpy as np
from scipy.spatial.transform import Rotation as R
from scipy.sparse import coo_matrix,eye
from scipy.sparse.linalg import spsolve
def skew(x):
    a,b,c=x.T;z=a*0
    return np.stack([z,-c,b,c,z,-a,-b,a,z],1).reshape(-1,3,3)
def mv(a,x):return (a@x[:,:,None])[:,:,0]
def tr(a):return a.transpose(0,2,1)
def solve(p,A,edges,mode,obs=None,start=1,lam=9.,limit=300,robust=True,directional=True):
    # Each edge contains i, j, local shift, rotation vector, two scales and loop flag.
    p=p.copy();A=A.copy()
    i,j=edges[:,:2].astype(int).T
    z=edges[:,2:5];B=R.from_rotvec(edges[:,5:8]).as_matrix()
    std=np.repeat(edges[:,8:10],3,axis=1)
    ids=np.where(edges[:,10]>0)[0];m=len(ids)
    switches=mode=='joint'
    s=np.ones(m);n=len(p);base=6*n
    if obs is not None:
        k=obs[:,0].astype(int);v=obs[:,2:5];obj=obs[:,1].astype(int)
        points=p[k]+mv(A[k],v)
        L=np.array([np.median(points[obj==j0],axis=0) for j0 in range(obj.max()+1)])
        sigma=np.array([.02,.02,.06] if directional else [.04]*3)
    else:L=None
    extra=base+(L.size if L is not None else 0)
    dim=extra+(m if switches else 0)
    I=np.eye(3)
    def evaluate(p,A,s,L,jac):
        M=tr(A[i]);u=mv(M,p[j]-p[i])
        h=R.from_matrix(tr(B)@M@A[j]).as_rotvec()
        raw=np.c_[u-z,h]/std
        q=np.sum(raw[ids]**2,axis=1)
        w=np.ones(m);rho=q
        if switches:w=s;rho=s*s*q+lam*(1-s)**2
        if mode=='huber':
            w=np.minimum(1,3/np.sqrt(q+1e-15))**.5
            rho=np.where(q<=9,q,6*np.sqrt(q)-9)
        if mode=='dcs':
            w=np.minimum(1,2*lam/(lam+q))
            rho=np.where(q<=lam,q,3*lam-4*lam**2/(lam+q))
        cost=np.sum(raw[edges[:,10]==0]**2)+rho.sum()
        if L is not None:
            Y=tr(A[k]);pred=mv(Y,L[obj]-p[k])
            f=(pred-v)/sigma
            d=np.sum(f*f,axis=1)
            cost+=np.sum(16*np.log1p(d/16) if robust else d)
            weight=(1+d/16)**(-.5) if robust else np.ones(len(d))
            f*=weight[:,None]
        if not jac:return cost
        H=skew(h);theta=np.linalg.norm(h,axis=1)
        a=np.full(len(h),1/12);ok=theta>1e-4;t=theta[ok]
        a[ok]=(1-.5*t/np.tan(.5*t))/t**2
        Jr=I+.5*H+a[:,None,None]*(H@H)
        U=np.zeros((len(i),6,6));V=np.zeros_like(U)
        U[:,:3,:3]=-M;U[:,:3,3:]=skew(u);U[:,3:,3:]=-tr(Jr)@tr(B)
        V[:,:3,:3]=M;V[:,3:,3:]=Jr
        scale=1/std;scale[ids]*=w[:,None]
        blocks=[]
        def add(row,col,X):
            shape=X.shape
            rr=row[:,None,None]+np.arange(shape[1])[None,:,None]
            cc=col[:,None,None]+np.arange(shape[2])[None,None,:]
            blocks.append((np.broadcast_to(rr,shape).ravel(),np.broadcast_to(cc,shape).ravel(),X.ravel()))
        ix=np.arange(len(i))*6
        add(ix,6*i,U*scale[:,:,None]);add(ix,6*j,V*scale[:,:,None])
        if switches:add(ix[ids],extra+np.arange(m),raw[ids,:,None])
        raw[ids]*=w[:,None];res=raw.ravel()
        if L is not None:
            row=len(res)+np.arange(len(k))*3
            scale3=weight[:,None,None]/sigma[None,:,None]
            add(row,6*k,np.concatenate([-Y,skew(pred)],axis=2)*scale3)
            add(row,base+3*obj,Y*scale3)
            res=np.r_[res,f.ravel()]
        if switches:
            add(len(res)+np.arange(m),extra+np.arange(m),np.broadcast_to(np.sqrt(lam),(m,))[:,None,None])
            res=np.r_[res,np.sqrt(lam)*(s-1)]
        rr,cc,xx=[np.concatenate(x) for x in zip(*blocks)]
        J=coo_matrix((xx,(rr,cc)),shape=(len(res),dim)).tocsr()[:,6*start:]
        J.eliminate_zeros()
        return cost,J,res,w
    for it in range(limit):
        cost,J,res,w=evaluate(p,A,s,L,True)
        step=spsolve(J.T@J+eye(J.shape[1],format='csc')*1e-6,-J.T@res)
        step=np.r_[np.zeros(6*start),step]
        for alpha in (1,.5,.25,.125,.0625,.03125):
            x=step*alpha;d=x[:base].reshape(-1,6)
            pp=p+d[:,:3];AA=A@R.from_rotvec(d[:,3:]).as_matrix()
            ss=np.clip(s+x[extra:],0,1) if switches else s
            LL=L+x[base:extra].reshape(-1,3) if L is not None else None
            value=evaluate(pp,AA,ss,LL,False)
            if value<=cost+1e-10:break
        else:break
        p,A,s,L=pp,AA,ss,LL
        if cost-value<1e-7*(1+cost):break
    return p,A,s if switches else w,L,it+1
