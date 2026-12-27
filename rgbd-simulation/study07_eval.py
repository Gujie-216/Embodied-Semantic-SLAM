"""Study07: trajectory-level paired evaluation of multi-source association."""
import sys,json,itertools
from pathlib import Path
import numpy as np
import cv2
from study06_associate import boxes,poses,gates,save
cv2.setNumThreads(1)

def odometry(f,stamps,info,event):
    ts=np.array(stamps,float)
    cmd=np.zeros(len(ts))
    for (a,v),(b,_) in zip(event['commands'],event['commands'][1:]):
        cmd+=v*np.clip(ts-a,0,b-a)
    flow=[0.]
    support=[0]
    fx=info['camera_matrix_row_major'][0]
    for k,s in enumerate(stamps):
        im=cv2.imread(str(f/'rgb'/f'{s}.png'),0)
        depth=cv2.imread(str(f/'depth'/f'{s}.png'),-1)/info['depth_units_per_m']
        if k:
            p=cv2.goodFeaturesToTrack(prev,350,.008,8)
            q,ok,_=cv2.calcOpticalFlowPyrLK(prev,im,p,None,winSize=(21,21),maxLevel=3)
            back,rev,_=cv2.calcOpticalFlowPyrLK(im,prev,q,None)
            u,v=p[:,0].T
            x,y=q[:,0].T
            z=old[np.rint(v).astype(int),np.rint(u).astype(int)]
            valid=(ok.ravel()>0)&(rev.ravel()>0)&(np.linalg.norm((back-p)[:,0],axis=1)<.6)&(abs(y-v)<1)&(z>.5)&(z<7)
            samples=((x-u)*z/fx)[valid]
            support.append(len(samples))
            flow.append(flow[-1]+(float(np.median(samples)) if len(samples)>=8 else 0.))
        prev,old=im,depth
    return cmd,np.array(flow),support

def trial(f,drift=0.,cached=False):
    event=json.loads((f/'event.json').read_text())
    info=json.loads((f/'summary.json').read_text())
    stamps=[l.split()[0] for l in (f/'associations.txt').read_text().splitlines()]
    keys=[round(float(s),6) for s in stamps]
    gt=poses(f/'groundtruth.txt')
    orb=poses(f/'orb/CameraTrajectory.txt')
    T0=gt[keys[0]]
    align=T0@np.linalg.inv(orb[keys[0]])
    initial=boxes(f,stamps[0],info)[0]
    memory=(T0@initial)[:3]
    r=np.linalg.norm(initial[:3])
    if cached:
        import csv
        with (f/'odometry.csv').open() as file:
            log=list(csv.DictReader(file))
        assert [float(row['time']) for row in log]==keys
        cmd,flow,support=[np.array([float(row[k]) for row in log]) for k in ('command_y','flow_y','features')]
    else:
        cmd,flow,support=odometry(f,stamps,info,event)
    travel=np.cumsum(np.abs(np.diff(cmd,prepend=0)))
    tracks=[]; rows=[]
    for i,t in enumerate(keys):
        T=align@orb[t] if t in orb else None
        if T is not None:
            T[1,3]+=drift*travel[i]
        truth=gt[t]
        record=dict(frame=i,time=t,command_y=cmd[i],flow_y=flow[i],features=support[i],gt_y=truth[1,3])
        if T is not None:
            record.update(orb_y=T[1,3],pose_error_mm=1000*np.linalg.norm(T[:3,3]-truth[:3,3]))
        tracks.append(record)
        if i not in event['stops'][1:]:
            continue
        stop=event['stops'].index(i)
        block=stop%2==1
        pts=boxes(f,stamps[i],info)
        target=np.array([-.35,0,.4])
        identities=[np.linalg.norm((truth@p)[:3]-target)<.10 for p in pts]
        assert any(identities)!=block and len(pts)>=1,(f,i,identities)
        rules,_,_=gates(T if T is not None else T0,T0,r)
        old=rules['adaptive']
        reference=(cmd[i]+flow[i])/2
        consistent=abs(cmd[i]-flow[i])<.04
        diff=T[1,3]-reference if T is not None else 0.
        # Bound the gate. If auxiliary estimates disagree, fall back to Study06.
        dynamic=min(.10,np.hypot(old,diff)+.005) if consistent else old
        adjusted=None if T is None else T.copy()
        if adjusted is not None and consistent:
            adjusted[1,3]-=.75*diff
        methods={'nearest':(T,np.inf),'fixed20':(T,.02),'fixed50':(T,.05),
                 'fixed100':(T,.1),'study06':(T,old),'multi_gate':(T,dynamic),
                 'multi_fused':(adjusted,dynamic),'truth':(truth,.10)}
        for method,(pose,gate) in methods.items():
            row=dict(run=f.name,stop=stop,frame=i,blocked=int(block),method=method,candidates=len(pts),
                     gate_mm=gate*1000,consistent=int(consistent),disagreement_mm=abs(diff)*1000 if T is not None else None)
            if pose is None:
                row['status']='missing'
            else:
                xyz=np.array([(pose@p)[:3] for p in pts])
                ds=np.linalg.norm(xyz-memory,axis=1)
                j=np.argmin(ds)
                err=np.linalg.norm(xyz[j]-target)
                status='reject' if ds[j]>gate else 'distractor' if not identities[j] else 'correct' if err<=.10 else 'bad_location'
                row.update(status=status,residual_mm=ds[j]*1000,error_mm=err*1000)
            rows.append(row)
    if not cached and drift==0:
        save(f/'odometry.csv',tracks)
    y=np.array([x['gt_y'] for x in tracks])
    quality=dict(run=f.name,frames=len(keys),tracked=sum(t in orb for t in keys),distance_m=np.abs(np.diff(y)).sum(),
                 command_rmse_mm=np.sqrt(np.mean((cmd-y)**2))*1000,flow_rmse_mm=np.sqrt(np.mean((flow-y)**2))*1000,
                 orb_rmse_mm=np.sqrt(np.mean([x['pose_error_mm']**2 for x in tracks if 'pose_error_mm' in x])),
                 min_features=min(support[1:]))
    return quality,rows

