"""Online study. The policy receives a filtered depth image, no scenario labels."""
from pathlib import Path
import json,sys
import numpy as np
from robot import simulator,capture,Stop
from belief import room,track,measure,update,choose,opposite,wrap,rot
from task import advance
from crosscheck import votes,consistent
from depth import classify,aim,decide
from world import layout
from camera import corrupt
from base import detect

def mission(b,model,M,ref,policy,D,observe):
    q=.5;pred=np.zeros(3);old=pred.copy();history=[];visited=[];budget=2.85
    def read_pose(label):
        nonlocal pred,old
        X=b.scan('scan_'+label)
        pred=advance(pred,old,b.pose);old=b.pose.copy()
        e=dict(label=label,od=old.tolist(),time=b.enc[-1][0])
        D['scans'].append(e)
        pred=track(X,pred,model['width'])
        if pred is None:raise Stop('unobservable')
        e['p']=pred.tolist()
        return X,e
    for j in range(6):
        X,e=read_pose('v'+str(j))
        m=measure(X,pred,model,{},M)
        q=update(q,m)
        history.append(votes(X,pred,M))
        e.update(q=q,door=m,posts=history[-1])
        if max(q,1-q)>=.97:break
        if j==5:raise Stop('limit')
        visited.append(pred[:2])
        a=choose(X,pred,q,model,'active',visited,budget)
        if a is None:raise Stop('no_gain_or_path')
        e['action']=a;budget-=a['length']
        b.step(wrap(a['yaw']-pred[2]),a['length'],'guard'+str(j))
    low=consistent(history)
    D.update(door=int(q<.5),low=low,before=b.enc[-1][0])
    if low is None:raise Stop('posts_unknown')
    upper={}
    looks={'legacy':[],'front':['front'],'dual':['front','rear'],
           'once':['front','rear']}[policy]
    for look in looks:
        last=None
        for attempt in range(1 if policy=='once' else 2):
            label=look+str(attempt)
            if look=='rear' or attempt:
                yaw=aim(pred,look,ref,last)
                b.step(wrap(yaw-pred[2]),0.,'turn_'+label)
                _,e=read_pose(label);e['aim']=yaw
            last=observe(label)
            f=classify(last,pred,look,ref)
            b.events[-1].update(feature=f,p=pred.tolist(),look=look)
            if f['vote'] is not None:break
        upper[look]=f['vote']
        if upper[look] is None:break
    branch,why=decide(policy,low,upper)
    D.update(upper=upper,branch=branch,decision=why)
    if branch is None:raise Stop(why)
    best=opposite(pred) if branch else pred
    D.update(pos=best.tolist(),idx=len(b.truth)-1,at=b.enc[-1][0])
    return best

def navigate(b,pose,goal,model,D):
    # As in Study32, goal coordinates are used only after acceptance.
    points=[[5.25,0.],[3.65,0.],goal] if pose[0]>5 else [goal]
    for k,point in enumerate(points):
        v=rot(pose[2]).T@(point-pose[:2])
        old=b.pose.copy()
        offset=1.10 if k==len(points)-1 else 0.
        b.step(np.arctan2(v[1],v[0]),max(0,np.linalg.norm(v)-offset),'route'+str(k))
        if offset==0:
            pred=advance(pose,old,b.pose)
            X=b.scan('aisle'+str(k))
            fresh=track(X,opposite(pred),model['width'])
            if fresh is None:raise Stop('aisle_uncertain')
            pose=opposite(fresh)
            D.setdefault('waypoints',[]).append(pose.tolist())
    mm=capture(b,'arrival')
    import cv2
    image=cv2.imread(str(b.out/'arrival.png'))
    D['seen']=list(detect(image,np.where(mm>0,mm*.001,np.nan)))
    D['reason']='arrived'

def run(i,fault,policy,root,refs='refs'):
    d=Path(root)/str(i)/fault/policy
    model=room(i%12,'active')
    M=json.loads(Path(f'maps/{i%12}.json').read_text())['landmarks']
    goal=M.pop('tall')
    ref=json.loads((Path(refs)/str(layout(i))/'reference.json').read_text())
    with simulator(d,i,fault) as (b,scene):
        D=dict(seed=i,case=fault,policy=policy,scene=scene,scans=[],
               events=b.events,checks=b.checks,start=[len(b.truth)-1,b.enc[-1][0]])
        def observe(label):
            mm=capture(b,label)
            return corrupt(mm,i,len(b.events),fault)
        try:
            pose=mission(b,model,M,ref,policy,D,observe)
            navigate(b,pose,goal,model,D)
        except Stop as ex:
            b.send();D['reason']=str(ex);b.pause(.30)
        except RuntimeError as ex:
            if str(ex)!='motion timeout':raise
            b.send();D['reason']='timeout';b.pause(.30)
        D['end']=[len(b.truth)-1,b.enc[-1][0]]
        np.savetxt(d/'truth.csv',b.truth,delimiter=',',fmt='%.7f')
        (d/'run.json').write_text(json.dumps(D))
        print(i,fault,policy,D.get('low'),D.get('upper'),D['reason'],flush=True)

if __name__=='__main__':run(int(sys.argv[1]),*sys.argv[2:])
