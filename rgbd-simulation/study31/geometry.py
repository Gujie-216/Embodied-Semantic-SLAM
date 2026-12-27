import numpy as np
def fit(obs,M):
    keys=[k for k in ('green','blue','short') if k in obs]
    if len(keys)<2:return None
    X=np.array([obs[k] for k in keys]);Y=np.array([M[k] for k in keys])
    u,_,v=np.linalg.svd((X-X.mean(0)).T@(Y-Y.mean(0)))
    R=v.T@np.diag([1,np.linalg.det(v.T@u.T)])@u.T
    t=Y.mean(0)-R@X.mean(0)
    return t,R,np.linalg.norm(X@R.T+t-Y,axis=1).max()
