"""Fault and noise injection into the localization depth channel, in millimetres."""
import numpy as np
def corrupt(mm,i,n,fault):
    if fault=='outage':return np.zeros_like(mm)
    rng=np.random.default_rng(331000+i*100+n)
    d=mm.astype(float)
    sigma=(8+.005*d) if fault=='noisy' else (2+.001*d)
    d+=rng.normal(size=d.shape)*sigma
    if fault=='skew':d*=1.12
    bad=(mm==0)|(rng.random(d.shape)<(.70 if fault=='noisy' else .025))
    if fault=='occluded':bad[:,108:532]=True
    return np.where(bad,0,np.clip(np.rint(d),0,65535)).astype(np.uint16)
