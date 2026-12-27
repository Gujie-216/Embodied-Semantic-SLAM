"""Offline, fixed scoring rules. One row per physical run, one per search attempt."""
import numpy as np
import sys,json,csv,re,math
from pathlib import Path
def save(path,rows):
    with path.open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
def load(f):return json.loads(f.read_text())
def inspect_log(f):
    text=f.read_text(errors='replace')
    m=re.search(r'PRIOR (\d+) (\d+) (\d+)',text)
    frames=re.findall(r'TRACK (\S+) (\d+) (\d+) (\d+) (\d+)',text)
    assert m
    ok=bool(frames and 'Relocalized!!' in text and all(t[2]==m[1] for t in frames))
    return ok,frames,int(m[2]),int(m[3])
def assess(folder):
    r=load(folder/'result.json')
    info=r['info'];layout=info['layout'];changed=int(info['changed'])
    gt=np.loadtxt(folder/'truth.csv',delimiter=',')
    def truth(t):
        return np.array([np.interp(t,gt[:,0],v) for v in [gt[:,1],gt[:,2],np.unwrap(gt[:,3])]])
    base=dict(scene=layout,changed=changed,yaw=info['yaw'],event=info['variant'])
    attempts=[]
    for a in r['attempts']:
        ok,frames,kf,mp=inspect_log(folder/f"try{a['i']}"/'orb.log')
        p=a['pose'];actual=truth(a['time'])
        match=bool(ok and p and p[0]==2)
        assert match==a['found']
        err=np.linalg.norm(actual[:2]-p[1:3])*1000 if match else None
        deg=abs(math.degrees(math.remainder(actual[2]-p[3],math.tau))) if match else None
        attempts.append(dict(**base,step=a['i'],time=a['time'],heading=math.degrees(actual[2]),
             matches=int(frames[0][3]) if frames else 0,kf=kf,points=mp,accepted=int(match),
             position_mm=err,yaw_error_deg=deg,passed=int(match and err<=150 and deg<=5)))
    first=attempts[0];last=attempts[-1]
    locked=last['passed']
    tfile=folder/'trajectory.csv'
    t=np.loadtxt(tfile,delimiter=',',ndmin=2) if tfile.stat().st_size else np.empty((0,9))
    navlog=folder/'orb.log'
    old=inspect_log(navlog)[0] if navlog.exists() else False
    post=bool(len(t) and old and t[0,1]==2)
    if post:
        p=truth(t[0,0])
        post=bool(np.linalg.norm(p[:2]-t[0,2:4])<=.15 and abs(math.remainder(p[2]-t[0,4],math.tau))<=math.radians(5))
    goal=r['prior'][0]-3.55
    end=truth(t[-1,0]) if len(t) else gt[-1,1:4]
    stop=np.linalg.norm(end[:2]-[goal,0])
    gates=[(info['gate'],info['width'])]
    if layout==2:gates.append((5.65,2.32))
    passed=all(gt[:,1].max()>x+.22 and abs(gt[np.argmin(abs(gt[:,1]-x)),2])<w/2-.25 for x,w in gates)
    nav=bool(locked and post and passed and stop<=.25 and r.get('votes'))
    expected=dict(same='same',move='moved',hidden='occluded',absent='clear')[info['variant']]
    state=r['status']==expected
    visible=expected in ('same','moved')
    e=1000*np.linalg.norm(np.array(r['point'])-[info['x'],info['y']]) if visible and r.get('point') else None
    joint=nav and state and (not visible or (e is not None and e<=100))
    return dict(**base,first=first['passed'],locked=locked,turns=last['step'],reacquired=int(post),
        doors=int(passed),nav=int(nav),result=r['status'],state_ok=int(state),object_mm=e,
        joint=int(joint),init_mm=last['position_mm'],stop_mm=1000*stop,seconds=r['total'],
        search_span=last['time']-first['time'],frames=len(t),tracked=int(np.sum(t[:,1]==2)),
        path_m=np.linalg.norm(np.diff(gt[:,1:3],axis=0),axis=1).sum()),attempts

def evaluate(root):
    runs=[];attempts=[]
    for f in sorted(root.glob('m*/v*/result.json')):
        r,a=assess(f.parent);runs.append(r);attempts.extend(a)
    assert len(runs)==24 and len({(r['scene'],r['yaw'],r['changed']) for r in runs})==24
    save(root/'sessions.csv',runs);save(root/'attempts.csv',attempts)
    summary=[]
    for key in ['all','scene','changed','yaw','event']:
        for v in sorted({r.get(key,'all') for r in runs}):
            s=[r for r in runs if r.get(key,'all')==v]
            d=dict(group=key,value=v,n=len(s))
            for k in ['first','locked','reacquired','doors','nav','state_ok','joint']:
                d[k]=sum(r[k] for r in s)
            d.update(recovered=sum(not r['first'] and r['locked'] for r in s),
                     after_recovery=sum(not r['first'] and r['joint'] for r in s),
                     seconds=np.mean([r['seconds'] for r in s]),turns=np.mean([r['turns'] for r in s]))
            summary.append(d)
    save(root/'summary.csv',summary)
    paired=[]
    for i in range(3):
        for yaw in [0,45,90,180]:
            x,y=sorted([r for r in runs if r['scene']==i and r['yaw']==yaw],key=lambda r:r['changed'])
            assert x['event']==y['event']
            paired.append(dict(scene=i,yaw=yaw,event=x['event'],initial_diff=y['first']-x['first'],
              turn_diff=y['turns']-x['turns'],joint_diff=y['joint']-x['joint'],time_diff=y['seconds']-x['seconds']))
    save(root/'paired.csv',paired)
    budget=[]
    for k in range(5):
        budget.append(dict(max_turns=k,localized=sum(r['locked'] and r['turns']<=k for r in runs),
            completed=sum(r['joint'] and r['turns']<=k for r in runs)))
    save(root/'budget.csv',budget)
    print((root/'summary.csv').read_text())
if __name__=='__main__':evaluate(Path(sys.argv[1]))
