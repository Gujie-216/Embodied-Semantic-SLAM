from car import *
from study08_world import box,ET
colors=dict(red='.98 .01 .01',green='.01 .98 .01',blue='.01 .01 .98')
def setup(out,seed):
    make(out,1,1,1)
    tree=ET.parse(out/'scene.world');w=tree.find('world')
    for m in w.findall('model'):
        if m.get('name').startswith(('red','landmark','divider')):w.remove(m)
    w.find('physics/real_time_update_rate').text='0'
    names=list(colors);target=names[seed%3]
    rng=np.random.default_rng(2700+seed)
    items={}
    for j,key in enumerate(names):
        xy=[float(3.25+rng.uniform(-.18,.18)),float(1.38*((j-seed+1)%3-1)+rng.uniform(-.09,.09))]
        items[key]=xy
        w.append(ET.fromstring(box(key,*xy,.6,'.42 .42 1.2',colors[key])))
    tree.write(out/'scene.world')
    return target,items

def detect(rgb,z):
    result={};h,w=z.shape;fx=w/2/np.tan(.6)
    for c,key in enumerate(['blue','green','red']):
        mask=(rgb[:,:,c]>90)&(np.max(np.delete(rgb,c,axis=2),axis=2)<55)&np.isfinite(z)
        v,u=np.where(mask)
        if len(u)<180 or u.min()<3 or u.max()>w-4:continue
        d=float(np.median(z[v,u]))+.21
        result[key]=[d,float(d*((w-1)/2-(u.min()+u.max())/2)/fx)]
    return result
def world(b,v):
    x,y,a=b.pose
    return np.array([x,y])+np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])@v
def snap(b,label):
    t=b.enc[-1][0];b.wait(lambda:b.frame[0]>t+.25)
    ts,rgb,z=b.frame
    cv2.imwrite(str(b.out/(label+'.png')),rgb)
    obs=detect(rgb,z)
    b.events.append(dict(label=label,time=ts,pose=b.pose.tolist(),obs=obs,idx=len(b.truth)-1))
    return obs
def approach(b,xy):
    dx,dy=xy-b.pose[:2]
    angle=np.arctan2(dy,dx)-b.pose[2]
    b.move(turn=np.arctan2(np.sin(angle),np.cos(angle)))
    dist=np.hypot(dx,dy)-1.05
    if dist>.04:b.move(dist=dist)
def search(b,target):
    path=b.out/'map.json'
    old=json.loads(path.read_text())
    approach(b,np.array(old[target]))
    obs=snap(b,'arrival')
    for j,angle in enumerate([0,1.05,-2.10,2.65,-3.2]):
        if angle:
            b.move(turn=angle);obs=snap(b,f'scan{j}')
        if os.getenv("ANY_BOX")=="1" and obs:
            target=min(obs,key=lambda key:np.linalg.norm(obs[key]))
        if target not in obs:continue
        xy=world(b,obs[target]);approach(b,xy)
        check=snap(b,'verify')
        if target in check:
            old[target]=world(b,check[target]).tolist()
            (b.out/'updated.json').write_text(json.dumps(old))
            return
    snap(b,'failed')

def run(seed,scene,root):
    out=Path(root)/f'{scene}_{seed:02}';out.mkdir(parents=True)
    target,items=setup(out,seed)
    env=gazebo_environment(out)
    rclpy.init();b=Car(out);b.smooth=False;b.events=[]
    with open(out/'server.log','w') as fp:
        sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=env,stdout=fp,stderr=fp)
        try:
            b.wait(lambda:b.enc and b.frame and b.truth and b.pub.get_subscription_count())
            b.pause(.7)
            obs=snap(b,'initial')
            print(out,target,obs,flush=True)
            assert len(obs)==3
            (out/'map.json').write_text(json.dumps({k:world(b,v).tolist() for k,v in obs.items()}))
            if scene!='static':
                x=2.35+.06*(seed%4);y=(1 if seed%2 else -1)*(1.65+.06*(seed%3))
                cmd=['gz','model','-m',target]
                subprocess.run(cmd+['-x',str(x),'-y',str(y),'-z','.6'],env=env,check=True,timeout=12)
                b.pause(.5)
                actual=subprocess.check_output(cmd+['-p'],env=env,timeout=12).decode()
                print(actual,flush=True)
                assert np.linalg.norm(np.fromstring(actual,sep=' ')[:2]-[x,y])<.01
                if scene=='occupied':
                    other=list(colors)[(seed+1)%3]
                    u,v=items[target]
                    cmd=['gz','model','-m',other]
                    subprocess.run(cmd+['-x',str(u),'-y',str(v),'-z','.6'],env=env,check=True,timeout=12)
                    b.pause(.5)
                    pos=subprocess.check_output(cmd+['-p'],env=env,timeout=12).decode()
                    assert np.linalg.norm(np.fromstring(pos,sep=' ')[:2]-[u,v])<.01
                    items[other]=[u,v]
                items[target]=[x,y]
            b.events.append(dict(label="start",time=b.enc[-1][0],idx=len(b.truth)-1))
            search(b,target)
            print(b.events,b.truth[-1],flush=True)
            (out/'episode.json').write_text(json.dumps(dict(seed=seed,scene=scene,target=target,items=items,events=b.events)))
        finally:
            b.send();sim.send_signal(signal.SIGINT)
            try:sim.wait(timeout=4)
            except subprocess.TimeoutExpired:sim.kill();sim.wait()
            np.savetxt(out/'truth.csv',b.truth,delimiter=',',fmt='%.7f')
            b.destroy_node();rclpy.shutdown()
if __name__=='__main__':run(int(sys.argv[1]),*sys.argv[2:])
