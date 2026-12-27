"""Planar alignment, wheel propagation and confidence-weighted updates."""
from pathlib import Path
import numpy as np
from study08_vision import rot
from study09_detect import detect
def wrap(a):return np.arctan2(np.sin(a),np.cos(a))
def advance(x,a,b):
    return np.r_[x[:2]+rot(x[2]-a[2])@(b[:2]-a[:2]),wrap(x[2]+b[2]-a[2])]
def delta(a,b):
    d=a-b;d[2]=wrap(d[2]);return d
class Estimator:
    def __init__(self,i,limit=.06,use_visual=True,use_wheel=True):
        self.limit=limit;self.use_visual=use_visual;self.use_wheel=use_wheel
        t=np.loadtxt(Path(f'runs/study11/m{i}/map/trajectory.csv'),delimiter=',')
        t=t[t[:,1]==2]
        v=t[:,2]+1j*t[:,3];w=t[:,6]+1j*t[:,7]
        self.k=np.vdot(v,w)/np.vdot(v,v)
        self.states={};self.last=None
    def align(self,p):
        z=complex(*p[:2])*self.k
        return np.array([z.real,z.imag,wrap(p[2]+np.angle(self.k))])
    def update(self,p,n,w,boxes):
        v=None if p is None else self.align(p)
        result={};diag={}
        if p is not None:result.update(raw=np.array(p),visual=v)
        for mode in ['wheel','fixed','adaptive']:
            if mode not in self.states:
                if v is None:continue
                x=v.copy()
            else:
                x=advance(self.states[mode],self.last,w)
                if v is not None and mode!='wheel':
                    d=delta(x,v)
                    residual=np.hypot(np.linalg.norm(d[:2]),.8*d[2])
                    qv=float(np.clip(n/200,.15,1)) if self.use_visual else 1.
                    qw=1/(1+(residual/self.limit)**2) if self.use_wheel else 1.
                    gain=.5 if mode=='fixed' else qw/(qw+3*qv)
                    if mode=='adaptive':
                        diag=dict(residual=float(residual),qv=qv,qw=float(qw),gain=float(gain))
                    x=v+gain*d;x[2]=wrap(x[2])
            self.states[mode]=x
            result[mode]=x
        self.last=w.copy()
        out={}
        for name,x in result.items():
            point=None
            if len(boxes)==3:
                point=sorted([x[:2]+rot(x[2])@b for b in boxes],key=lambda a:a[1])[1].tolist()
            out[name]=dict(pose=x.tolist(),point=point)
        return out,diag
