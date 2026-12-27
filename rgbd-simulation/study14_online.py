from study08_live import *
from study11_scene import build
from study14_probe import probe
from study14_model import Model
import xml.etree.ElementTree as ET
i,c,r=map(int,sys.argv[1:4])
os.environ.update(ROS_DOMAIN_ID=str(70+2*i+c),ROS_LOCALHOST_ONLY='1')
root=Path('runs/study14')
controller=os.getenv('S14_CONTROL','fusion')
assert controller in ['raw','fusion','scale']
tag=f'm{i}_c{c}_r{r}'
if controller!='fusion':tag=controller+'_'+tag
out=root/'worlds'/tag
out.mkdir(parents=True)
info=build(out,i,['same','move'][c],0,c)
tree=ET.parse(out/'scene.world')
tree.find(".//model[@name='car']/pose").text=f'3.20 {(r-1)*.13} .201 0 0 {(1-r)*.025}'
tree.write(out/'scene.world')
(out/'scene.json').write_text(json.dumps(info))
model=Model(i)
rclpy.init()
car=Car(out);car.smooth=True
with (out/'server.log').open('w') as fp:
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
    try:
        car.wait(lambda:car.enc and car.frame and car.pub.get_subscription_count())
        step=0.
        for j in range(5):
            if step:car.move(dist=step)
            car.pause(.5)
            now=car.enc[-1][0]
            car.wait(lambda:car.frame[0]>now)
            f=root/'input'/f'{tag}_{j}'
            f.mkdir(parents=True)
            t,rgb,z=car.frame
            wheel=car.pose.copy()
            cv2.imwrite(str(f/'final.png'),rgb)
            np.save(f/'depth.npy',z)
            probe(Path('runs/study11'),i,i,f.name)
            a=json.loads((root/'log'/f.name/str(i)/'result.json').read_text())
            result=model.update(a['pose'],wheel,rgb,z)
            step=.9 if j<3 else 0.
            if j==3 and result:
                step=float(np.clip(6.50-result[controller]['pose'][0],0,.95))
            (f/'output.json').write_text(json.dumps(dict(t=t,wheel=wheel.tolist(),
                estimates=result,next_step=step)))
            print(tag,j,step,flush=True)
            if j==3 and not result:break
    finally:
        car.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=5)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        np.savetxt(out/'truth.csv',car.truth,delimiter=',')
        np.savetxt(out/'encoder.csv',car.enc,delimiter=',')
        car.destroy_node();rclpy.shutdown()
