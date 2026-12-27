"""Single-frame orientation boundary checks. No motion commands."""
import os,sys,json,time,signal,subprocess
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
import cv2,rclpy
from study10_core import Tracker,Navigator,scene,gazebo_environment

def probe(root,angle):
    out=root/'angles'/str(angle)
    out.mkdir(parents=True)
    scene(out,1,'learn')
    tree=ET.parse(out/'scene.world')
    tree.find(".//model[@name='car']/pose").text=f'1.35 -.08 .201 0 0 {np.radians(angle)}'
    tree.write(out/'scene.world')
    (out/'restore').touch()
    (out/'config.yaml').write_text(Path('study09.yaml').read_text()+f'\nSystem.LoadAtlasFromFile: "{root}/atlas"\n')
    tracker=Tracker(out);node=Navigator(out)
    with (out/'server.log').open('w') as fp:
        sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
        try:
            node.wait(lambda:node.frame and node.truth and node.frame[0]>.5)
            t,rgb,z=node.frame
            cv2.imwrite(str(out/'view.png'),rgb)
            np.save(out/'depth.npy',z)
            gt=node.truth[-1][1:]
            try:record=tracker.track(t,rgb,z).tolist()
            except (RuntimeError,TimeoutError):record=None
        finally:
            sim.send_signal(signal.SIGINT)
            try:sim.wait(timeout=5)
            except subprocess.TimeoutExpired:sim.kill();sim.wait()
            tracker.close();node.destroy_node()
    result=dict(angle=angle,pose=record,gt=gt,exit_code=tracker.proc.returncode)
    (out/'result.json').write_text(json.dumps(result))
    print(result,flush=True)
if __name__=='__main__':
    os.environ.update(ROS_DOMAIN_ID=sys.argv[2],ROS_LOCALHOST_ONLY='1')
    rclpy.init()
    for a in sys.argv[3:]:probe(Path(sys.argv[1]),int(a))
    rclpy.shutdown()
