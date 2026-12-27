from natural import *
from pathlib import Path
import csv
D=Path('results');D.mkdir(exist_ok=True)
def read(d,name):return json.loads((d/(name+'.json')).read_text())
def save(name,rows):
    with (D/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def truth(d):
    o=np.array(read(d.parent/'0','truth')['poses'][0])
    a=read(d,'truth')
    t=np.array(a['poses'])-o
    t[:,:2]=t[:,:2]@rot(o[2])
    # The stored x is the front surface. Detector predicts the box centre.
    box=rot(-o[2])@(np.array(a['box'])+[.30,0]-o[:2])
    return t,box
def passing(p,t):
    return int(np.linalg.norm(p[:2]-t[:2])<.15 and abs(p[2]-t[2])<np.deg2rad(5))
