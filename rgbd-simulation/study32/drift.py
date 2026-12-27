"""Separate data-integrity verification from the 1 cm stationary drift alert."""
from score import read,save
from pathlib import Path
import numpy as np
def drift(root,i):
    d=Path(root)/str(i)/'prolonged';a=read(d/'run.json')
    t=np.loadtxt(d/'truth.csv',delimiter=',')
    h=t[a['start'][0]:];h=h[h[:,0]<=a['restored']]
    delta=np.linalg.norm(h[:,1:3]-h[0,1:3],axis=1)
    speed=np.linalg.norm(np.diff(h[:,1:3],axis=0),axis=1)/np.diff(h[:,0])
    c=None;nonzero=None
    if (d/'cmd.csv').exists():
        cmd=np.loadtxt(d/'cmd.csv',delimiter=',')
        cmd=cmd[cmd[:,0]<a['restored']]
        c=len(cmd);nonzero=int(np.any(cmd[:,1:3]!=0,axis=1).sum())
        assert c==len(a['hold'])
    return dict(dataset=root,seed=i,hold_s=a['restored']-a['start'][1],
            max_drift_mm=delta.max()*1e3,alert_10mm=int(delta.max()>=.01),
            max_mm_s=speed.max()*1e3,odom_norm_mm=np.linalg.norm(a['events'][0]['odom'][:2])*1e3,
            recorded_commands=c,nonzero_commands=nonzero)
if __name__=='__main__':
    rows=[drift('raw',i) for i in range(12,24)]
    rows.extend(drift('probe',i) for i in (18,19) if Path(f'probe/{i}/prolonged/cmd.csv').is_file())
    save('stationary',rows)
