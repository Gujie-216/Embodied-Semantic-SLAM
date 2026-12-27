from evaluate import *
from study08_vision import rot
checks=[];adaptive=[]
for d in sorted(Path('data').glob('m*r*/1')):
    a=load(d,'online')
    poses=np.array(a['pose'])
    scans=[np.load(d/str(j)/'scan.npy')@rot(p[2]).T+p[:2]
           for j,p in enumerate(poses)]
    gt=load(d,'truth')
    old=np.load(d.parent/'0/map.npz')['cloud']+gt['offset']
    for kind,indices in [('clean',[]),('first',[0]),('second',[1]),
                          ('third',[2]),('all',[0,1,2])]:
        s=[x+[.3 if j in indices else 0.,0.] for j,x in enumerate(scans)]
        basic=select(old,s)[0]
        # Reject inconsistent scans by pairwise, symmetric agreement.
        score=np.array([[max(change(x,y),change(y,x)) for y in s[:3]]
                        for x in s[:3]])
        good=np.where((score<.04).sum(axis=1)>=2)[0]
        voted=old
        if len(good)>=2:
            candidate=np.vstack([s[h] for h in good])
            if np.median([change(old,s[h]) for h in good])>.032:voted=candidate
        for policy,cloud in [('single',basic),('vote',voted)]:
            loss=np.mean([change(cloud,x) for x in scans[3:]])
            ghost=change(scans[2],cloud)
            checks.append(dict(run=d.parent.name,kind=kind,policy=policy,
                    mismatch=loss,reverse=ghost,ok=int(max(loss,ghost)<.05)))
    true=np.array([8.125,gt['y']])
    detections=[project(cv2.imread(str(d/str(j)/'final.png')),
                        np.load(d/str(j)/'depth.npy'))[1] for j in range(5)]
    for burst in [0,1,2,3]:
        for mode in ['one','two','three','adaptive']:
            state=np.array(a['prior']);n=bad=wrong=0
            for j,(scan,x) in enumerate(zip(scans,detections)):
                if j<burst:x=x+[0,.42]
                support=np.sum(np.linalg.norm(scan-x,axis=1)<.13)>=3
                k={'one':1,'two':2,'three':3,'adaptive':2 if support else 3}[mode]
                if np.linalg.norm(state-x)<.12:n=0
                else:
                    n=n+1 if n and np.linalg.norm(last-x)<.1 else 1
                    last=x
                    if n>=k:
                        state=x;n=0;bad+=int(np.linalg.norm(state-true)>.12)
                wrong+=int(np.linalg.norm(state-true)>.12)
            adaptive.append(dict(run=d.parent.name,burst=burst,mode=mode,
                                  bad=bad,wrong=wrong))
save('repair',checks);save('adaptive',adaptive)
for kind in ['clean','first','second','third','all']:
    print(kind,[sum(x['ok'] for x in checks if x['policy']==p and x['kind']==kind)
                for p in ['single','vote']])
for m in ['one','two','three','adaptive']:
    print(m,[[sum(x[k] for x in adaptive if x['mode']==m and x['burst']==b)
              for k in ['bad','wrong']] for b in range(4)])
