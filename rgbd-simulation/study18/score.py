import csv,json
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
from study08_vision import rot,FX
D=Path('results');D.mkdir(exist_ok=True)
def save(name,rows):
    with (D/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
from memory import same,run,gate
modes={'fixed':(99,1,0,True),'instant':(1,0,0),'no_visibility':(3,0,1),
       'one':(1,1,0),'two':(2,1,0),'no_undo':(3,1,0),
       'full':(3,1,1),'four':(4,1,1)}
frames=[];scores=[];stress=[];bursts=[];cost=[]
folders=sorted(Path('raw').glob('m*r*'))
assert len(folders)==12
for d in folders:
    name=d.name;i=int(name[1]);r=int(name[3])
    old=json.loads(Path(f'runs/study17/ref/m{i}/memory.json').read_text())['1']
    obs=json.loads((d/'obs.json').read_text())
    log=json.loads((d/'events.json').read_text())
    assert len(log)==len(obs)==28
    enc=np.loadtxt(d/'encoder.csv',delimiter=',')
    cost.append(dict(run=name,turn_rad=np.abs(np.diff(enc[:,-1])).sum(),
                     triggers=sum(row[3] for row in log[::4]),
                     seconds=log[-1][4+1]-log[0][5]))
    for j,(o,line) in enumerate(zip(obs,log)):
        idx=np.argmin(abs(enc[:,0]-line[5]))
        prior=enc[idx,3:5]+[5.04+.04*r,[-.05,.04,-.02,.06][r]]
        o['prior']=prior
        if j%4==3:
            shift=np.array([.30*(-1)**r,0])
            for case,a,b,c in [('clean',0,0,0),('pose',1,0,0),('map',0,1,0),
                               ('both',1,1,0),('all',1,1,1)]:
                g=o['p'][:2]+shift*b
                decision=gate(prior+shift*a,g,[5.1,0]+shift*c,o['q'])
                stress.append(dict(run=name,phase=line[0],case=case,decision=decision,
                    unsafe=int(decision in ('accept','pose_alarm') and
                               np.linalg.norm(g-line[6:8])>.15)))
    for mode,args in modes.items():
        good=[];false=0;writes=0
        for j,((state,act),line) in enumerate(zip(run(obs,old,*args),log)):
            truth=[None if y==9 else [7.875,y] for y in line[1:3]]
            ok=all(map(same,state,truth));good.append(int(ok))
            false+=int('delete' in act and line[0] in ('base','cover'))
            writes+=sum(a in ('write','delete','rollback') for a in act)
            frames.append(dict(run=name,mode=mode,t=j,phase=line[0],
                green=state[0],yellow=state[1],actions='/'.join(act),ok=int(ok)))
        scores.append(dict(run=name,mode=mode,end=sum(good[3::4]),frames=sum(good),
                           false_delete=false,writes=writes))
    for length in range(1,6):
        seq=[dict(o) for o in obs[8:12]*3]
        for o in seq[:length]:o['green']=[7.875,1.96]
        for mode in ['one','two','no_undo','full','four']:
            states=list(run(seq,old,*modes[mode]))
            bad=[not same(s[0],old) for s,a in states]
            bursts.append(dict(run=name,length=length,mode=mode,bad=sum(bad),
                recovery=bad[length:].index(False),rollback=sum('rollback' in a for s,a in states)))
for key,rows in [('frames',frames),('scores',scores),('stress',stress),
                 ('bursts',bursts),('cost',cost)]:save(key,rows)
summary=[]
for m in modes:
    sub=[s for s in scores if s['mode']==m]
    summary.append(dict(mode=m,**{k:sum(s[k] for s in sub) for k in
                                    ('end','frames','false_delete','writes')}))
save('summary',summary)
pairs=[]
for m in modes:
    diff=np.array([a['end']-b['end'] for a,b in zip(
        [s for s in scores if s['mode']=='full'],[s for s in scores if s['mode']==m])])
    w=int(sum(diff>0));l=int(sum(diff<0))
    pairs.append(dict(other=m,wins=w,losses=l,ties=12-w-l,delta=diff.mean()/7,
                      p=binomtest(w,w+l).pvalue if w+l else 1))
save('pairs',pairs)
isolated=[]
for d in folders:
    obs=json.loads((d/'obs.json').read_text())
    old=json.loads(Path(f'runs/study17/ref/m{d.name[1]}/memory.json').read_text())['1']
    for phase,start in [('cover',4),('clear',8),('remove',16)]:
        clip=[dict(o,prior=[5.1,0]) for o in obs[start:start+4]]
        for mask in (False,True):
            state,act=list(run(clip,old,3,mask,True))[-1]
            isolated.append(dict(run=d.name,phase=phase,mask=mask,
                                 deleted=int(state[0] is None)))
save('isolated',isolated)
