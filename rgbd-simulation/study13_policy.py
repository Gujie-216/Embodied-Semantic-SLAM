import numpy as np
def feature(scores,adaptive=True):
    k,j=sorted(scores,key=lambda d:(-scores[d],d))[:2]
    a,b=scores[k],scores[j]
    threshold=min(205,155+.55*max(0,b-100)) if adaptive else 188
    return k,a-threshold,(a-b)/max(1,a),threshold

def choose(history,adaptive=True,fuse=True):
    evidence=[feature(s,adaptive) for s in history]
    k,e,g,_=evidence[-1]
    if not fuse:return k if e>=0 and g>=.18 else -1
    support=[(v,m) for d,v,m,_ in evidence[:-1] if d==k and m>0]
    if not support or g<=0:return -1
    v,m=max(support)
    return k if e+v>=0 and g+m>=.36 else -1

def bearing(rgb):
    mask=(rgb[:,:,2]>90)&(rgb[:,:,1]<35)&(rgb[:,:,0]<35)
    u=np.where(mask)[1]
    if len(u)<300:return 0.
    return float(np.arctan((319.5-np.mean(u))*np.tan(.6)/320))

def turn(rgb,history,mode,sign):
    if mode=='fixed':return sign*.23
    a=bearing(rgb)
    if abs(a)<.055:return -.12*sign
    gain=1.45 if feature(history[-1])[1]<0 else 1.
    return float(np.clip(gain*a,-.44,.44))
