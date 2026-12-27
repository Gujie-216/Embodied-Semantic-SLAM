from pathlib import Path
import json,csv,numpy as np
from study17_geo import align
from memory import gate,same
def save(name,rows):
    with open('results/'+name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader();w.writerows(rows)
rows=[]
for d in sorted(Path('raw').glob('m*r*')):
    i=int(d.name[1]);sign=(-1)**int(d.name[3])
    ref=np.load(f'runs/study17/ref/m{i}/cloud.npy')
    log=json.loads((d/'events.json').read_text())
    enc=np.loadtxt(d/'encoder.csv',delimiter=',')
    for k,line in enumerate(log[3::4]):
        idx=np.argmin(abs(enc[:,0]-line[5]))
        prior=enc[idx,3:5]+[5.1,0]
        scan=np.load(d/f'{k}_3/scan.npy')
        for shift in (0,.1,.15,.2,.3,.45):
            g,q=align(scan,ref+[sign*shift,0],i,[*prior,line[4]])
            a=gate(prior,g[:2],[5.1,0],q)
            r=int(d.name[3])
            dock=np.array([5.04+.04*r,[-.05,.04,-.02,.06][r]])
            corrected=gate(prior+dock-[5.1,0],g[:2],dock,q)
            blocked=corrected in ("freeze","map_alarm")
            e=np.linalg.norm(g[:2]-line[6:8])
            rows.append(dict(run=d.name,k=k,shift=shift,ratio=q,error=e,
                calibrated=int(blocked),miss=int(not blocked and e>.15),
                alarm=int(a in ('freeze','map_alarm')),unsafe=int(a in
                ('accept','pose_alarm') and e>.15)))
save('map_shift',rows)
for s in sorted(set(r['shift'] for r in rows)):
    part=[a for a in rows if a['shift']==s]
    print(s,sum(a['alarm'] for a in part),sum(a['unsafe'] for a in part))
