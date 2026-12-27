"""Follow-up: check held-out cylinder geometry without using RGB detections."""
import numpy as np
from belief import rot,opposite

def votes(X,p,M):
    def count(z):
        pts=X@rot(z[2]).T+z[:2]
        return [int(np.sum(abs(np.linalg.norm(pts-M[k],axis=1)-.17)<.055))
                for k in ['green','blue','short']]
    return [count(p),count(opposite(p))]

def consistent(history):
    if len(history)<2:return None
    tails=[]
    for a in history[-2:]:
        n=(np.asarray(a)>=4).sum(axis=1)
        if n[0]>=2 and n[1]==0:tails.append(0)
        if n[1]>=2 and n[0]==0:tails.append(1)
    if len(tails)==2 and tails[0]==tails[1]:return tails[0]
    return None
