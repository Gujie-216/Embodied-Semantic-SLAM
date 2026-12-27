from study08_live import *
from study11_scene import build
from study16_probe import probe
from study16_imu import mount,listen,sample
from study16_model import Filter,detect
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
i,c,s,r,domain=map(int,sys.argv[1:])
os.environ.update(ROS_DOMAIN_ID=str(domain),ROS_LOCALHOST_ONLY='1')
root=Path('runs/study16');tag=f'm{i}_f{c}_s{s}_r{r}'
passive=os.getenv("S16_PASSIVE")=="1"
if passive:tag="wait_"+tag
out=root/'worlds'/tag
out.mkdir(parents=True)
info=build(out,i,'move',0,1)
tree=ET.parse(out/'scene.world');mount(tree)
tree.find(".//model[@name='car']/pose").text=f'4.30 {-s*.1} .201 0 0 0'
mu=[.85,.06,.20][c]
for k in ['mu','mu2']:tree.find(f".//model[@name='floor']//friction/ode/{k}").text=str(mu)
tree.write(out/'scene.world')
(out/'scene.json').write_text(json.dumps(dict(**info,mu=mu)))
model=Filter(i)
rclpy.init()
car=Car(out);listen(car)
actions=[(0.,0.,0.),(.55,0.,1.35),(.46,s*.16,1.35),(-.42,0.,1.25)]
with (out/'server.log').open('w') as fp,ThreadPoolExecutor(1) as pool:
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
    try:
        car.wait(lambda:car.enc and len(car.imu)>50 and car.frame and car.pub.get_subscription_count())
        for j,(speed,yaw,duration) in enumerate(actions):
            car.pause(.45)
            start=car.enc[-1][0]
            if j:car.send(speed,yaw);car.pause(duration);car.send()
            stop=car.enc[-1][0]
            car.pause(1.45)
            now=car.enc[-1][0]
            car.wait(lambda:car.frame[0]>now)
            t,rgb,z=car.frame
            car.wait(lambda:car.enc[-1][0]>t+.1)
            w=np.array(min(car.enc,key=lambda row:abs(row[0]-t))[3:])
            imu=sample(car.imu,start,t)
            f=root/'input'/f'{tag}_{j}'
            f.mkdir(parents=True)
            cv2.imwrite(str(f/'final.png'),rgb);np.save(f/'depth.npy',z)
            job=pool.submit(probe,Path('runs/study11'),i,i,f.name)
            while not job.done():rclpy.spin_once(car,timeout_sec=.05)
            job.result()
            a=json.loads((root/'log'/f.name/str(i)/'result.json').read_text())
            p=a['pose']
            if j==2 and p is not None:p=[p[0],p[1]+.35,p[2]]
            if j==3:p=None
            result=model.update(p,a['inliers'],w,imu,detect(rgb,z))
            if j==3 and result['state']=='lost':
                actions.append((0.,0. if passive else -s*.20,.78))
            (f/'output.json').write_text(json.dumps(dict(t=t,start=start,stop=stop,
                count=len(car.imu),wheel=w.tolist(),imu=imu,used=p,result=result)))
            print(tag,j,result['state'],imu['inc'],flush=True)
        car.pause(.25)
    finally:
        car.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=5)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        for name,data in [('truth',car.truth),('encoder',car.enc),('imu',car.imu)]:
            np.savetxt(out/(name+'.csv'),data,delimiter=',')
        car.destroy_node();rclpy.shutdown()
