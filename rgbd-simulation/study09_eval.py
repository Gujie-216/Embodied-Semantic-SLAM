"""Evaluate complete sessions, including failure states. No ROS required."""
import json,sqlite3,sys,csv,itertools
from pathlib import Path
import numpy as np
import cv2
from study08_vision import rot,FX
from study09_detect import detect
cv2.setNumThreads(1)
cases=['learn','same','move','hidden','absent']
expected=['learned','same','moved','occluded','clear']
def save(path,rows):
    with path.open('w',newline='') as file:
        w=csv.DictWriter(file,fieldnames=rows[0])
        w.writeheader();w.writerows(rows)
def memory(path):
    db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
    row=db.execute("SELECT x,y,state FROM memory WHERE id='red_box_01'").fetchone()
    db.close()
    return row

def replay(out,t,prior,method):
    frame=cv2.imread(str(out/'final.png'));z=np.load(out/'depth.npy')
    pose=t[2:5].copy()
    if method=='wheel':pose=t[6:9]
    if method=='blend':pose[0]=.3*pose[0]+.7*t[6]
    pts=[pose[:2]+rot(pose[2])@p for p in detect(frame,z)]
    if prior is None:
        if len(pts)!=3:return 'unknown',None
        return 'learned',sorted(pts,key=lambda x:x[1])[1]
    if method=='stale':return 'same',prior
    if pts:
        p=min(pts,key=lambda p:np.linalg.norm(p-prior))
        gap=np.linalg.norm(p-prior)
        if gap<=.15:return 'same',p
        if gap<=.60 or method=='nearest':return 'moved',p
    if method=='nearest':return 'unknown',None
    relative=rot(-pose[2])@(prior-pose[:2])
    u=int(round(319.5-FX*relative[1]/relative[0]))
    if not 12<u<628:return 'unknown',None
    a=z[266:290,u-10:u+11];v=a[np.isfinite(a)&(a>.1)]
    if len(v)<.8*a.size:return 'unknown',None
    delta=np.median(v)-relative[0]+.3
    return ('occluded' if delta<-.2 else 'clear' if delta>.2 else 'unknown'),None

def evaluate(root):
    runs=[]; comparisons=[];summary=[]
    for folder in sorted(root.glob('c[0-9]*')):
        base=memory(folder/'memory.sqlite')
        priors={}
        if base is None:
            assert json.loads((folder/'learn/result.json').read_text())['status']!='learned'
            continue
        for variant,want in zip(cases,expected):
            out=folder/variant
            r=json.loads((out/'result.json').read_text())
            t=np.loadtxt(out/'trajectory.csv',delimiter=',',ndmin=2)
            gt=np.loadtxt(out/'truth.csv',delimiter=',',ndmin=2)
            xy=np.array([np.interp(t[:,0],gt[:,0],col) for col in gt[:,1:3].T]).T
            tracked=t[:,1]==2
            rmse=np.sqrt(np.mean(np.sum((xy[tracked]-t[tracked,2:4])**2,axis=1)))
            target=np.array([r['truth'][k] for k in ('x','y')])
            state=r['status'];point=r['point']
            if variant=='learn':
                assert np.allclose(base[:2],point) and base[2]=='learned'
            else:
                assert np.allclose(r['prior'],base[:2])
                after=memory(out/'after.sqlite')
                assert after[2]==state and np.allclose(after[:2],point or base[:2])
            err=np.linalg.norm(point-target) if point is not None and variant not in ['hidden','absent'] else None
            stop=np.linalg.norm(xy[-1]-[r['goal'],0])
            passed=gt[:,1].max()>3.8 and abs(gt[np.argmin(abs(gt[:,1]-3.5)),2])<.65
            nav=passed and stop<=.25 and state not in ('timeout','jump','lost','obstacle')
            ok=state==want
            runs.append(dict(case=folder.name,variant=variant,state=state,want=want,correct=int(ok),
                frames=len(t),tracked=int(tracked.sum()),duration_s=r['duration'],door=int(passed),
                stop_m=stop,nav=int(nav),slam_rmse_m=rmse,goal_x=r['goal'],truth_x=xy[-1,0],
                error_m=err,joint=int(ok and nav and (err is None or err<=.10)),
                max_interval_s=np.max(np.diff(t[:,0]))))
            for method in ['stale','nearest','orb','wheel','blend','online']:
                if method=='online':s,p=state,point
                else:s,p=replay(out,t[-1],priors.get(method),method)
                if variant=='learn':
                    priors[method]=np.array(p) if p is not None else None
                    continue
                e=np.linalg.norm(p-target) if p is not None and variant in ('same','move') else None
                comparisons.append(dict(case=folder.name,variant=variant,method=method,state=s,
                    correct=int(s==want),error_m=e,strict=int(s==want and (e is None or e<=.10))))
    audit=[]
    for folder in sorted(root.glob('c[0-9]*')):
        for v,want in zip(cases,expected):
            file=folder/v/'result.json'
            record=json.loads(file.read_text()) if file.exists() else {}
            state=record.get('status','no_baseline')
            data=next((x for x in runs if x['case']==folder.name and x['variant']==v),{})
            audit.append(dict(case=folder.name,variant=v,expected=want,actual=state,correct=int(state==want),
                executed=int(bool(record)),joint=data.get('joint',0)))
    save(root/'audit.csv',audit)
    save(root/'sessions.csv',runs);save(root/'replay.csv',comparisons)
    for m in dict.fromkeys(x['method'] for x in comparisons):
        a=[x for x in comparisons if x['method']==m]
        e=[x['error_m'] for x in a if x['error_m'] is not None and x['correct']]
        summary.append(dict(method=m,n=len(a),state_ok=sum(x['correct'] for x in a),
            strict=sum(x['strict'] for x in a),visible_count=len(e),mean_error_mm=np.mean(e)*1000 if e else None,
            **{v:sum(x['correct'] for x in a if x['variant']==v) for v in cases[1:]}))
    save(root/'comparison.csv',summary)
    stats=[]
    for m in ['stale','nearest','wheel','blend']:
        def scores(method):
            return np.array([np.mean([x['strict'] for x in comparisons if x['case']==c and x['method']==method])
                            for c in sorted(set(y['case'] for y in comparisons))])
        diff=scores(m)-scores('orb')
        signs=np.array(list(itertools.product([-1,1],repeat=len(diff))))
        stats.append(dict(method=m,reference='orb',strict_change=diff.mean(),
                          paired_signflip_p=np.mean(np.abs(signs@diff)>=abs(diff.sum())-1e-9)))
    save(root/'statistics.csv',stats)
    print((root/'comparison.csv').read_text())
if __name__=='__main__':evaluate(Path(sys.argv[1]))