def evaluate(root,n=8):
    quality=[]; rows=[]
    for i in range(1,n+1):
        q,a=trial(root/f't{i}')
        quality.append(q);rows.extend(a)
    save(root/'quality.csv',quality);save(root/'decisions.csv',rows)
    summary=[]; paired=[]; stats=[]
    rng=np.random.default_rng(724)
    idx=rng.integers(0,n,(20000,n))
    for method in dict.fromkeys(r['method'] for r in rows):
        group=[r for r in rows if r['method']==method]
        success=[]; errors=[]; reject=[]
        for q in quality:
            sub=[r for r in group if r['run']==q['run']]
            hits=sum(r['status']=='correct' for r in sub[1::2])
            good=sum(r['status']=='reject' for r in sub[::2])
            both=sum(a['status']=='reject' and b['status']=='correct' for a,b in zip(sub[::2],sub[1::2]))
            err=[r['error_mm'] for r in sub[1::2] if r['status']=='correct']
            success.append(both/3); errors.extend(err);reject.append(good)
            paired.append(dict(run=q['run'],method=method,rejected=good,correct=hits,both=both))
        vals=np.array(success)
        lo,hi=np.percentile(vals[idx].mean(axis=1),[2.5,97.5])
        summary.append(dict(method=method,rejected=sum(reject),correct=sum(r['status']=='correct' for r in group),
            missing=sum(r['status']=='missing' for r in group),joint=round(sum(vals)*3),total=3*n,
            joint_rate=vals.mean(),lo=lo,hi=hi,accepted_error_mm=np.mean(errors) if errors else None))
    for baseline in ('fixed50','fixed100','study06','multi_gate'):
        def sample(m):return np.array([x['both']/3 for x in paired if x['method']==m])
        diff=sample('multi_fused')-sample(baseline)
        lo,hi=np.percentile(diff[idx].mean(axis=1),[2.5,97.5])
        signs=np.array(list(itertools.product([-1,1],repeat=n)))
        p=np.mean(np.abs(signs@diff)>=abs(diff.sum())-1e-10)
        stats.append(dict(baseline=baseline,joint_change=diff.mean(),lo=lo,hi=hi,paired_p=p))
    save(root/'summary.csv',summary);save(root/'paired.csv',paired);save(root/'statistics.csv',stats)
    print((root/'summary.csv').read_text())

if __name__=='__main__':
    evaluate(Path(sys.argv[1]))
