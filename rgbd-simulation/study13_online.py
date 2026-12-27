"""Collect three views per episode. Ground truth is retained only for audit."""
from study08_live import *
from study13_policy import choose,turn,bearing
from study13_probe import probe
from concurrent.futures import ThreadPoolExecutor
import study11_scene as world
from study09_world import scene
import xml.etree.ElementTree as ET
i,side,domain=map(int,sys.argv[1:4])
mode=sys.argv[4];c=1;history=[]
os.environ.update(ROS_DOMAIN_ID=str(domain),ROS_LOCALHOST_ONLY='1')
root=Path('runs/study13/input')
tag=f'{mode}_{i}_{side}'
out=root.parent/'worlds'/tag
out.mkdir(parents=True)
world.scene=lambda folder,case,event:scene(folder,10+i,event)
world.build(out,i%3,['same','move'][c],0,c)
tree=ET.parse(out/'scene.world')
tree.find(".//model[@name='car']/pose").text=f'6.30 {side*.12} .201 0 0 {side*.43}'
tree.write(out/'scene.world')
rclpy.init()
car=Car(out);car.smooth=True
with (out/'server.log').open('w') as fp:
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
    try:
        car.wait(lambda:car.enc and car.frame and car.pub.get_subscription_count())
        for j in range(3):
            if j:car.move(turn=cmd)
            car.pause(.65)
            now=car.enc[-1][0]
            car.wait(lambda:car.frame[0]>now)
            f=root/f'{tag}_{j}'
            f.mkdir(parents=True)
            t,rgb,z=car.frame
            cv2.imwrite(str(f/'final.png'),rgb)
            np.save(f/'depth.npy',z)
            with ThreadPoolExecutor(3) as pool:
                list(pool.map(lambda d:probe(Path("runs/study11"),i,d,f.name),range(3)))
            scores={}
            for d in range(3):
                a=json.loads((root.parent/"log"/f.name/str(d)/"result.json").read_text())
                scores[d]=a["inliers"] if a["matched"] else 0
            history.append(scores)
            pred=choose(history)
            if not j:sign=1 if bearing(rgb)>0 else -1
            cmd=turn(rgb,history,mode,sign) if j<2 else 0.
            (f/"choice.json").write_text(json.dumps(dict(cmd=cmd,pred=pred,scores=scores,t=t)))

            print(tag,j,t,car.truth[-1],flush=True)
    finally:
        car.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=5)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        np.savetxt(out/'truth.csv',car.truth,delimiter=',')
        car.destroy_node();rclpy.shutdown()
