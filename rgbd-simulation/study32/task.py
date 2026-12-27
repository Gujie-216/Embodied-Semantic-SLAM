import numpy as np
from belief import rot,wrap,choose

def advance(pred,old,new):
    delta=rot(old[2]).T@(new[:2]-old[:2])
    return np.r_[pred[:2]+rot(pred[2])@delta,wrap(pred[2]+new[2]-old[2])]
def sensor(X,obs,mode,j,yaw):
    # Scoring sees the original camera frame. Navigation sees only 'used'.
    used={k:v for k,v in obs.items() if k!='tall'} if mode in ('normal','bias','late') else {}
    if mode=='late' and j<2:used={}
    if mode=='bias':
        used={k:(v+rot(-yaw)@np.array([.6,.45])).tolist() for k,v in used.items()}
    if mode=='sparse':X=X[::4]
    if mode=='front':X=X[X[:,0]>0]
    return X,used
def select(X,p,q,model,mode,visited,budget,j):
    if mode=='turn':
        return dict(yaw=[.48,-.48,.21,-.21,.72][j],length=0.)
    if mode=="normal" and j==0:return dict(yaw=.20,length=0.)
    return choose(X,p,q,model,mode,visited,budget)
