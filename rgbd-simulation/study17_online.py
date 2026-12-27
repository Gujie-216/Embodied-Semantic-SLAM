from study17_sim import *
from study17_geo import align,target,alert
from study17_geo import yaw_search
from study17_probe import probe
from study16_model import Filter
from study16_imu import integrate
from concurrent.futures import ThreadPoolExecutor
i,cond,side,rep,domain=map(int,sys.argv[1:])
os.environ.update(ROS_DOMAIN_ID=str(domain),ROS_LOCALHOST_ONLY='1')
fault=cond%2;dynamic=cond//2
tag=f'm{i}_c{cond}_s{side}_r{rep}'
refine=os.getenv('S17_REFINE')=='1'
if refine:tag='yaw_'+tag
out=R/'trials'/tag;ref=R/'ref'/f'm{i}'
pts=np.load(ref/'cloud.npy')
mem=json.loads((ref/'memory.json').read_text())
model=Filter(i)
def vision(key):
    rgb,z,scan,h,t=b.snap17(key)
    w=np.array(min(b.enc,key=lambda row:abs(row[0]-t))[3:])
    task=pool.submit(probe,Path('runs/study11'),i,i,tag+'/'+key)
    while not task.done():rclpy.spin_once(b,timeout_sec=.05)
    task.result()
    a=json.loads((R/'log'/tag/key/str(i)/'result.json').read_text())
    return rgb,z,scan,t,w,a
def inertial(start,t):
    u=np.array(b.imu)
    mask=(u[:,0]>start-.35)&(u[:,0]<t+.2)
    q=u[mask].copy()
    # Header stamps are zero. Estimate this run's actual sample cadence.
    scale,offset=np.polyfit(np.arange(len(q)),q[:,0]+.01,1)
    q[:,0]=np.arange(len(q))*scale+offset
    inc,n,gap,drift=integrate(q,start,t)
    return dict(inc=inc.tolist(),hz=1/scale,drift=drift)
with launch(out,i,4.34+.06*rep,.09*side,bool(dynamic)) as (b,info),ThreadPoolExecutor(1) as pool:
    rgb,z,scan,t,w,a=vision('start')
    first=model.update(a['pose'],a['inliers'],w,None,detect(rgb,z))
    assert first['memory'] is not None
    before=info.copy()
    if dynamic:b.move_box(info)
    b.pause(.45);start=b.enc[-1][0]
    b.send(.5,0.);b.pause(1.35);b.send();b.pause(1.3)
    rgb,z,scan,t,w,a=vision('query')
    imu=inertial(start,t)
    # Apply one map-frame translation to the common prior and aligned visual pose.
    shift=np.array([.18*side,.35*side])*fault
    model.x[:2]+=shift
    p=a['pose']
    if p is not None:
        off=complex(*shift)/model.base.k
        p=[p[0]+off.real,p[1]+off.imag,p[2]]
    base=model.update(p,a['inliers'],w,imu,detect(rgb,z))
    prior=np.array(base['pose'])
    g,quality=align(scan,pts,i,prior)
    alarm=alert(prior,g,quality)
    candidate=target(prior,rgb,z)
    memory=base['memory'];rollback=None;verified=False;attempts=[]
    fixed_pose=prior.copy();stamp=t
    def register(cloud,h):
        if refine:return yaw_search(cloud,pts,i,[*g[:2],h])
        return align(cloud,pts,i,[*g[:2],h],search=False)
    if alarm:
        rollback=first['memory'];memory=rollback
        for sign in [1,-1]:
            goal=mem[str(sign)]-g[:2]
            b.spin(np.arctan2(goal[1],goal[0]))
            im,depth,cloud,h,ts=b.snap17(str(sign))
            x,ratio=register(cloud,h)
            local=landmark(im,depth,sign)
            err=None if local is None else float(np.linalg.norm(x[:2]+rot(x[2])@local-mem[str(sign)]))
            attempts.append(dict(sign=sign,error=err,ratio=ratio,pose=x.tolist()))
            if err is not None and err<.12 and ratio>.42:
                verified=True;break
        b.spin(0.)
        im,depth,cloud,h,stamp=b.snap17('return')
        pose,ratio=register(cloud,h)
        if verified and ratio>.42:
            fixed_pose=pose
            point=target(pose,im,depth)
            if point is not None:memory=point
    data=dict(tag=tag,i=i,cond=cond,side=side,rep=rep,first=first,base=base,imu=imu,
        start=start,stamp=stamp,shift=shift.tolist(),truth0=before,truth1=info,
        geometry=g.tolist(),quality=quality,alarm=alarm,candidate=candidate,rollback=rollback,
        attempts=attempts,verified=verified,pose=fixed_pose.tolist(),memory=memory)
    (out/'result.json').write_text(json.dumps(data,indent=2))
    print(tag,'DONE',base['state'],prior,g,quality,alarm,attempts,memory,flush=True)
