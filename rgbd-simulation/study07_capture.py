"""Headless, isolated Gazebo. Record command timing and synchronized images."""
import os,sys,time,subprocess,json,signal
from pathlib import Path
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import rclpy
from geometry_msgs.msg import Twist
from record_rgbd import Recorder,gazebo_environment
from study03 import add_red_box

def collect(root,i):
    folder=(root/f't{i}').resolve()
    for d in ('rgb','depth'):
        (folder/d).mkdir(parents=True)
    rng=np.random.default_rng(7100+i)
    speed=rng.uniform(.23,.32)
    sign=1 if i%2 else -1
    gap=rng.uniform(.84,1.04)
    tree=ET.parse('corridor.world')
    world=tree.find('world')
    for j in (-1,0,1):
        add_red_box(world,'red'+str(j),(-.35,j*gap,.4))
    for j in (-1,1):
        panel=ET.parse('runs/study05/v1/panel.sdf').find('model')
        panel.set('name','screen'+str(j))
        ET.SubElement(panel,'pose').text=f'-2.55 {j*.263} 1.03 0 0 0'
        panel.find('.//size').text=f'.04 {rng.uniform(.184,.208)} .80'
        world.append(panel)
    tree.write(folder/'scene.world')
    env=gazebo_environment(folder)
    with ThreadPoolExecutor(2) as writer,(folder/'server.log').open('w') as log:
        rec=Recorder(folder,3000,writer)
        server=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(folder/'scene.world')],env=env,stdout=log,stderr=log)
        try:
            deadline=time.monotonic()+210
            def wait(test):
                while not test():
                    if server.poll()!=None or time.monotonic()>deadline:
                        raise RuntimeError((folder,len(rec.frames)))
                    rclpy.spin_once(rec,timeout_sec=.05)
            wait(lambda:rec.poses and rec.ready_pair and rec.info and rec.command.get_subscription_count())
            rec.moving=True
            wait(lambda:len(rec.frames)>=8)
            commands=[]; stops=[0]
            def send(v):
                m=Twist();m.linear.y=float(v)
                rec.command.publish(m)
                commands.append([max(rec.poses)/1e9,float(v)])
            y=0.
            for goal in (.35,.69,-.35,-.69,.35,0.):
                v=sign*np.sign(goal-y)*speed
                send(v)
                until=commands[-1][0]+abs(goal-y)/speed
                wait(lambda:max(rec.poses)/1e9>=until)
                send(0.)
                target=len(rec.frames)+5
                wait(lambda:len(rec.frames)>=target)
                stops.append(len(rec.frames)-1)
                y=goal
            rec.moving=False
            wait(lambda:max(rec.poses)>=rec.frames[-1])
            rec.frame_count=len(rec.frames)
            rec.export(min_speed=0.)
            (folder/'event.json').write_text(json.dumps(dict(commands=commands,stops=stops,gap=gap,speed=speed,seed=7100+i),indent=2))
        finally:
            server.send_signal(signal.SIGINT)
            try:server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill();server.wait()
            rec.destroy_node()

if __name__=='__main__':
    os.environ.update(ROS_DOMAIN_ID=sys.argv[2],ROS_LOCALHOST_ONLY='1')
    rclpy.init()
    for i in sys.argv[3:]:
        collect(Path(sys.argv[1]),int(i))
    rclpy.shutdown()
