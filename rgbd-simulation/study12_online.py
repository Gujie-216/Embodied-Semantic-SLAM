"""Collect three views per episode. Ground truth is retained only for audit."""
from study08_live import *
from study12_policy import decide,width
from study12_probe import probe
from concurrent.futures import ThreadPoolExecutor
import study11_scene as world
from study09_world import scene
import xml.etree.ElementTree as ET
i,c=map(int,sys.argv[1:3])
os.environ.update(ROS_DOMAIN_ID=str(80+i),ROS_LOCALHOST_ONLY='1')
root=Path('runs/study12/input')
tag=f'on{i}_g{c}'
out=root.parent/'worlds'/tag
out.mkdir(parents=True)
world.scene=lambda folder,case,event:scene(folder,10+i,event)
world.build(out,i%3,['same','move'][c],0,c)
tree=ET.parse(out/'scene.world')
tree.find(".//model[@name='car']/pose").text=f'6.38 {[-.10,.10][c]} .201 0 0 .46'
tree.write(out/'scene.world')
rclpy.init()
car=Car(out);car.smooth=True
with (out/'server.log').open('w') as fp:
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
    try:
        car.wait(lambda:car.enc and car.frame and car.pub.get_subscription_count())
        for j in range(3):
            if j:car.move(turn=-.26)
            car.pause(.65)
            f=root/f'{tag}_{j}'
            f.mkdir()
            t,rgb,z=car.frame
            cv2.imwrite(str(f/'final.png'),rgb)
            np.save(f/'depth.npy',z)
            with ThreadPoolExecutor(3) as pool:
                list(pool.map(lambda d:probe(Path("runs/study11"),i,d,f.name),range(3)))
            scores={}
            for d in range(3):
                a=json.loads((root.parent/"log"/f.name/str(d)/"result.json").read_text())
                scores[d]=a["inliers"] if a["matched"] else 0
            pred=decide(scores,width(f),"semantic",188)
            (f/"choice.json").write_text(json.dumps(dict(pred=pred,scores=scores,t=t)))
            if pred>=0:break
            print(tag,j,t,car.truth[-1],flush=True)
    finally:
        car.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=5)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        np.savetxt(out/'truth.csv',car.truth,delimiter=',')
        car.destroy_node();rclpy.shutdown()
