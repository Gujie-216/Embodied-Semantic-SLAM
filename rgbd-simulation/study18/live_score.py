import json,csv,numpy as np
from pathlib import Path
from memory import same
rows=[]
for policy in ['stay','reset']:
    for i in range(3):
        d=Path(f'{policy}/m{i}r1')
        log=json.loads((d/'events.json').read_text())
        history=[json.loads(s) for s in (d/'history.jsonl').read_text().splitlines()]
        assert len(history)==len(log)==28
        assert history[-1]==json.loads((d/'map.json').read_text())
        enc=np.loadtxt(d/'encoder.csv',delimiter=',')
        truth=np.loadtxt(d/'truth.csv',delimiter=',')
        ok=[]
        for st,line in zip(history,log):
            gt=[None if y==9 else [7.875,y] for y in line[1:3]]
            ok.append(int(all(map(same,st['state'],gt))))
        rows.append(dict(policy=policy,layout=i,end=sum(ok[3::4]),frames=sum(ok),
            encoder_turn=np.abs(np.diff(enc[:,-1])).sum(),
            yaw_travel=np.abs(np.diff(truth[:,-1])).sum(),
            elapsed=enc[-1,0]-enc[0,0]))
with open('results/live.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
