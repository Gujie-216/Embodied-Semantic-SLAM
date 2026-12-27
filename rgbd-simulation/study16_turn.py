"""No injected tracking failures. Verify a failed view twice before gyro return."""
from study08_live import *
from study11_scene import build
from study16_probe import probe
from study16_imu import listen,mount
from study16_model import Filter,detect
from concurrent.futures import ThreadPoolExecutor
import xml.etree.ElementTree as ET
i,s=map(int,sys.argv[1:3])
os.environ.update(ROS_DOMAIN_ID=str(108+s),ROS_LOCALHOST_ONLY='1')
root=Path('runs/study16');tag=f'turn{i}_{s}'
out=root/'turns'/tag;out.mkdir(parents=True)
info=build(out,i,'move',0,1)
tree=ET.parse(out/'scene.world');mount(tree)
tree.find(".//model[@name='car']/pose").text='4.30 0 .201 0 0 0'
tree.write(out/'scene.world')
(out/'scene.json').write_text(json.dumps(info))
model=Filter(i)
rclpy.init();car=Car(out);listen(car)
def spin(target):
    start=car.enc[-1][0]
    while car.enc[-1][0]-start<7:
        err=target-heading()
        if abs(err)<.025:break
        car.send(0.,float(np.clip(err*2.8,-.95,.95)))
        car.pause(.04)
    car.send();car.pause(.85)
def heading():
    return sum(row[6] for row in car.imu[origin:])*.005
def observe(j):
    car.pause(.4);now=car.enc[-1][0]
    car.wait(lambda:car.frame[0]>now)
    t,rgb,z=car.frame;ang=heading()
    f=root/'input'/f'{tag}_{j}';f.mkdir(parents=True)
    cv2.imwrite(str(f/'final.png'),rgb);np.save(f/'depth.npy',z)
    job=pool.submit(probe,Path('runs/study11'),i,i,f.name)
    while not job.done():rclpy.spin_once(car,timeout_sec=.05)
    job.result()
    a=json.loads((root/'log'/f.name/str(i)/'result.json').read_text())
    p=a['pose'];point=None
    if p is not None:
        p=model.base.align(p)
        boxes=detect(rgb,z)
        if len(boxes)==3:
            from study08_vision import rot
            point=sorted([p[:2]+rot(p[2])@x for x in boxes],key=lambda q:q[1])[1].tolist()
        p=p.tolist()
    (f/'output.json').write_text(json.dumps(dict(t=t,gyro=ang,pose=p,point=point)))
    print(tag,j,ang,p,flush=True)
    return p is not None
with (out/'server.log').open('w') as fp,ThreadPoolExecutor(1) as pool:
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
    try:
        car.wait(lambda:car.enc and len(car.imu)>80 and car.frame and car.pub.get_subscription_count())
        car.pause(.6);origin=len(car.imu)
        assert observe(0)
        spin(s*1.62)
        found=observe(1)
        if not found and not observe(2):
            spin(0.)
            observe(3)
    finally:
        car.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=5)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        for name,data in [('truth',car.truth),('encoder',car.enc),('imu',car.imu)]:
            np.savetxt(out/(name+'.csv'),data,delimiter=',')
        car.destroy_node();rclpy.shutdown()
