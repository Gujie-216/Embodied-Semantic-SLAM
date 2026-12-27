"""Paired dual-box evaluation. Truth is reserved for initial alignment and scoring."""
import sys,json
from pathlib import Path
import numpy as np
import cv2
from scipy.spatial.transform import Rotation
from study06_eval import poses,measure_front,save

def boxes(folder,stamp,info):
    rgb=cv2.imread(str(folder/'rgb'/f'{stamp}.png'))
    d=cv2.imread(str(folder/'depth'/f'{stamp}.png'),-1)
    red=cv2.inRange(rgb,(0,0,100),(12,12,255))
    n,labels,stats,_=cv2.connectedComponentsWithStats(red)
    k=info['camera_matrix_row_major']
    result=[]
    for i in range(1,n):
        if stats[i,4]<360:
            continue
        mask=labels==i
        try:
            p,(u,v,z)=measure_front(mask,d,info)
        except ValueError:
            continue
        area=k[0]*k[4]*.48/(z/info['depth_units_per_m'])**2
        if (mask & (d==z)).sum()>=.9*area:
            result.append((abs(u-k[2]),np.r_[p,1]))
    return [p for _,p in sorted(result,key=lambda a:a[0])]

def gates(T,T0,r):
    # Pure lateral motion, camera heading held constant.
    trans=np.linalg.norm((T-T0)[[0,2],3])
    angle=Rotation.from_matrix(T[:3,:3]@T0[:3,:3].T).magnitude()
    rot=r*angle
    def gate(a,b):
        return np.clip(.010+2*np.hypot(a,b),.010,.100)
    return dict(ungated=np.inf,fixed10=.01,fixed20=.02,fixed50=.05,fixed100=.1,
                no_rotation=gate(trans,0),no_translation=gate(0,rot),
                adaptive=gate(trans,rot)),trans,rot

def trial(folder):
    gt=poses(folder/'groundtruth.txt')
    orb=poses(folder/'orb/CameraTrajectory.txt')
    stamps=[l.split()[0] for l in (folder/'associations.txt').read_text().splitlines()]
    info=json.loads((folder/'summary.json').read_text())
    event=json.loads((folder/'event.json').read_text())
    start=round(float(stamps[0]),6)
    T0=gt[start]
    align=T0@np.linalg.inv(orb[start])
    initial=boxes(folder,stamps[0],info)
    assert len(initial)==2
    memory=(T0@initial[0])[:3]
    r=np.linalg.norm(initial[0][:3])
    errors=[np.linalg.norm((align@orb[k]-gt[k])[:3,3]) for k in gt.keys()&orb.keys()]
    metrics=dict(run=folder.name,frames=len(gt),tracked=len(errors),rmse_mm=1000*np.sqrt(np.mean(np.square(errors))),
                 gap_ms=info['max_pose_interpolation_gap_ms'],view=event['view'])
    records=[]
    for stage,i in [('blocked',event['index']),('return',len(stamps)-1)]:
        stamp=stamps[i]
        t=round(float(stamp),6)
        points=boxes(folder,stamp,info)
        truth=gt[t]
        T=align@orb[t] if t in orb else None
        metrics[stage+'_boxes']=len(points)
        rules,a,b=gates(T if T is not None else T0,T0,r)
        for method,gate in dict(rules,oracle=.1,static=.1).items():
            pose=truth if method=='oracle' else T0 if method=='static' else T
            row=dict(run=folder.name,stage=stage,method=method,frame=i,stamp=stamp,
                     gate_mm=1000*gate if pose is not None else None,trans_mm=1000*a,rot_mm=1000*b)
            if pose is None or not points:
                row.update(status='missing')
            else:
                positions=np.array([(pose@p)[:3] for p in points])
                distances=np.linalg.norm(positions-memory,axis=1)
                j=np.argmin(distances)
                dist=distances[j]
                # Only after selection, label the physical object with the GT pose.
                target=np.array([-.35,0,.4])
                identity=np.linalg.norm((truth@points[j])[:3]-target)<.1
                err=np.linalg.norm(positions[j]-target)
                status='reject' if dist>gate else 'distractor' if not identity else 'correct' if err<=.1 else 'bad_location'
                row.update(distance_mm=1000*dist,error_mm=1000*err,status=status)
            records.append(row)
    return metrics,records

def evaluate(root,n=3):
    runs=[]; rows=[]
    for i in range(1,n+1):
        for side in ('left','right'):
            run,items=trial(root/f'{side}{i}')
            runs.append(run); rows.extend(items)
    save(root/'quality.csv',runs)
    save(root/'decisions.csv',rows)
    summary=[]
    for method in dict.fromkeys(x['method'] for x in rows):
        block,ret=[[x for x in rows if x['method']==method and x['stage']==stage] for stage in ('blocked','return')]
        count=lambda group,status:sum(x['status']==status for x in group)
        ok=count(ret,'correct')
        summary.append(dict(method=method,N=len(ret),blocked_wrong=count(block,'distractor'),
            blocked_reject=count(block,'reject'),blocked_missing=count(block,'missing'),
            correct=ok,rejected=count(ret,'reject'),wrong=count(ret,'distractor')+count(ret,'bad_location'),
            missing=count(ret,'missing'),QSR=ok/len(ret),both=sum(x['status']=='reject' and y['status']=='correct' for x,y in zip(block,ret))))
    save(root/'ablation.csv',summary)
    print((root/'ablation.csv').read_text())
if __name__=='__main__':
    evaluate(Path(sys.argv[1]))
