"""Extract nearby vertical planes above the lidar. Coordinates use the A chart."""
import numpy as np
from belief import rot,wrap

def cloud(depth,p,look):
    # Depth is optical-axis distance in mm, zero = invalid. Sample every fourth pixel.
    v,u=np.mgrid[2:480:4,2:640:4]
    z=depth[v,u]/1000.
    f=320/np.tan(.6)
    height=1.+(239.5-v)*z/f
    pts=np.c_[z.ravel(),((319.5-u)*z/f).ravel()]@rot(p[2]).T+p[:2]
    x,y=pts.T
    ok=(height.ravel()>1.36)&(height.ravel()<2.7)&(abs(y)<.86)
    region=((x>3.15)&(x<6.85)) if look=='front' else ((x>-2.29)&(x<-.90))
    return x[ok&region]

def plane(depth,p,look):
    x=cloud(depth,p,look)
    if len(x)<35:return dict(n=len(x),x=None,ratio=0.)
    med=float(np.median(x))
    keep=abs(x-med)<.065
    return dict(n=len(x),x=med,ratio=float(np.mean(keep)))

def classify(mm,p,look,ref):
    f=plane(mm,p,look);f.update(vote=None,residual=None)
    if f['x'] is None:return f
    d=np.abs(f['x']-np.asarray(ref[look]))
    f['residual']=d.tolist()
    if f['ratio']>=.65 and min(d)<=.11 and max(d)-min(d)>=.20:
        f['vote']=int(np.argmin(d))
    return f

def aim(p,look,ref,mm=None):
    # Re-aim at the expected sector, shifting it to a clear image strip if needed.
    center=np.arctan2(-p[1],np.mean(ref[look])-p[0])
    if mm is None:return float(center)
    tiles=[np.mean(a>0) for a in np.array_split(mm[12:188],5,axis=1)]
    bias=[-.49,-.26,0.,.26,.49]
    winner=max(range(5),key=lambda j:tiles[j]-.15*abs(bias[j])
               -.02*abs(wrap(center+bias[j]-p[2])))
    return float(wrap(center+bias[winner]))

def decide(policy,low,upper):
    if policy=='legacy':return low,'laser_only'
    a=upper.get('front');b=upper.get('rear')
    if a is None:return None,'front_unknown'
    if policy=='front':return a,'single_plane'
    if b is None:return None,'rear_unknown'
    if a!=b:return None,'conflict'
    return a,('confirmed' if low==a else 'corrected')
