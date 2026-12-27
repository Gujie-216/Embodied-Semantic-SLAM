from study15_model import Estimator,rot,advance,delta,wrap,detect
import numpy as np
def distance(a,b):
    d=delta(a,b)
    return float(np.linalg.norm(d*[1,1,.8]))
class Filter:
    def __init__(self,i,variant='full',threshold=.16):
        self.base=Estimator(i);self.variant=variant
        self.x=None;self.threshold=threshold;self.mem=None
    def update(self,pose,n,w,imu,boxes):
        v=self.base.align(pose) if pose is not None else None
        scores={};weights=[1.,0.,0.];state='init';allow=True
        if self.x is None:
            assert v is not None
            x=v
        else:
            a=advance(self.x,self.w,w)
            b=advance(self.x,np.zeros(3),np.array(imu['plain' if self.variant=='no_zupt' else 'inc']))
            t=self.threshold
            wi=distance(a,b)
            scores['wi']=wi
            qv=float(np.clip(n/200,.15,1))
            if v is None:
                state='lost';allow=False
                weights=[0,.55,.45] if wi<=t else [0,0,1]
            else:
                vw,vi=distance(v,a),distance(v,b)
                scores.update(vw=vw,vi=vi)
                if max(vw,vi,wi)<=t:
                    state='agree';weights=[4*qv,1,.5]
                elif wi<=t and min(vw,vi)>t:
                    state='vision';weights=[0,1,1];allow=False
                elif vi<=t and min(vw,wi)>t:
                    state='wheel';weights=[4*qv,0,1]
                elif vw<=t and min(vi,wi)>t:
                    state='imu';weights=[4*qv,1,0]
                else:
                    state='uncertain';weights=[0,0,1];allow=False
            if self.variant=='no_imu':
                weights=[1,0,0] if v is not None else [0,1,0]
                if v is not None and distance(v,a)<t:weights=[.75,.25,0]
                allow=v is not None
            if self.variant=='equal':
                weights=[int(v is not None),1,1];allow=v is not None
            if self.variant=='no_gate':allow=True
            if self.variant=='no_wheel':
                weights=[4,0,1] if v is not None and distance(v,b)<=t else [0,0,1]
                allow=weights[0]>0
            weights=(np.array(weights)/sum(weights)).tolist()
            x=b+weights[1]*delta(a,b)
            if v is not None:x+=weights[0]*delta(v,b)
            x[2]=wrap(x[2])
        self.x=x;self.w=w.copy()
        write=allow and len(boxes)==3
        if write:
            self.mem=sorted([x[:2]+rot(x[2])@p for p in boxes],key=lambda p:p[1])[1].tolist()
        return dict(pose=x.tolist(),state=state,weights=weights,scores=scores,
                    write=bool(write),memory=self.mem)
