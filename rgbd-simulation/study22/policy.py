import numpy as np
def evidence(e,o,p,z):
    # Estimate translation uncertainty from motion disagreement and landmark scatter.
    a=np.linalg.norm(e[:,0,:2]-e[:,1,:2],axis=1)
    c,s=np.cos(p[:,2]),np.sin(p[:,2])
    x,y=o.T
    loc=p[:,:2]+np.c_[c*x-s*y,s*x+c*y]
    scatter=np.nanmedian(np.linalg.norm(loc-np.nanmedian(loc,axis=0),axis=1))
    sigma=np.clip(.008+.45*np.median(a)+.25*scatter,.012,.055)
    return z-p[-1],sigma
class Monitor:
    def __init__(self):
        self.hist=[];self.acc=np.zeros(2)
    def step(self,d,sigma):
        u=d[:2]/sigma
        self.hist=(self.hist+[u])[-5:]
        avg=np.linalg.norm(np.sum(self.hist,axis=0))/np.sqrt(len(self.hist))
        v=self.acc+u
        self.acc=v*max(0,1-1.15/max(np.linalg.norm(v),1e-9))
        acc=np.linalg.norm(self.acc)
        instant=np.linalg.norm(u)>3.5 or abs(d[2])>.07
        window=avg>4.4 and len(self.hist)>=3
        cumulative=acc>6.
        if cumulative:self.acc*=0
        switch=1/(1+(np.linalg.norm(u)/2.5)**2)
        return instant,window,cumulative,switch**2,avg,acc
