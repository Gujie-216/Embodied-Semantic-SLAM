from common import *
from depth import separate
from scipy.optimize import least_squares
def rel(a,b):
    delta=b-a
    return np.r_[rot(-a[2])@delta[:2],np.arctan2(np.sin(delta[2]),np.cos(delta[2]))]
def compose(a,d):
    return np.r_[a[:2]+rot(a[2])@d[:2],a[2]+d[2]]
def extract(d):
    od=np.array(json.loads((d/'odo.json').read_text()))
    scans=[];obs=[];edges=[];loops={}
    for j in range(17):
        f=d/str(j)
        s=structural(np.load(f/'scan.npy'));scans.append(s)
        z=separate(np.zeros(3),cv2.imread(str(f/'final.png')),np.load(f/'depth.npy'))
        obs.append([np.nan,np.nan] if z is None else z)
        if j:
            delta=rel(od[j-1],od[j])
            edges.append([delta,local(s,scans[j-1],delta)])
        if j and j%4==0:loops[j]=local(s,scans[j-4],np.zeros(3))
    return np.array(edges),np.array(obs),loops,scans
def fit(edges,obs,loops,mode='full',loss='linear',warm=None,weight=1.):
    n=len(edges)+1
    init=[np.zeros(3)]
    for e in edges:init.append(compose(init[-1],e[0]))
    ids=np.where(np.isfinite(obs[:,0]))[0]
    if mode=='no_sem':ids=ids[:0]
    if warm is not None:
        init=list(warm)
        for e in edges[len(warm)-1:]:init.append(compose(init[-1],e[0]))
    x0=np.array(init[1:]).ravel()
    if len(ids):x0=np.r_[x0,obs[ids[0]]]
    def residual(x):
        p=np.vstack([np.zeros(3),x[:3*(n-1)].reshape(-1,3)])
        c=np.cos(p[:,2]);s=np.sin(p[:,2])
        a,b,h=np.diff(p,axis=0).T
        u=np.c_[a*c[:-1]+b*s[:-1],b*c[:-1]-a*s[:-1],h]
        r=[]
        if mode!='no_odo':r.append(((u-edges[:,0])/[.035,.035,.025]).ravel())
        if mode!='no_laser':r.append(((u-edges[:,1])/[.025,.025,.015]).ravel())
        for j,z in loops.items():r.append(np.sqrt(weight)*(p[j]-z)/[.012,.012,.009])
        if len(ids):
            a,b=obs[ids].T
            loc=p[ids,:2]+np.c_[a*c[ids]-b*s[ids],a*s[ids]+b*c[ids]]
            r.append(((loc-x[-2:])/.045).ravel())
        return np.concatenate(r)
    sol=least_squares(residual,x0,loss=loss,f_scale=2,max_nfev=60)
    assert sol.success,sol.message
    return np.vstack([np.zeros(3),sol.x[:3*(n-1)].reshape(-1,3)])
def check(edges,obs,z):
    # Leave the proposed loop out of the prediction.
    p=fit(edges,obs,{})[-1]
    dx=np.linalg.norm(z[:2]-p[:2])
    angle=abs(z[2]-p[2])
    return bool(dx>.12 or angle>.07),dx,angle
def project_map(p,obs,scans):
    cloud=np.vstack([world(s,a) for a,s in zip(p,scans)])
    boxes=np.array([a[:2]+rot(a[2])@x for a,x in zip(p,obs) if np.isfinite(x[0])])
    return cloud,boxes
def ground(d):
    gt=json.loads((d/'gt.json').read_text())
    origin=np.array(gt['poses'][0])
    return np.array([rel(origin,np.array(p)) for p in gt['poses']]),rot(-origin[2])@(gt['box']-origin[:2])
