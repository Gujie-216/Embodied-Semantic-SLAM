"""One initial SE(3) alignment per sequence. No trajectory fitting or gap filling."""
import sys,json
from pathlib import Path
import numpy as np
import cv2
from scipy.spatial.transform import Rotation
from study03_measure import measure_front
from study05_eval import save
from study03 import POSITIONS

def poses(file):
    result={}
    for row in np.loadtxt(file,ndmin=2):
        t=np.eye(4)
        t[:3,:3]=Rotation.from_quat(row[4:]).as_matrix()
        t[:3,3]=row[1:4]
        result[round(row[0],6)]=t
    return result

def evaluate(folder):
    gt=poses(folder/'groundtruth.txt')
    orb=poses(folder/'orb/CameraTrajectory.txt')
    stamps=[line.split()[0] for line in (folder/'associations.txt').read_text().splitlines()]
    info=json.loads((folder/'summary.json').read_text())
    event=json.loads((folder/'event.json').read_text())
    start=round(float(stamps[0]),6)
    align=gt[start]@np.linalg.inv(orb[start])
    rows=[]
    for i,s in enumerate(stamps):
        key=round(float(s),6)
        truth=gt[key]
        est=align@orb[key] if key in orb else None
        row=dict(frame=i,time=s,tracked=est is not None,visible=False)
        if est is not None:
            row['pose_m']=np.linalg.norm(truth[:3,3]-est[:3,3])
            row['rotation_deg']=np.degrees(Rotation.from_matrix(truth[:3,:3].T@est[:3,:3]).magnitude())
        image=cv2.imread(str(folder/'rgb'/f'{s}.png'))
        depth=cv2.imread(str(folder/'depth'/f'{s}.png'),-1)
        red=cv2.inRange(image,(0,0,100),(12,12,255))>0
        rows.append(row)
        try:
            center,(_,_,raw)=measure_front(red,depth,info)
        except ValueError:
            continue
        k=info['camera_matrix_row_major']
        if (red&(depth==raw)).sum()<.9*k[0]*k[4]*.48/(raw/info['depth_units_per_m'])**2:
            continue
        row['visible']=True
        for name,pose in [('fixed',gt[start]),('gt',truth),('orb',est)]:
            if pose is None:
                continue
            point=(pose@np.r_[center,1])[:3]
            if i==0:
                memory=point
            row[name+'_distance_m']=np.linalg.norm(point-memory)
            row[name+'_error_m']=np.linalg.norm(point-POSITIONS['A'])
    save(folder/'frames.csv',rows)
    assert rows[0]['visible'] and not rows[event['index']]['visible']
    errors=[r['pose_m'] for r in rows if r['tracked']]
    result=dict(scene=folder.name,view=event['view'],frames=len(rows),tracked=len(errors),
                rmse_m=np.sqrt(np.mean(np.square(errors))),max_gap_s=info['max_frame_interval_s'])
    for name in ('fixed','gt','orb'):
        d=rows[-1].get(name+'_distance_m')
        e=rows[-1].get(name+'_error_m')
        result.update({name+'_distance_m':d,name+'_error_m':e,name+'_status':
                       'unanswered' if d is None else 'rejected' if d>.1 else 'correct' if e<=.1 else 'wrong'})
    return result

if __name__=='__main__':
    root=Path(sys.argv[1])
    save(root/'results.csv',[evaluate(root/s) for s in ('left','right')])
    print((root/'results.csv').read_text())
    import csv
    with (root/'results.csv').open() as f:
        scores=list(csv.DictReader(f))
    sweep=[]
    for threshold in (5,10,20,50,100):
        for method in ('fixed','gt','orb'):
            hits=sum(bool(r[method+'_distance_m']) and
                     float(r[method+'_distance_m'])*1000<=threshold and
                     float(r[method+'_error_m'])<=.10 for r in scores)
            sweep.append(dict(gate_mm=threshold,method=method,correct=hits,total=len(scores),QSR=hits/len(scores)))
    save(root/'gates.csv',sweep)
