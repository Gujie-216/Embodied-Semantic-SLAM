import numpy as np
from scipy.spatial import cKDTree
from study08_vision import rot
from study09_detect import detect
def subsets(ref,i):
    x,y=ref.T
    door=(abs(x-[3.05,3.85,3.35][i])<.12)
    if i==2:door|=abs(x-5.65)<.12
    walls=(abs(y)>3.3)|(x< -2.25)|(x>12.2)
    # Exclude the red storage area, not red detections at test time.
    fixed=~((x>8.5)&(abs(y)<2))&~(door|walls)
    return walls,door,fixed
def align(scan,ref,i,prior,mode='static',search=True):
    wall,door,fixed=subsets(ref,i)
    mask={'wall':wall,'door':door,'fixed':fixed,'static':wall|door|fixed,
          'all':np.ones(len(ref),bool)}[mode]
    pts=ref[mask];tree=cKDTree(pts)
    q=scan@rot(prior[2]).T+prior[:2]
    # Coarse translation search, capped nearest-neighbor cost.
    shift=np.zeros(2)
    if search:
        offsets=np.mgrid[-5:6,-5:6].reshape(2,-1).T*.1
        dist=tree.query(q[::5][None,:,:]+offsets[:,None,:],distance_upper_bound=.18)[0]
        shift=offsets[np.argmin(np.mean(np.minimum(dist,.18)**2,axis=1))]
    pose=np.array(prior,float);pose[:2]+=shift
    for _ in range(26):
        q=scan@rot(pose[2]).T+pose[:2]
        d,ids=tree.query(q)
        ok=d<(.18 if _<5 else .075)
        if sum(ok)<12:break
        p=q[ok];t=pts[ids[ok]]
        a=p-p.mean(0);b=t-t.mean(0)
        da=np.arctan2(np.sum(a[:,0]*b[:,1]-a[:,1]*b[:,0]),np.sum(a*b))
        pose[:2]=rot(da)@(pose[:2]-p.mean(0))+t.mean(0)
        pose[2]+=da
        if np.linalg.norm((t-p).mean(0))<.0001 and abs(da)<.00005:break
    return pose,float(np.mean(d<.075))
def target(p,rgb,z):
    pts=detect(rgb,z)
    if len(pts)!=3:return None
    return sorted([p[:2]+rot(p[2])@a for a in pts],key=lambda x:x[1])[1].tolist()
def alert(p,g,ratio):
    return bool(ratio>=.42 and np.linalg.norm(p[:2]-g[:2])>.15)

def yaw_search(scan,ref,i,prior):
    """Search heading around the wheel prediction before local ICP."""
    tree=cKDTree(ref[np.logical_or.reduce(subsets(ref,i))])
    a=prior[2]+np.arange(-12,13)*.025
    cost=[]
    for h in a:
        q=scan[::2]@rot(h).T+prior[:2]
        cost.append(np.mean(np.minimum(tree.query(q)[0],.10)**2))
    return align(scan,ref,i,[*prior[:2],a[np.argmin(cost)]],search=False)
