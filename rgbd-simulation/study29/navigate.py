from base import *
from itertools import combinations

def setup(out,i):
    goal=build(out,i,'restart')
    tree=ET.parse(out/'scene.world');w=tree.find('world')
    x,y,a=np.random.default_rng(2900+i).uniform([-.45,-.65,-.7],[.42,.65,.7])
    w.find("model[@name='car']/pose").text=f'{x} {y} .201 0 0 {a}'
    obstacle=[1.53+.09*(i%3),(-1)**i*(.76+.1*(i%3))]
    geom='<cylinder><radius>.22</radius><length>.4</length></cylinder>'
    w.append(ET.fromstring(f'<model name="barrier"><static>true</static><pose>{obstacle[0]} {obstacle[1]} .2 0 0 0</pose><link name="base">{shape(geom,".6 .5 .4")}</link></model>'))
    tree.write(out/'scene.world')
    return goal,obstacle
from geometry import fit
def locate(b,M,mode):
    if mode=='origin':return np.zeros(2),np.eye(2)
    persistent=mode=='persistent'
    verify=mode in ['consensus','persistent','repeat']
    fault=mode in ['fault','unchecked','common','consensus']
    previous=None
    for j,yaw in enumerate([0,.48,-.48,.21,-.21,.72,-.72,0]):
        if j:b.move(turn=yaw-b.pose[2])
        obs=snap(b,'look'+str(j))
        trial={k:list(v) for k,v in obs.items()}
        if fit(trial,M) is None:continue
        if fault or persistent:
            # Displace one landmark along the measured baseline, only once.
            k,l=[k for k in ('green','blue','short') if k in trial][:2]
            delta=np.subtract(trial[k],trial[l])
            trial[k]=(trial[k]+1.1*delta/np.linalg.norm(delta)).tolist()
            if mode in ['common','consensus','persistent']:
                bias=rot(-b.pose[2])@np.array([.6,.45]) if persistent else np.array([.6,.45])
                trial={key:(np.array(v)+bias).tolist() for key,v in obs.items()}
            b.events[-1]['injected']=trial;fault=False
        t,R,err=fit(trial,M)
        b.events[-1]['residual']=float(err)
        if verify and err<.10:
            if previous is None or np.linalg.norm(t-previous)>.18:
                previous=t;continue
        if mode=='unchecked' or err<.10:return t,R
    return None
def clearance(a,b,c):
    v=b-a
    return np.linalg.norm(a+v*np.clip((c-a)@v/(v@v),0,1)-c)
def plan(g,c):
    o=np.zeros(2);u=g/np.linalg.norm(g);n=np.array([-u[1],u[0]])
    if clearance(o,g,c)>.77:return None
    choices=[]
    for s in [-1,1]:
        for r in [.94,1.12,1.30]:
            p=c+s*r*n
            if min(clearance(o,p,c),clearance(p,g,c))>.75:
                choices.append((np.linalg.norm(p)+np.linalg.norm(g-p),p))
    if not choices:raise RuntimeError('no waypoint')
    return min(choices,key=lambda x:x[0])[1]
def navigate(b,M,obstacle,mode):
    pose=locate(b,M,mode)
    if pose is None:return {}
    t,R=pose;g=R.T@(M['tall']-t);c=R.T@(obstacle-t)
    p=plan(g,c)
    info=dict(estimate=t.tolist(),yaw=np.arctan2(R[1,0],R[0,0]),idx=len(b.truth)-1,
              waypoint=None if p is None else p.tolist())
    if p is not None:
        a=b.pose[2];aim(b,p,0)
        g=rot(a-b.pose[2])@(g-p)
    aim(b,g,1.1)
    obs=snap(b,'arrival')
    if 'tall' in obs:
        v=obs['tall']
        b.move(turn=np.arctan2(v[1],v[0]))
        b.move(dist=np.clip(np.linalg.norm(v)-1.1,-.4,.4))
        snap(b,'final')
    return info
def run(i,mode,root):
    out=Path(root)/str(i)/mode;out.mkdir(parents=True)
    goal,obs=setup(out,i)
    M=json.loads(Path(f'maps/{i}.json').read_text())['landmarks']
    rclpy.init();b=Car(out);b.smooth=False;b.events=[]
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=open(out/'server.log','w'),stderr=subprocess.STDOUT)
    try:
        b.wait(lambda:b.enc and b.frame and b.truth and b.pub.get_subscription_count())
        b.pause(.6);start=[len(b.truth)-1,b.enc[-1][0]]
        try:result=navigate(b,M,obs,mode)
        except RuntimeError as ex:
            if str(ex)!="motion timeout":raise
            b.send();snap(b,"timeout");result={"timeout":True}
        (out/'run.json').write_text(json.dumps(dict(goal=goal,obstacle=obs,start=start,events=b.events,**result)))
    finally:
        b.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=4)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        np.savetxt(out/'truth.csv',b.truth,delimiter=',',fmt='%.7f')
        b.destroy_node();rclpy.shutdown()
if __name__=='__main__':run(int(sys.argv[1]),*sys.argv[2:])
