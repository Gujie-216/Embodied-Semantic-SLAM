"""Offline paired policy comparison. No ROS or running Gazebo required."""
import csv,json,sys
from pathlib import Path
import numpy as np
from study03_measure import read_red_depth,measure_front,world_center,camera_pose

SCENES=('open','left','right')
VIEWS=('P1','repeat','P2','P3')
LIMIT=.10

def inspect(folder):
    red,d,info=read_red_depth(folder)
    pose=np.array(json.loads((folder/'pose.json').read_text())[0])
    k=np.array(info['camera_matrix_row_major']).reshape(3,3)
    depth=d/info['depth_units_per_m']
    # Count nearby foreground in a central horizontal band.
    v,u=np.rint(k[:2,2][::-1]).astype(int)
    near=(depth[v-10:v+10]>0)&(depth[v-10:v+10]<1.)
    left,right=[int(a.sum()) for a in (near[:,:u],near[:,u:2*u])]
    row=dict(scene=folder.parent.name,view=folder.name,time=info['timestamp'],
             camera_y=pose[1],left=left,right=right,valid=False)
    try:
        center,(x,y,raw)=measure_front(red,d,info)
    except ValueError as e:
        row['reason']=str(e)
        return row
    # Reject a residual sliver by checking the visible front area.
    expected=k[0,0]*k[1,1]*.60*.80/(raw/info['depth_units_per_m'])**2
    coverage=float((red&(d==raw)).sum()/expected)
    row.update(coverage=coverage,u=x,v=y)
    if coverage<.90:
        row['reason']='partial face'
        return row
    point=world_center(center,pose)
    truth=np.array(info['box_center_world_m'])
    row.update(valid=True,X=point[0],Y=point[1],Z=point[2],
               error_m=np.linalg.norm(point-truth),
               static_error_m=np.linalg.norm(world_center(center,camera_pose())-truth))
    return row

def choose(first):
    if first['valid']:
        return 'P1'
    return 'P3' if first['left']>first['right'] else 'P2'

def save(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        writer.writeheader()
        writer.writerows(rows)

def evaluate(root):
    bank={(s,v):inspect(root/s/v) for s in SCENES for v in VIEWS}
    save(root/'views.csv',list(bank.values()))
    # Associate a single static object and fuse accepted independent viewpoints.
    track=[]
    points=[]
    for v in ('P1','P2','P3'):
        row=bank['open',v]
        if not row['valid']:
            continue
        point=np.array([row[k] for k in 'XYZ'])
        distance=np.linalg.norm(point-np.mean(points,axis=0)) if points else 0.
        if distance>LIMIT:
            continue
        points.append(point)
        x,y,z=np.mean(points,axis=0)
        truth=json.loads((root/'open'/v/'metadata.json').read_text())['box_center_world_m']
        track.append(dict(view=v,object_id='red_box_01',distance_m=distance,X=x,Y=y,Z=z,
                          fused_error_m=np.linalg.norm(np.array([x,y,z])-truth)))
    if track:
        save(root/'track.csv',track)
    trials=[]
    for s in SCENES:
        first=bank[s,'P1']
        for policy,target in [('fixed','repeat'),('always_P2','P2'),('always_P3','P3'),('active',choose(first))]:
            v='P1' if first['valid'] else target
            r=bank[s,v]
            status=('correct' if r['error_m']<=LIMIT else 'wrong') if r['valid'] else 'unanswered'
            trials.append(dict(policy=policy,scene=s,view=v,status=status,observations=1+(v!='P1'),
                               travel_m=abs(r['camera_y']-first['camera_y']),error_m=r.get('error_m')))
    save(root/'trials.csv',trials)
    summary=[]
    for policy in dict.fromkeys(r['policy'] for r in trials):
        rows=[r for r in trials if r['policy']==policy]
        errors=[r['error_m'] for r in rows if r['error_m'] is not None]
        counts={k:sum(r['status']==k for r in rows) for k in ('correct','wrong','unanswered')}
        summary.append(dict(policy=policy,**counts,QSR=counts['correct']/len(rows),
                            mean_error_m=np.mean(errors) if errors else None,
                            travel_m=sum(r['travel_m'] for r in rows),observations=sum(r['observations'] for r in rows)))
    save(root/'summary.csv',summary)
    print((root/'summary.csv').read_text())

if __name__=='__main__':
    evaluate(Path(sys.argv[1]))
