import numpy as np, cv2, json
from scipy.spatial import cKDTree
from study08_vision import FX,rot
cv2.setNumThreads(1)
def project(rgb,z):
    b,g,r=cv2.split(rgb)
    def point(mask):
        v,u=np.where(mask & np.isfinite(z) & (z>1)&(z<4))
        if len(u)<180 or u.min()<2 or u.max()>637:return None
        return np.median(np.c_[z[v,u],z[v,u]*(319.5-u)/FX],axis=0)
    a=point((b>95)&(g>95)&(r<35))
    b2=point((b>95)&(r>95)&(g<35))
    obj=point((r>95)&(g>95)&(b<35))
    if a is None or b2 is None:return None,None
    d=a-b2
    if abs(np.linalg.norm(d)-1.8)>.06:return None,None
    yaw=np.arctan2(d[0],d[1])
    p=np.array([7.475,0])-rot(yaw)@((a+b2)/2)
    return np.r_[p,yaw],None if obj is None else p+rot(yaw)@obj
def change(old,new):
    # Fraction of current returns without a nearby historical point.
    return float(np.mean(cKDTree(old).query(new)[0]>.10))
def select(old,scans):
    proposal=np.vstack(scans[:2])
    test=scans[2]
    before=change(old,test)
    after=change(proposal,test)
    replace=before>.032 and before-after>.022 and after<.04
    return (proposal if replace else old),before,after,replace
def update(old,points):
    pending=[]
    for j,x in enumerate(points):
        if x is None:pending=[];continue
        if np.linalg.norm(x-old)<.12:return old,0
        if pending and np.linalg.norm(x-pending[-1])>.07:pending=[]
        pending.append(x)
        if len(pending)>=2:return np.mean(pending,axis=0),j+1
    return old,0
def process(folder,previous,offset,dest=None):
    scans=[];poses=[];points=[]
    for j in range(5):
        d=folder/str(j)
        p,x=project(cv2.imread(str(d/'final.png')),np.load(d/'depth.npy'))
        if p is None:raise ValueError(f'no independent reference at {d}')
        scans.append(np.load(d/'scan.npy')@rot(p[2]).T+p[:2])
        poses.append(p);points.append(x)
    if previous is None:
        cloud=np.vstack(scans[:2]);obj=np.mean(points[:2],axis=0)
        a=b=0.;swap=False;delay=0;old=cloud;prior=obj
    else:
        with np.load(previous/'map.npz') as data:
            old=data['cloud']+offset;prior=data['obj']+offset
        cloud,a,b,swap=select(old,scans)
        obj,delay=update(prior,points[:3])
    # Held-out fourth and fifth scans are for evaluation only.
    if dest is None:dest=folder
    tmp=dest/'pending.npz'
    np.savez(tmp,cloud=cloud,obj=obj)
    tmp.replace(dest/'map.npz')
    return dict(before=a,proposal=b,replace=swap,frames=delay,
        old_test=np.mean([change(old,x) for x in scans[3:]]),
        test=np.mean([change(cloud,x) for x in scans[3:]]),
        pose=np.array(poses).tolist(),obj=obj.tolist(),prior=prior.tolist())
