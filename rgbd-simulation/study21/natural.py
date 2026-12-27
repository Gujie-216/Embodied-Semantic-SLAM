import numpy as np,cv2,json
from scipy.spatial import cKDTree
from study17_geo import align,target,rot
cv2.setNumThreads(1)
def structural(scan):
    # Mask the storage aisle. Keep locally straight surfaces with support.
    x,y=scan.T
    keep=~((x>3.1)&(abs(y)<2.1))
    left=np.roll(scan,4,axis=0)-scan
    right=np.roll(scan,-4,axis=0)-scan
    a=np.linalg.norm(left,axis=1);b=np.linalg.norm(right,axis=1)
    line=(left*right).sum(1)<-.86*a*b
    return scan[keep & line & (a<.54)&(b<.54)]
def world(s,p):return s@rot(p[2]).T+p[:2]
def quality(s,ref,p):
    d=cKDTree(ref).query(world(s,p))[0]
    bins=np.floor((np.arctan2(s[:,1],s[:,0])+np.pi)*6/np.pi).astype(int)%12
    ratios=[float(np.mean(d[bins==j]<.095)) if sum(bins==j)>=8 else 0 for j in range(12)]
    return float(np.mean(d<.095)),ratios
def local(scan,ref,prior):
    return align(scan,ref,0,prior,mode='all',search=False)[0]
def recover(scan,ref,prior,robust=True):
    s=structural(scan) if robust else scan
    tree=cKDTree(ref)
    offsets=np.mgrid[-10:11,-10:11].reshape(2,-1).T*.1
    choices=[]
    for h in prior[2]+np.array([-.10,0,.10]):
        q=world(s[::5],[*prior[:2],h])
        d=tree.query(q[None,:,:]+offsets[:,None,:],distance_upper_bound=.20)[0]
        k=np.argmin(np.mean(np.minimum(d,.20)**2,axis=1))
        p=local(s,ref,[*(prior[:2]+offsets[k]),h])
        score,sectors=quality(s,ref,p)
        choices.append((score,p,sectors))
    score,p,sectors=max(choices,key=lambda x:x[0])
    if robust:
        bins=np.floor((np.arctan2(s[:,1],s[:,0])+np.pi)*6/np.pi).astype(int)%12
        good=np.array(sectors)[bins]>.55
        if sum(good)>60:p=local(s[good],ref,p)
    return p,*quality(s,ref,p)
def trigger(scan,ref,prior):
    s=structural(scan)
    return quality(s,ref,prior)[0]<.60
def fuse(old,new):
    # Overwrite observed 20 cm cells, preserve the rest of the old submap.
    cells=lambda a:np.floor(a/.20).astype(int)
    keys=set(map(tuple,cells(new)))
    keep=np.array([tuple(x) not in keys for x in cells(old)])
    merged=np.vstack([old[keep],new])
    ids=np.unique(np.floor(merged/.035),axis=0,return_index=True)[1]
    return merged[ids]
def observe(d,p):
    return target(p,cv2.imread(str(d/'final.png')),np.load(d/'depth.npy'))
def solve(out,previous,prior,steps,split=False):
    scans=[np.load(out/str(j)/'scan.npy') for j in range(3)]
    if previous:
        with np.load(previous/'map.npz') as f:
            ref=f['cloud'];obj=f['obj']
    else:ref=structural(scans[0]);obj=np.array([np.nan,np.nan])
    poses=[];scores=[];votes=[];objects=[]
    for j,s in enumerate(scans):
        init=np.add(prior,steps[j])
        p,q,v=recover(s,ref,init)
        poses.append(p);scores.append(q);votes.append(sum(x>.55 for x in v))
        if split:
            from depth import separate
            d=out/str(j)
            x=separate(p,cv2.imread(str(d/"final.png")),np.load(d/"depth.npy"))
        else:x=observe(out/str(j),p)
        if x is not None:objects.append(x)
    ok=min(scores)>.58 and min(votes)>=5
    if ok and len(objects)>=2:
        center=np.median(objects,axis=0)
        if sum(np.linalg.norm(objects-center,axis=1)<.12)>=2:obj=center
    cloud=ref
    if ok:
        for s,p in zip(scans,poses):cloud=fuse(cloud,world(structural(s),p))
    result=dict(poses=np.array(poses).tolist(),scores=scores,votes=votes,
                accept=bool(ok),detections=len(objects),obj=obj.tolist())
    return result,cloud,obj
