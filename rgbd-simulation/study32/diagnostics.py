"""Exploratory, offline tests on frozen prefixes. Never publishes motion."""
import numpy as np
from pathlib import Path
from scipy.stats import binomtest
from score import read,save,evaluate
from belief import update,opposite,choose,room,clearance,rot
from score import errors
def replay(d,tau,instant):
    a=read(d/'run.json');q=.5
    t=np.loadtxt(d/'truth.csv',delimiter=',')
    for j,e in enumerate(a['events']):
        if 'evidence' not in e:break
        q=update(q,e['evidence'],instant)
        if max(q,1-q)>=tau:
            p=np.array(e['local'])
            z=p if q>.5 else opposite(p)
            # The camera snapshot is taken at rest just before the lidar scan.
            ok=errors(z,t[e['idx']])[2]
            return ('correct' if ok else 'wrong'),j+1
    return 'unresolved',None
def first(i):
    d=Path('raw')/str(i)/'blocked'
    e=read(d/'run.json')['events'][0]
    p=np.array(e['local']);X=np.load(d/'scan0.npy')
    a=choose(np.array([[30.,30.]]),p,e['q'],room(i,'blocked'),'blocked',[p[:2]],2.85)
    assert a is not None
    v=rot(a['yaw']-p[2])@np.array([a['length'],0.])
    gap=clearance(X,v)
    return dict(seed=i,yaw=a['yaw'],length=a['length'],min_scan_m=gap,
                excluded=int(gap<.52),action_taken=int('action' in e))
def main():
    tests=[];checks=[]
    for i in range(12):
        for m in ['active','pulse','alias']:
            for tau in [.88,.97]:
                for one in [True,False]:
                    result,k=replay(Path('raw')/str(i)/m,tau,one)
                    tests.append(dict(seed=i,mode=m,tau=tau,instant=int(one),decision=result,views=k))
        checks.append(first(i))
    save('prefix',tests);save('guard',checks)
    # Resample six wall/door geometries, collapsing paired starts and object layouts.
    rng=np.random.default_rng(3206);rows=[]
    for other in ['fixed','stride','turn']:
        a,b=[[evaluate(Path('raw')/str(i)/m) for i in range(24)] for m in ['active',other]]
        for key in ['recovered','success','explore_s','explore_m','views','total_s','total_m']:
            values=np.array([x[key]-y[key] for x,y in zip(a,b)]).reshape(-1,6).mean(0)
            lo,hi=np.percentile(rng.choice(values,(10000,6)).mean(1),[2.5,97.5])
            pos=int(sum(values>0));neg=int(sum(values<0))
            prob=binomtest(pos,pos+neg).pvalue if pos+neg else 1.
            rows.append(dict(a='active',b=other,metric=key,delta=values.mean(),low=lo,
                             high=hi,positive=pos,negative=neg,p=prob))
    save('six_geometry',rows)
if __name__=='__main__':main()
