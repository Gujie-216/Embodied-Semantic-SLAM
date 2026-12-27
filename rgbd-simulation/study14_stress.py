"""Offline scale perturbations, no regeneration of motion or images."""
from study14_score import *
def stress():
    snapshots=[]
    for i in range(3):
        for c in range(2):
            for r in range(3):
                tag=f'm{i}_c{c}_r{r}'
                gt=np.loadtxt(R/'worlds'/tag/'truth.csv',delimiter=',')
                run=[]
                for j in range(4):
                    a=read(R/'input'/f'{tag}_{j}'/'output.json')
                    t=a['t']
                    pose=a['estimates'].get('raw',{}).get('pose')
                    run.append((pose,np.array(a['wheel']),gt[np.argmin(abs(gt[:,0]-t)),1:3],
                                a['estimates'].get('fusion',{}).get('pose')))
                snapshots.append((i,run))
    results=[]
    for mode in ['prior','revisit','both']:
        for pct in [-5,-2,-1,0,1,2,5]:
            errors=[]
            for i,run in snapshots:
                model=Model(i)
                if mode!='revisit':model.w*=1+pct/100
                for p,w,gt,ref in run:
                    w=w.copy()
                    if mode!='prior':w[:2]*=1+pct/100
                    if p is None:continue
                    estimate=model.update(p,w,np.zeros((8,8,3),np.uint8),np.ones((8,8)))
                    q=estimate['fusion']['pose']
                    if pct==0:assert np.allclose(q,ref)
                    errors.append(1000*np.linalg.norm(q[:2]-gt))
            results.append(dict(mode=mode,pct=pct,n=len(errors),
                mean_mm=np.mean(errors),under50=sum(e<=50 for e in errors)))
    save('stress',results)
if __name__=='__main__':stress()
