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
    if out.name=='mirror':
        for name in ('car','short','tall','green','blue','barrier'):
            node=w.find(f"model[@name='{name}']/pose")
            pose=list(map(float,node.text.split()))
            pose[0]=10-pose[0];pose[1]*=-1;pose[5]+=np.pi
            node.text=' '.join(map(str,pose))
        goal=[10-goal[0],-goal[1]]
        obstacle=[10-obstacle[0],-obstacle[1]]
        assert float(w.find("model[@name='car']/pose").text.split()[0])>9
    if out.name=="corridor":
        for s in (-1,1):w.find(f"model[@name='wall{s}']/pose").text=f"5 {s*2.60} 1.5 0 0 0"
    if out.name in ('screen','still'):
        from study08_world import box
        w.append(ET.fromstring(box('panel',3.85,(-1)**i*.72,1.05,'.05 .54 1.10')))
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
from hypotheses import candidates,decide,action,clip,keys
def navigate(b,M,mode,D):
    fov=120 if mode in ['narrow','lost','mirror'] else 180
    D['fov']=fov
    for j in range(4):
        obs=snap(b,'look'+str(j))
        obs={k:v for k,v in obs.items() if k in keys}
        if mode in ('active','passive','fixed','corridor','narrow') and j==0:
            obs=dict(list(obs.items())[:1])
        if mode in ('lost','mirror'):obs={}
        if mode=='bias':
            obs={k:(np.array(v)+rot(-b.pose[2])@[.6,.45]).tolist() for k,v in obs.items()}
        X=clip(b.cloud('scan'+str(j)),fov)
        C=candidates(X,obs,M,2.55 if mode=='corridor' else 3.35)
        b.events[-1].update(used=obs,C=C)
        if decide(C,obs):break
        if mode in ('passive','still') or j==3:
            D['refused']=1;return
        turn=[.48,-.96,.69][j] if mode=='fixed' else action(C,b.pose[2],M)
        b.events[-1]['turn']=turn;b.move(turn=turn)
    x,y,a=C[0]['p'];t=np.array([x,y]);R=rot(a)
    D.update(pos=[x,y],yaw=a,idx=len(b.truth)-1)
    g=R.T@(M['tall']-t)
    c=lidar.obstacle(X,t,R)
    if c is None:
        D['no_obstacle_fit']=1;return
    p=plan(g,c)
    if p is not None:
        D['via']=p.tolist()
        a=b.pose[2];aim(b,p,0)
        g=rot(a-b.pose[2])@(g-p)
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
        try:navigate(b,M,mode,result)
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
