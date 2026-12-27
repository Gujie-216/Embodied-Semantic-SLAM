import numpy as np
from lidar import rot
from scipy.optimize import least_squares
keys=['green','blue','short']
def clip(X,fov):
    return X[np.abs(np.arctan2(X[:,1],X[:,0]))<=np.deg2rad(fov/2)]
def candidates(X,obs,M,width):
    # Rectangle axes are only identifiable modulo pi/2.
    v=X[12:]-X[:-12]
    e=np.linalg.norm(X[6:-6]-(X[12:]+X[:-12])/2,axis=1)
    v=v[(e<.055)&(np.linalg.norm(v,axis=1)>.23)]
    if len(v)<15:return []
    axis=-np.angle(np.mean(np.exp(4j*np.arctan2(v[:,1],v[:,0]))))/4
    ids=[k for k in keys if k in obs]
    def residual(z):
        x,y=(X@rot(z[2]).T+z[:2]).T
        return np.minimum.reduce([abs(x+2.35),abs(x-12.35),abs(abs(y)-width)])
    def peak(a,lo,hi):
        hist,b=np.histogram(a,range=(lo,hi),bins=int((hi-lo)/.08))
        return b[np.argmax(hist)]+.04
    poses=[]
    for k in range(4):
        yaw=axis+k*np.pi/2
        x,y=(X@rot(yaw).T).T
        starts=[[peak(np.r_[-2.35-x,12.35-x],-2.35,12.35),
                 peak(np.r_[-width-y,width-y],-width,width)]]
        if ids:starts.append(np.mean([M[j]-rot(yaw)@obs[j] for j in ids],0))
        for t in starts:
            z=least_squares(residual,[*t,yaw],loss='cauchy',f_scale=.035,max_nfev=35).x
            if not (-2.35<z[0]<12.35 and abs(z[1])<width):continue
            for p in [z,np.array([10-z[0],-z[1],z[2]+np.pi])]:
                p[2]=np.angle(np.exp(1j*p[2]))
                wall=float(np.mean(residual(p)<.05))
                errors=[np.linalg.norm(rot(p[2])@obs[j]+p[:2]-M[j]) for j in ids]
                err=max(errors,default=99.)
                score=wall+.65*np.exp(-(err/.16)**2)
                poses.append(dict(p=p.tolist(),wall=wall,err=err,score=score))
    out=[]
    for h in sorted(poses,key=lambda a:-a['score']):
        if not any(np.linalg.norm(np.subtract(h['p'][:2],q['p'][:2]))<.18 and
                   np.cos(h['p'][2]-q['p'][2])>.99 for q in out):out.append(h)
    return out
def decide(C,obs):
    if len(C)<2:return False
    a=C[0]
    return bool(len(set(obs)&set(keys))>=2 and a['wall']>.42 and
                a['err']<.16 and a['score']-C[1]['score']>.18)
def action(C,turned,M):
    # Candidate views favour different predicted landmark visibility patterns.
    def value(a):
        views=[]
        for h in C[:4]:
            x,y,yaw=h['p']
            bearings=[np.arctan2(v[1]-y,v[0]-x)-yaw-a for v in [M[j] for j in keys]]
            views.append(np.cos(bearings)>np.cos(.51))
        diversity=sum(np.count_nonzero(views[0]!=u) for u in views[1:]) if views else 0
        return (2*sum(views[0]) if views else 0)+.35*diversity-.45*abs(a)
    choices=[a for a in [-.85,-.56,-.32,.32,.56,.85] if abs(a+turned)<1.35]
    return max(choices,key=value)
