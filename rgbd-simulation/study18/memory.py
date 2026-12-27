import numpy as np
from study08_vision import rot,FX
def same(a,b):
    if a is None or b is None:return a is b
    return np.linalg.norm(np.subtract(a,b))<=.12
def visible(o,old):
    x,y=rot(o['p'][2]).T@(np.subtract(old,o['p'][:2]))
    if x<=0:return False
    u=round(319.5-FX*y/x)
    return 7<=u<633 and np.median(o['z'][u-6:u+7])>x+.18
def gate(prior,geo,dock,q):
    if q<.42:return 'freeze'
    if not same(geo,dock):return 'map_alarm' if same(prior,dock) else 'freeze'
    return 'accept' if same(prior,geo) else 'pose_alarm'
class Entry:
    def __init__(self,value):
        self.value=value;self.history=[];self.n=0
    def step(self,o,v,k,mask,undo):
        if same(v,self.value):
            self.n=0;return 'keep'
        if v is None and mask and not visible(o,self.value):
            self.n=0;return 'unknown'
        if self.n and same(v,self.candidate):self.n+=1
        else:self.candidate=v;self.n=1
        previous=self.history and same(self.history[-1],v)
        if undo and previous and self.n>=2:
            self.value=self.history.pop();self.n=0;return 'rollback'
        if self.n<k:return 'pending'
        self.history.append(self.value);self.value=v;self.n=0
        return 'delete' if v is None else 'write'
def run(obs,old,k,mask,undo,locked=False):
    entries=[Entry(old),Entry(None)]
    for o in obs:
        allowed=gate(o['prior'],o['p'][:2],[5.1,0],o['q'])
        actions=[]
        for obj,color in zip(entries,['green','yellow']):
            if locked or allowed in ('freeze','map_alarm'):a='hold'
            else:a=obj.step(o,o[color],k,mask,undo)
            actions.append(a)
        yield [e.value for e in entries],actions
