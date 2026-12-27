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
    tree.find(".//model[@name='car']/link[@name='base']").append(ET.fromstring("""
    <sensor name="laser17" type="ray"><pose>0 0 .105 0 0 0</pose>
    <always_on>true</always_on><update_rate>10</update_rate>
    <ray><scan><horizontal><samples>720</samples><resolution>1</resolution>
    <min_angle>-3.14159265</min_angle><max_angle>3.14159265</max_angle>
    </horizontal></scan><range><min>.12</min><max>15</max><resolution>.005</resolution></range>
    <noise><type>gaussian</type><mean>0</mean><stddev>.005</stddev></noise></ray>
    <plugin name="laser17_ros" filename="libgazebo_ros_ray_sensor.so">
    <ros><remapping>~/out:=/scan17</remapping></ros>
    <output_type>sensor_msgs/LaserScan</output_type><frame_name>base</frame_name>
    </plugin></sensor>"""))
    tree.write(out/'scene.world')
    return goal,obstacle
from geometry import fit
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
from sensor_msgs.msg import LaserScan
import lidar
class Bot(Car):
    def laser(self,msg):
        a=msg.angle_min+msg.angle_increment*np.arange(len(msg.ranges))
        r=np.array(msg.ranges);ok=np.isfinite(r)
        self.scan=np.c_[r*np.cos(a),r*np.sin(a)][ok]
        self.ts=stamp_ns(msg.header)*1e-9
    def cloud(self,label):
        t=self.enc[-1][0];self.wait(lambda:self.ts>t+.1)
        X=self.scan.copy();np.save(self.out/(label+'.npy'),X)
        return X
def locate(b,M,mode,D):
    for j,yaw in enumerate([0,.48,-.48,.21,-.21,.72,-.72,0]):
        if j:b.move(turn=yaw-b.pose[2])
        obs=snap(b,'look'+str(j))
        trial=obs
        if mode!='clean':
            bias=rot(-b.pose[2])@np.array([.60,.45])
            trial={k:(v+bias).tolist() for k,v in obs.items()}
        V=fit(trial,M)
        if mode!='laser' and (V is None or V[2]>.10):continue
        X=b.cloud('start');L=lidar.walls(X)
        if mode=='visual':
            D.update(idx=len(b.truth)-1,vision=V[0].tolist())
            return V[0],V[1],X
        if L is None:continue
        p,H,s=L
        D.update(laser=p.tolist(),support=s,idx=len(b.truth)-1)
        if mode=='laser':return p,H,X
        t,R,_=V;gap=float(np.linalg.norm(t-p))
        D.update(vision=t.tolist(),gap=gap)
        if mode=='blend':return (t+p)/2,H,X
        if gap>.18:
            D['reject']=1
            # Reobserve from a different heading before accepting laser recovery.
            b.move(turn=.32)
            X=b.cloud('retry');L=lidar.walls(X)
            if L is None or np.linalg.norm(L[0]-p)>.10:return None
            D.update(recovered=1,idx=len(b.truth)-1)
            return L[0],L[1],X
        return .2*t+.8*p,H,X
def navigate(b,M,mode,D,change):
    pose=locate(b,M,mode,D)
    if pose is None:return
    t,R,X=pose
    D.update(pos=t.tolist(),yaw=np.arctan2(R[1,0],R[0,0]))
    g=R.T@(M['tall']-t)
    # The vision baseline also uses laser ranges for local obstacle avoidance.
    c=lidar.obstacle(X,t,R)
    if c is None:return
    D['center']=(R@c+t).tolist()
    p=plan(g,c)
    if p is not None:
        D['via']=p.tolist()
        a=b.pose[2];aim(b,p,0)
        g=rot(a-b.pose[2])@(g-p)
        if mode in ('moved','halt'):
            change()
        if mode not in ('visual','frozen'):
            X=b.cloud('waypoint');L=lidar.walls(X)
            if L is None:return
            g=L[1].T@(M['tall']-L[0])
            D['replan']=1
            c=lidar.obstacle(X,L[0],L[1])
            if c is not None and clearance(np.zeros(2),g,c)<.59:
                D['blocked']=1
                if mode!='moved':return
                n=np.array([-g[1],g[0]])/np.linalg.norm(g)
                candidates=[c+s*n*.94 for s in (-1,1)]
                # Route toward room centre, away from outer wall.
                q=min(candidates,key=lambda v:abs((L[0]+L[1]@v)[1]))
                if min(clearance(np.zeros(2),q,c),clearance(q,g,c))<.48:return
                D['detour']=q.tolist()
                aim(b,q,0)
                X=b.cloud('second');L=lidar.walls(X)
                if L is None:return
                g=L[1].T@(M['tall']-L[0])
    aim(b,g,1.10)
    obs=snap(b,'arrival')
    if 'tall' in obs:
        v=obs['tall']
        b.move(turn=np.arctan2(v[1],v[0]))
        b.move(dist=np.clip(np.linalg.norm(v)-1.1,-.4,.4))
        snap(b,'final')
def run(i,mode,root):
    out=Path(root)/str(i)/mode;out.mkdir(parents=True)
    goal,obs=setup(out,i)
    M=json.loads(Path(f'maps/{i}.json').read_text())['landmarks']
    rclpy.init();b=Bot(out);b.ts=0;b.create_subscription(LaserScan,"/scan17",b.laser,qos);b.smooth=False;b.events=[]
    env=gazebo_environment(out)
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=env,stdout=open(out/'server.log','w'),stderr=subprocess.STDOUT)
    try:
        b.wait(lambda:b.ts and b.enc and b.frame and b.truth and b.pub.get_subscription_count())
        b.pause(.6);start=[len(b.truth)-1,b.enc[-1][0]]
        result={}
        def change():
            # Test harness places a barrier on the remaining path. No coordinates returned.
            p=np.array(b.truth[-1][1:3]);v=goal-p
            x,y=p+.80*v/np.linalg.norm(v)
            cmd=['gz','model','-m','barrier']
            subprocess.run(cmd+['-x',str(x),'-y',str(y),'-z','.2'],env=env,timeout=25,check=True)
            b.pause(.6)
            actual=subprocess.check_output(cmd+['-p'],env=env,timeout=25).decode()
            assert np.linalg.norm(np.fromstring(actual,sep=' ')[:2]-[x,y])<.01
            (out/'change.json').write_text(json.dumps([x,y]))
        try:navigate(b,M,mode,result,change)
        except RuntimeError as ex:
            if str(ex)!="motion timeout":raise
            b.send();snap(b,"timeout");result["timeout"]=1
        if b.events[-1]["label"].startswith("look"):snap(b,"stopped")
        (out/'run.json').write_text(json.dumps(dict(goal=goal,obstacle=obs,start=start,events=b.events,**result)))
    finally:
        b.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=4)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        np.savetxt(out/'truth.csv',b.truth,delimiter=',',fmt='%.7f')
        b.destroy_node();rclpy.shutdown()
if __name__=='__main__':run(int(sys.argv[1]),*sys.argv[2:])
