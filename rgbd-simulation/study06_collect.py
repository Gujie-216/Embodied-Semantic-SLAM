"""Record continuous RGB-D from the dedicated Study03 world."""
import os,sys,time,json,subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import rclpy
import numpy as np
from record_rgbd import Recorder
from study05_collect import move,pose,position,POSITIONS,WORLD
from study05_eval import choose,inspect

os.environ.update(GAZEBO_MASTER_URI='http://127.0.0.1:11349',GAZEBO_IP='127.0.0.1',ROS_DOMAIN_ID='77',ROS_LOCALHOST_ONLY='1')
root=Path(sys.argv[1]).resolve()
root.mkdir(parents=True,exist_ok=True)
rclpy.init()
def trial(side,offset):
    move('P1')
    if not np.allclose(position(),POSITIONS['A']):
        raise RuntimeError('Expected A')
    out=root/side
    for d in ('rgb','depth'):
        (out/d).mkdir(parents=True)
    panel=['gz','model','-w',WORLD,'-m','study06_panel']
    with ThreadPoolExecutor(2) as pool:
        rec=Recorder(out,3000,pool)
        from rclpy.qos import QoSProfile,ReliabilityPolicy
        from nav_msgs.msg import Odometry
        rec.create_subscription(Odometry,"/rgbd_sim/camera_link_pose",rec.on_pose, QoSProfile(depth=1000,reliability=ReliabilityPolicy.BEST_EFFORT))
        def wait(test):
            deadline=time.monotonic()+40
            while not test():
                if time.monotonic()>deadline:
                    raise TimeoutError(side)
                rclpy.spin_once(rec,timeout_sec=.1)
        def frames(n):
            target=len(rec.frames)+n
            wait(lambda:len(rec.frames)>=target)
        def run(cmd):
            with subprocess.Popen(cmd) as proc:
                wait(lambda:proc.poll()!=None)
                if proc.returncode:
                    raise RuntimeError(cmd)
        wait(lambda:rec.info and rec.poses and rec.ready_pair)
        origin=pose()
        rec.moving=True
        frames(18)
        try:
            run(panel+['-f',str(Path('runs/study05/v1/panel.sdf').resolve()),'-x','-2.55','-y',str(offset),'-z','1.03'])
            frames(12)
            idx=len(rec.frames)-1
            for future in rec.pending_images:
                future.result()
            snap=out/'decision'
            snap.mkdir()
            from record_rgbd import timestamp,DEPTH_FACTOR
            for d in ('rgb','depth'):
                (snap/(d+'.png')).symlink_to('../'+d+'/'+timestamp(rec.frames[idx])+'.png')
            (snap/'metadata.json').write_text(json.dumps(dict(width=rec.info.width,height=rec.info.height,camera_matrix_row_major=list(rec.info.k),distortion_coefficients=list(rec.info.d),depth_units_per_m=DEPTH_FACTOR,timestamp=timestamp(rec.frames[idx]))))
            (snap/'pose.json').write_text(json.dumps([origin.tolist()]))
            if 'dual' in sys.argv:
                import cv2
                depth=cv2.imread(str(snap/'depth.png'),-1)
                near=(depth[230:250]>0)&(depth[230:250]<DEPTH_FACTOR)
                assert near[:,310:330].mean()>.9
                row=dict(valid=False,left=int(near[:,:320].sum()),right=int(near[:,320:].sum()))
            else:
                row=inspect(snap)
            view=choose(row)
            if view=='P1':
                raise RuntimeError('No occlusion')
            run([sys.executable,'study05.py',view])
            frames(12)
            rec.moving=False
            wait(lambda:max(rec.poses)>=rec.frames[-1])
            rec.frame_count=len(rec.frames)
            rec.export(min_speed=.01)
            (out/'event.json').write_text(json.dumps(dict(index=idx,view=view,left=row['left'],right=row['right'])))
        finally:
            rec.destroy_node()
            subprocess.run(panel+['-d'],check=True)
            move('P1')
for side,offset in [('left',.1),('right',-.1)]:
    if len(sys.argv)==2 or side==sys.argv[2]:
        trial(side,offset)
    elif "dual" in sys.argv and sys.argv[2].startswith(side):
        trial(sys.argv[2],offset)
rclpy.shutdown()
