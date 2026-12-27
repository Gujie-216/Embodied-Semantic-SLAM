"""Blind scoring functions. Source labels enter calibration and evaluation only."""
import csv,json,cv2,numpy as np
from pathlib import Path
from study09_detect import detect
R=Path('runs/study12')
def save(name,rows):
    with (R/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def width(folder):
    pts=np.asarray(detect(cv2.imread(str(folder/'final.png')),np.load(folder/'depth.npy')))
    if len(pts)==3:return max(np.linalg.norm(a-b) for a in pts for b in pts)
def decide(scores,span,method,cut):
    rank=sorted(scores,key=lambda i:(-scores[i],i))
    k,j=rank[:2]
    top=scores[k]
    gap=(top-scores[j])/max(1,top)
    if method=='first':return next((i for i in sorted(scores) if scores[i]),-1)
    if not top:return -1
    if method in ('count','both','semantic') and top<cut:return -1
    if method in ('margin','both','semantic') and gap<.25:return -1
    if method=='semantic' and span is not None and abs(span-refs[k])>.05:return -1
    return k
refs=[width(R/'ref'/f'm{i}') for i in range(3)]
