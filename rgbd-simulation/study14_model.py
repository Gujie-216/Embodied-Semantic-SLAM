import numpy as np
from pathlib import Path
from study08_vision import rot
from study09_detect import detect

class Model:
    def __init__(self,i):
        a=np.loadtxt(Path(f'runs/study11/m{i}/map/trajectory.csv'),delimiter=',')
        a=a[a[:,1]==2]
        self.v=a[:,2]
        self.w=a[:,6]
        self.fixed=np.median((self.v-self.w)[self.w>6])
        self.scale=(self.v@self.w)/(self.v@self.v)
        self.last=None

    def local(self,x):
        idx=np.argsort(abs(self.v-x))[:7]
        return x-np.median((self.v-self.w)[idx])

    def update(self,pose,wheel,rgb,z):
        if pose is None:return {}
        x,y,b=pose
        u=self.local(x)
        fused=u
        if self.last is not None:
            prev,w0,b0=self.last
            pred=prev+(rot(b0-w0[2])@(wheel[:2]-w0[:2]))[0]
            gain=min(.65,.04/max(abs(pred-u),1e-6))
            fused=u+gain*(pred-u)
        self.last=(fused,wheel.copy(),b)
        boxes=detect(rgb,z)
        delta=None
        if len(boxes)==3:
            delta=sorted([rot(b)@p for p in boxes],key=lambda p:p[1])[1]
        result={}
        for name,value in [('raw',x),('fixed',x-self.fixed),('scale',x*self.scale),
                           ('local',u),('fusion',fused)]:
            point=None if delta is None else (delta+[value,y]).tolist()
            result[name]=dict(pose=[float(value),y,b],point=point)
        return result
