from study08_live import *
from study11_scene import build
from study16_probe import probe
from study15_model import Estimator,detect
from study16_imu import mount,listen,integrate
import xml.etree.ElementTree as ET
i,c,s,r,domain=map(int,sys.argv[1:])
os.environ.update(ROS_DOMAIN_ID=str(domain),ROS_LOCALHOST_ONLY='1')
mu=[.85,.06,.012,.20][c]
root=Path('runs/study16pilot')
tag=f'm{i}_f{c}_s{s}_r{r}'
out=root/'worlds'/tag
out.mkdir(parents=True)
info=build(out,i,'move',0,1)
tree=ET.parse(out/'scene.world')
tree.find(".//model[@name='car']/pose").text=f'4.30 {-s*.1} .201 0 0 0'
for k in ('mu','mu2'):
    tree.find(f".//model[@name='floor']//friction/ode/{k}").text=str(mu)
mount(tree)
tree.write(out/'scene.world')
(out/'scene.json').write_text(json.dumps(dict(**info,mu=mu)))
model=Estimator(i)
rclpy.init()
car=Car(out);car.smooth=True
listen(car)
actions=[(0.,0.,0.),(.55,0.,1.35),(.46,s*.16,1.35),
         (-.42,0.,1.25),(.42,-s*.16,1.35)]
with (out/'server.log').open('w') as fp:
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
    try:
        car.wait(lambda:car.enc and car.frame and car.pub.get_subscription_count())
        for j,(speed,yaw,duration) in enumerate(actions):
            car.pause(.45)
            car.wait(lambda:len(car.imu)>30,limit=10)
            start=car.enc[-1][0]
            if j:
                car.send(speed,yaw);car.pause(duration);car.send()
            stop=car.enc[-1][0]
            car.pause(1.25)
            now=car.enc[-1][0]
            car.wait(lambda:car.frame[0]>now)
            t,rgb,z=car.frame
            car.wait(lambda:car.enc[-1][0]>=t)
            w=np.array(min(car.enc,key=lambda row:abs(row[0]-t))[3:])
            if j:print("INT",integrate(car.imu,start,t),w,car.truth[-1],flush=True)
            f=root/'input'/f'{tag}_{j}'
            f.mkdir(parents=True)
            cv2.imwrite(str(f/'final.png'),rgb);np.save(f/'depth.npy',z)
            print(tag,j,flush=True)
        car.pause(.25)
    finally:
        car.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=5)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        np.savetxt(out/'truth.csv',car.truth,delimiter=',')
        np.savetxt(out/'imu.csv',car.imu,delimiter=',')
        np.savetxt(out/'encoder.csv',car.enc,delimiter=',')
        car.destroy_node();rclpy.shutdown()
