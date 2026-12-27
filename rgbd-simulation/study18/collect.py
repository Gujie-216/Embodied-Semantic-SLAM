import study17_sim as sim
from study17_sim import *
from study17_geo import align
from pathlib import Path
from extract import observe
from memory import run
i,r=map(int,sys.argv[1:3])
policy=sys.argv[3] if len(sys.argv)>3 else 'raw'
os.environ.update(ROS_DOMAIN_ID=str(81+i+3*(r%2)),ROS_LOCALHOST_ONLY='1')
out=Path(f'{policy}/m{i}r{r}')
ref=np.load(f'runs/study17/ref/m{i}/cloud.npy')
original=sim.scene
def world(*args):
    info=original(*args)
    path=out/'scene.world'
    tree=ET.parse(path)
    for name,size,color in [('yellow','.05 .38 2','.96 .96 .01'),
                            ('blind','.12 .95 2','.35 .32 .33')]:
        tree.find('world').append(ET.fromstring(box(name,8,9,1,size,color)))
    tree.write(path)
    return info
sim.scene=world
x=5.04+.04*r
y=[-.05,.04,-.02,.06][r]
with launch(out,i,x,y,False) as (b,info):
    cl=b.create_client(SetEntityState,'/gazebo/set_entity_state')
    assert cl.wait_for_service(timeout_sec=8)
    def place(name,x,y):
        req=SetEntityState.Request()
        e=req.state;e.name=name;e.reference_frame='world'
        e.pose.position.x=x;e.pose.position.y=float(y);e.pose.position.z=1.
        e.pose.orientation.w=1.
        f=cl.call_async(req);b.wait(f.done)
        assert f.result().success
    events=[('base',2.45,9,9),('cover',2.45,1.87,9),
            ('clear',2.45,9,9),('move',1.96,9,9),
            ('remove',9,9,9),('add',9,9,1.25),('return',2.45,9,1.25)]
    log=[];obs=[]
    old=json.loads(Path(f'runs/study17/ref/m{i}/memory.json').read_text())['1']
    for k,(event,g,o,a) in enumerate(events):
        place('post1',7.9,g);place('blind',7.2,o);place('yellow',7.9,a)
        b.pause(.55)
        _,_,scan,h,t=b.snap17(f'{k}_watch')
        pose,q=align(scan,ref,i,[5.1,0,h])
        pts=scan@rot(pose[2]).T+pose[:2]
        region=pts[(abs(pts[:,0]-7.875)<.09)&(pts[:,1]>.8),1]
        signature=set(np.round(region/.24).astype(int))
        if not k:previous=set(range(9,12))
        trigger=len(signature^previous)>=2 or abs(h)>.2
        previous=signature
        if policy=='reset':trigger=True
        if trigger and abs(h)<.2:b.spin(.58)
        for j in range(4):
            rgb,z,s,h,t=b.snap17(f'{k}_{j}')
            log.append([event,g,a,bool(trigger),h,t,*b.truth[-1][1:]])
            if policy!='raw':
                o=observe(out/f'{k}_{j}',ref,i)
                o['prior']=(np.array([x,y])+b.pose[:2]).tolist()
                obs.append(o)
                state,act=list(run(obs,old,3,True,True))[-1]
                tmp=out/'new.tmp'
                tmp.write_text(json.dumps(dict(state=state,act=act,frame=len(obs))))
                tmp.replace(out/'map.json')
                with (out/'history.jsonl').open('a') as f:
                    print((out/'map.json').read_text(),file=f)
        print(out,event,signature,trigger,h,flush=True)
        if policy=='reset':b.spin(0.)
    (out/'events.json').write_text(json.dumps(log))
