"""Score the stored map against Gazebo truth without trajectory fitting."""
import csv,json,sys,re,itertools
from pathlib import Path
import cv2
import numpy as np
from study08_vision import rot,FX
from study09_detect import detect
from study10_query import query
cv2.setNumThreads(1)
STATES=['same','occluded','moved','same','occluded','clear','moved']
def save(path,table):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=table[0].keys())
        w.writeheader();w.writerows(table)
def decide(points,prior,z,pose):
    if len(points):
        p=min(points,key=lambda a:np.linalg.norm(a-prior))
        gap=np.linalg.norm(p-prior)
        if gap<=.60:return ('same' if gap<=.15 else 'moved'),p
    u0=rot(-pose[2])@(prior-pose[:2])
    if u0[0]<=0:return 'unknown',None
    u=round(319.5-FX*u0[1]/u0[0])
    if not 12<u<628:return 'unknown',None
    a=z[266:290,u-10:u+11]
    valid=a[np.isfinite(a)&(a>.1)]
    if len(valid)<.80*a.size:return 'unknown',None
    delta=np.median(valid)-(u0[0]-.3)
    return ('occluded' if delta<-.2 else 'clear' if delta>.2 else 'unknown'),None

def assess(out):
    r=json.loads((out/'result.json').read_text())
    gt=np.loadtxt(out/'truth.csv',delimiter=',',ndmin=2)
    log=(out/'orb.log').read_text(errors='replace')
    atlas=re.search(r'PRIOR (\d+) (\d+) (\d+)',log)
    tracks=re.findall(r'TRACK (\S+) (\d+) (\d+) (\d+) (\d+)',log)
    assert atlas
    good_map='Relocalized!!' in log and len(tracks)>0 and all(t[2]==atlas[1] for t in tracks)
    db=out.parent/'history.sqlite'
    k=r['seq'];pre=query(db,k-1);post=query(db,k)
    assert np.allclose(r['prior'],pre['last_observed']) and post['state']==r['status']
    assert np.allclose(post['last_observed'],r['point'] or r['prior'])
    assert (post['current'] is None)==(r['point'] is None)
    row=dict(chain=r['chain'],seq=k,condition=r['truth']['condition'],start=r['truth']['start'][0],
        status=r['status'],expected=STATES[k-1],frames=0,tracked=0,old_map=int(good_map),
        first_inliers=None,origin_error_m=None,init_mm=None,angle_deg=None,relocalized=0,
        stop_m=None,path_m=None,nav=0,object_mm=None,correct=0,joint=0,prior_y=r['prior'][1],
        saved_y=post['last_observed'][1],current=int(post['current'] is not None))
    if not (out/'trajectory.csv').stat().st_size:return row,None
    t=np.loadtxt(out/'trajectory.csv',delimiter=',',ndmin=2)
    idx=np.flatnonzero(t[:,1]==2)
    row.update(frames=len(t),tracked=len(idx))
    if not len(idx):return row,None
    i=idx[0]
    def actual(stamp):
        return np.array([np.interp(stamp,gt[:,0],v) for v in gt[:,1:4].T])
    start=actual(t[i,0]);end=actual(t[-1,0])
    err=np.linalg.norm(start[:2]-t[i,2:4])
    deg=abs(np.degrees(np.arctan2(np.sin(start[2]-t[i,4]),np.cos(start[2]-t[i,4]))))
    rel=good_map and err<=.15 and deg<=5
    stop=np.linalg.norm(end[:2]-[r.get('goal',r['prior'][0]-3.55),0])
    nav=rel and stop<=.25 and bool(r.get('votes'))
    target=np.array([r['truth']['x'],r['truth']['y']])
    e=np.linalg.norm(target-r['point'])*1000 if r['point'] and k in (1,3,4,7) else None
    ok=r['status']==STATES[k-1]
    row.update(first_inliers=int(tracks[i][3]),origin_error_m=np.linalg.norm(start[:2]),
               init_mm=err*1000,angle_deg=deg,relocalized=int(rel),stop_m=stop,
               path_m=np.linalg.norm(np.diff(gt[:,1:3],axis=0),axis=1).sum(),nav=int(nav),
               object_mm=e,correct=int(ok),joint=int(nav and ok and (e is None or e<=100)))
    if not r.get('votes'):return row,None
    rgb=cv2.imread(str(out/'final.png'))
    z=np.load(out/'depth.npy')
    pose=t[-1,2:5].copy()
    delta=rot(t[i,4]-t[i,8])@(t[-1,6:8]-t[i,6:8])
    pose[0]=.30*pose[0]+.70*(t[i,2]+delta[0])
    pts=[pose[:2]+rot(pose[2])@p for p in detect(rgb,z)]
    return row,(pts,z,pose,target)

def evaluate(root):
    sessions=[];ab=[]
    for c in range(6):
        folder=root/f'chain{c}'
        origin=np.array(query(folder/'history.sqlite',0)['last_observed'])
        assert query(folder/'history.sqlite')['version']==7
        assert query(folder/'history.sqlite',8)['current'] is None
        memories={m:origin.copy() for m in ['frozen','reset_after_loss','carry']}
        for k in range(1,8):
            out,=folder.glob(f'{k}_*')
            row,data=assess(out)
            sessions.append(row)
            for m,prior in memories.items():
                status,p=('unknown',None) if data is None else decide(*[data[0],prior,data[1],data[2]])
                e=np.linalg.norm(p-data[3])*1000 if p is not None and k in (1,3,4,7) else None
                ok=status==STATES[k-1]
                ab.append(dict(chain=c,seq=k,method=m,status=status,correct=int(ok),
                    strict=int(row['nav'] and ok and (e is None or e<=100)),prior_y=prior[1]))
                if m!='frozen' and p is not None:memories[m]=p
                if m=='reset_after_loss' and p is None:memories[m]=origin.copy()
    save(root/'sessions.csv',sessions);save(root/'replay.csv',ab)
    stats=[]
    for m in ['frozen','reset_after_loss','carry','online']:
        data=sessions if m=='online' else [r for r in ab if r['method']==m]
        strict='joint' if m=='online' else 'strict'
        stats.append(dict(method=m,n=len(data),correct=sum(r['correct'] for r in data),
                          joint=sum(r[strict] for r in data),**{'step'+str(k):sum(r['correct'] for r in data if r['seq']==k) for k in range(1,8)}))
    save(root/'summary.csv',stats)
    def scores(m):return np.array([np.mean([r['correct'] for r in ab if r['method']==m and r['chain']==c]) for c in range(6)])
    tests=[]
    for m in ['frozen','reset_after_loss']:
        d=scores('carry')-scores(m)
        p=np.mean(abs(np.array(list(itertools.product([-1,1],repeat=6)))@d)>=abs(sum(d))-1e-10)
        tests.append(dict(reference=m,delta=d.mean(),paired_p=p))
    save(root/'paired.csv',tests)
    print((root/'summary.csv').read_text())
if __name__=='__main__':evaluate(Path(sys.argv[1]))
