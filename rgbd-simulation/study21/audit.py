from graph import *
from scipy.stats import binomtest
def snapshot(folder,name,p,o,s):
    cloud,boxes=project_map(p,o,s)
    path=folder/(name+'.npz')
    np.savez_compressed(path,p=p,cloud=cloud,boxes=boxes)
    point(folder,name)
def point(folder,name):
    assert (folder/(name+'.npz')).exists()
    temp=folder/'NEXT';temp.write_text(name);temp.replace(folder/'HEAD')
def measure(p,m,t,box,obs,s):
    cloud,boxes=project_map(m,obs,s)
    ref,_=project_map(t,obs,s)
    dist=np.linalg.norm(cloud-ref,axis=1)
    return dict(ate=np.sqrt(np.mean(np.sum((p[:,:2]-t[:,:2])**2,axis=1))),
        dirty=np.mean(dist>.10),box=np.linalg.norm(boxes.mean(0)-box),
        worst=np.max(np.linalg.norm(boxes-box,axis=1)))
def main():
    scores=[];trace=[];alerts=[]
    dirs=sorted(Path('raw').glob('m*r*'));assert len(dirs)==12
    for d in dirs:
        e,o,l,s=extract(d);t,box=ground(d)
        assert len(e)==8 and np.isfinite(o[:,0]).sum()>=5
        z=l[4]+[.45,-.25,.12]
        tests={'clean':l[4],'large':z,'small':l[4]+[.08,0,0],
               'yaw':l[4]+[0,0,.15]}
        for f in sorted(D.glob('case*.npz')):
            a=np.load(f);tests[f.stem]=l[4]+a['pose']-a['truth']
        for label,v in tests.items():
            alarm,dist,angle=check(e[:4],o[:5],v)
            alerts.append(dict(run=d.name,label=label,alarm=int(alarm),dist=dist,angle=angle))
        folder=D/'versions'/d.name;folder.mkdir(parents=True,exist_ok=True)
        base=fit(e[:3],o[:4],{})
        snapshot(folder,'v3',base,o,s)
        for j in (4,5,6):
            bad=fit(e[:j],o[:j+1],{4:z})
            snapshot(folder,'v'+str(j),bad,o,s)
            for h in range(4,j+1):
                trace.append(dict(run=d.name,stage=j,node=h,
                    error=np.linalg.norm(bad[h,:2]-t[h,:2])))
        # Audit two observations after insertion, using only measurements up to node 4.
        flag=check(e[:4],o[:5],z)[0]
        if flag:
            point(folder,'v3')
            restored=np.load(folder/((folder/'HEAD').read_text()+'.npz'))
            assert np.array_equal(restored['p'],base)
            assert np.array_equal(restored['cloud'],project_map(base,o,s)[0])
        kept={} if flag else {4:z}
        fixed=fit(e[:6],o[:7],kept,warm=restored['p'] if flag else None)
        snapshot(folder,'v6_checked',fixed,o,s)
        for h in range(4,7):
            trace.append(dict(run=d.name,stage='checked',node=h,
                error=np.linalg.norm(fixed[h,:2]-t[h,:2])))
        kept[8]=l[8]
        poses=fit(e,o,kept,warm=fixed)
        snapshot(folder,'v8',poses,o,s)
        wrong={4:z,8:l[8]}
        for name in ['clean','plain','huber','pose_only','no_sem','no_laser','no_odo','full']:
            if name=='clean':p=fit(e,o,l)
            elif name in ['plain','huber']:
                p=fit(e,o,wrong,loss='huber' if name=='huber' else 'linear')
            elif name in ['pose_only','full']:p=poses
            else:p=fit(e,o,kept,name)
            mapped=np.vstack([bad,p[7:]]) if name=='pose_only' and flag else p
            scores.append(dict(run=d.name,method=name,**measure(p,mapped,t,box,o,s)))
    save('scores',scores);save('trace',trace);save('alerts',alerts)
    for m in dict.fromkeys(x['method'] for x in scores):
        print(m,*[round(np.mean([x[k] for x in scores if x['method']==m]),6)
                  for k in ('ate','dirty','box','worst')])
    for m in tests:print(m,sum(x['alarm'] for x in alerts if x['label']==m))
if __name__=='__main__':main()
