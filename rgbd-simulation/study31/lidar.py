import numpy as np
from scipy.optimize import least_squares
def rot(a):
    return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
def walls(X):
    # Long smooth segments give a direction modulo 90 degrees.
    d=X[12:]-X[:-12]
    m=np.linalg.norm(X[6:-6]-(X[12:]+X[:-12])/2,axis=1)
    v=d[(m<.055)&(np.linalg.norm(d,axis=1)>.23)]
    if len(v)<30:return None
    a=-np.angle(np.mean(np.exp(4j*np.arctan2(v[:,1],v[:,0]))))/4
    def peak(x):
        h,b=np.histogram(x,bins=180,range=(-4.5,4.5))
        return b[np.argmax(h)]+.025
    candidates=[]
    for k in range(4):
        yaw=a+k*np.pi/2
        x,y=(X@rot(yaw).T).T
        tx=peak(-2.35-x)
        ty=peak(np.r_[3.35-y,-3.35-y])
        err=np.minimum(abs(x+tx+2.35),abs(abs(y+ty)-3.35))
        candidates.append((sum(err<.09),tx,ty,yaw))
    _,tx,ty,yaw=max(candidates)
    def residual(z):
        x,y=(X@rot(z[2]).T+z[:2]).T
        return np.minimum.reduce([abs(x+2.35),abs(x-12.35),abs(abs(y)-3.35)])
    z=least_squares(residual,[tx,ty,yaw],loss='cauchy',f_scale=.035).x
    support=np.mean(residual(z)<.05)
    if support<.42:return None
    return z[:2],rot(z[2]),float(support)
def obstacle(X,t,R):
    x,y=(X@R.T+t).T
    keep=(x>0)&(x<2.75)&(abs(y)<2.65)
    q=X[keep]
    if len(q)<7:return None
    clusters=np.split(q,np.where(np.linalg.norm(np.diff(q,axis=0),axis=1)>.15)[0]+1)
    for z in sorted(clusters,key=len,reverse=True):
        if len(z)<7:continue
        center=z.mean(0);center+=.17*center/np.linalg.norm(center)
        f=lambda c:np.linalg.norm(z-c,axis=1)-.22
        c=least_squares(f,center).x
        if np.mean(abs(f(c)))<.022:return c
    return None
