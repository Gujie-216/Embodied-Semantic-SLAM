from memory import run,same
import csv,json,numpy as np
from pathlib import Path
rows=[]
for seed in range(30):
    rng=np.random.default_rng(1800+seed)
    i=seed%3
    old=json.loads(Path(f'runs/study17/ref/m{i}/memory.json').read_text())['1']
    obs=[];truth=[]
    for cycle in range(10):
        d=Path(f'raw/m{i}r{rng.integers(4)}')
        clip=json.loads((d/'obs.json').read_text())
        log=json.loads((d/'events.json').read_text())
        for k in [2,1,2,3,4,5,6]:
            duration=int(rng.integers(5,13))
            burst=int(rng.choice([0,1,2,3,4],p=[.5,.2,.15,.1,.05]))
            for t in range(duration):
                o=dict(clip[k*4+t%4],prior=[5.1,0])
                if t>=duration-burst:o['green']=[7.875,2.95]
                obs.append(o)
                truth.append([None if y==9 else [7.875,y] for y in log[k*4][1:3]])
    for k,undo in [(1,0),(2,0),(3,0),(3,1),(4,1)]:
        good=changes=roll=0
        for (s,act),gt in zip(run(obs,old,k,True,undo),truth):
            good+=int(all(map(same,s,gt)))
            changes+=sum(a in ('write','delete','rollback') for a in act)
            roll+=act.count('rollback')
        rows.append(dict(seed=seed,k=k,undo=undo,n=len(obs),rate=good/len(obs),
                         changes=changes,rollbacks=roll))
with open('results/long.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
for j in range(5):
    a=np.array([r['rate'] for r in rows[j::5]])
    print(j,a.mean(),a.std(ddof=1))
