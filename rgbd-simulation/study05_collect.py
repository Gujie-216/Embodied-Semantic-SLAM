"""Collect a paired view bank in the isolated Study03 Gazebo world."""
import os, sys, time, subprocess, json
from pathlib import Path
import numpy as np
from study03 import position, POSITIONS, WORLD
from study03_capture import capture
from study05 import VIEWS

def move(view):
    subprocess.run([sys.executable,'study05.py',view],check=True)
    time.sleep(.4)

def pose():
    a=np.fromstring(subprocess.check_output(['gz','model','-w',WORLD,'-m','rgbd_car','-p'],text=True,timeout=8),sep=' ')
    if len(a)!=6 or max(abs(a[3:]))>.0001:
        raise RuntimeError(a)
    return a

def collect(root,online=False):
    from study05_eval import inspect,choose,save
    results=[]
    os.environ.update(GAZEBO_MASTER_URI='http://127.0.0.1:11349',GAZEBO_IP='127.0.0.1',ROS_DOMAIN_ID='77',ROS_LOCALHOST_ONLY='1')
    if not np.allclose(position(),POSITIONS['A']):
        raise RuntimeError('Expected box A')
    root.mkdir(parents=True)
    name=f'study05_panel_{os.getpid()}'
    panel=['gz','model','-w',WORLD,'-m',name]
    sdf=root/'panel.sdf'
    sdf.write_text(f"""<sdf version="1.6"><model name="{name}"><static>true</static>
<link name="panel"><visual name="blue"><geometry><box><size>0.04 0.40 0.80</size></box></geometry>
<material><ambient>0.04 0.32 0.8 1</ambient><diffuse>0.04 0.32 0.8 1</diffuse></material>
</visual></link></model></sdf>""")
    delta=.08 if online else .10
    for scene,offset in [('open',0),('left',delta),('right',-delta)]:
        move('P1')
        if offset:
            subprocess.run(panel+['-f',str(sdf.resolve()),'-x','-2.55','-y',str(offset),'-z','1.03'],check=True)
            time.sleep(1)
        try:
            views=['P1'] if online else ['P1','repeat','P2','P3']
            for view in views:
                if view in ('P2','P3'):
                    move(view)
                folder=root/scene/view
                a=pose()
                capture(folder,'A',POSITIONS['A'],position)
                b=pose()
                if max(abs(a-b))>.0005 or abs(a[1]-VIEWS.get(view,0))>.005:
                    raise RuntimeError('Unstable camera')
                (folder/'pose.json').write_text(json.dumps([a.tolist(),b.tolist()]))
                if online:
                    row=inspect(folder)
                    results.append(row)
                    save(root/'online.csv',results)
                    if view=='P1' and not row['valid']:
                        views.append(choose(row))
        finally:
            if offset:
                subprocess.run(panel+['-d'],check=True)
            move('P1')

if __name__=='__main__':
    collect(Path(sys.argv[1]),'--online' in sys.argv)
