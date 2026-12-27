from car import *
from study08_world import ET,shape
from solver import solve,R
def build(out,i,phase):
    make(out,1,1,1)
    tree=ET.parse(out/'scene.world');w=tree.find('world')
    for m in w.findall('model'):
        if m.get('name').startswith(('red','landmark','divider')):w.remove(m)
    w.find('physics/real_time_update_rate').text='0'
    r=np.random.default_rng(2800+i);side=(-1)**i
    goal=[r.uniform(2.95,3.45),side*r.uniform(1.53,1.92)]
    items={'tall':goal if phase!='first' else [3.2,0],
           'short':[3.2,-side*1.42],'green':[4.4,side*.83],'blue':[4.6,-side*.85]}
    for key,(x,y) in items.items():
        h=.82 if key=='short' else 1.23
        color={'green':'.01 .95 .01','blue':'.01 .01 .95'}.get(key,'.95 .01 .01')
        geom=f'<cylinder><radius>.17</radius><length>{h}</length></cylinder>'
        w.append(ET.fromstring(f'<model name="{key}"><static>true</static><pose>{x} {y} {h/2} 0 0 0</pose><link name="base">{shape(geom,color)}</link></model>'))
    tree.write(out/'scene.world')
    return goal
def detect(rgb,z):
    h,w=z.shape;f=w/2/np.tan(.6);obs={}
    for c,key in enumerate(['blue','green','red']):
        mask=(rgb[:,:,c]>85)&(np.max(np.delete(rgb,c,axis=2),2)<50)&np.isfinite(z)
        n,lab=cv2.connectedComponents(mask.astype('uint8'))
        for j in range(1,n):
            v,u=np.where(lab==j)
            if len(u)<120 or u.min()<3 or u.max()>w-4:continue
            a=((w-1)/2-(u.min()+u.max())/2)/f
            depth=float(np.percentile(z[v,u],5))
            top=1+((h-1)/2-v.min())*depth/f
            name=('tall' if top>1.02 else 'short') if key=='red' else key
            d=depth+.17/np.hypot(1,a)
            obs[name]=[d,a*d]
    return obs
def snap(b,label):
    t=b.enc[-1][0];b.wait(lambda:b.frame[0]>t+.25)
    ts,img,z=b.frame;obs=detect(img,z)
    cv2.imwrite(str(b.out/(label+'.png')),img)
    b.events.append(dict(label=label,time=ts,pose=b.pose.tolist(),obs=obs,idx=len(b.truth)-1))
    print(label,obs,flush=True)
    return obs
def rot(a):
    return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
from fusion import refine
def aim(b,v,stop):
    b.move(turn=np.arctan2(v[1],v[0]))
    dist=np.linalg.norm(v)-stop
    if dist>.04:b.move(dist=dist)
def drive(b,phase,goal):
    b.start=(b.enc[-1][0],len(b.truth)-1)
    aim(b,goal,1.10)
    obs=snap(b,'arrival')
    if phase!='first':return
    for j,angle in enumerate([.91,-1.82,2.24,-2.68]):
        if 'tall' in obs:break
        b.move(turn=angle);obs=snap(b,f'scan{j}')
    if 'tall' not in obs:return
    v=obs['tall']
    if os.getenv('ACTIVE')=='1':
        # Prefer a lateral baseline on the side with an observed fixed landmark.
        ray=np.array(v)/np.linalg.norm(v)
        normal=np.array([-ray[1],ray[0]])
        fixed=[np.array(obs[k]) for k in ('green','blue') if k in obs]
        def score(s):
            cam=np.array(v)-1.45*ray+s*.32*normal
            return sum(1/np.linalg.norm(x-cam) for x in fixed)
        side=max([-1,1],key=score)
        waypoint=np.array(v)-1.45*ray+side*.32*normal
        start=b.pose[2]
        aim(b,waypoint,0)
        delta=np.array(v)-waypoint
        b.move(turn=np.arctan2(delta[1],delta[0])-(b.pose[2]-start))
    else:aim(b,v,1.48)
    obs=snap(b,'mid')
    if 'tall' in obs:
        aim(b,obs['tall'],1.10);snap(b,'final')
    result=refine(b.events)
    (b.out/'memory.json').write_text(json.dumps(result))
def run(i,phase,root):
    base=Path(root)/str(i);out=base/phase;out.mkdir(parents=True)
    goal=build(out,i,phase);env=gazebo_environment(out)
    rclpy.init();b=Car(out);b.smooth=False;b.events=[]
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=env,stdout=open(out/'server.log','w'),stderr=subprocess.STDOUT)
    try:
        b.wait(lambda:b.enc and b.frame and b.truth and b.pub.get_subscription_count())
        b.pause(.6)
        if phase=='first':
            obs=snap(b,'initial');assert 'short' in obs and 'tall' in obs
            dest=obs['tall']
            cmd=['gz','model','-m','tall']
            subprocess.run(cmd+['-x',str(goal[0]),'-y',str(goal[1]),'-z','.615'],env=env,check=True,timeout=25)
            b.pause(.6)
            xyz=subprocess.check_output(cmd+['-p'],env=env,timeout=25).decode()
            assert np.linalg.norm(np.fromstring(xyz,sep=' ')[:2]-goal)<.01
        else:
            dest=json.loads((base/'first/memory.json').read_text())[phase]
        drive(b,phase,dest)
        (out/'events.json').write_text(json.dumps(dict(goal=goal,dest=dest,start=b.start,events=b.events)))
    finally:
        b.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=4)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        np.savetxt(out/'truth.csv',b.truth,delimiter=',',fmt='%.7f')
        b.destroy_node();rclpy.shutdown()
if __name__=='__main__':run(int(sys.argv[1]),*sys.argv[2:])
