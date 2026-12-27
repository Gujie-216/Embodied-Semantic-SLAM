"""Run three paired Gazebo acquisitions with a second red box."""
import os,sys,subprocess,time
from pathlib import Path
import numpy as np
os.environ.update(GAZEBO_MASTER_URI='http://127.0.0.1:11349',GAZEBO_IP='127.0.0.1')
root=Path(sys.argv[1]).resolve()
root.mkdir(parents=True,exist_ok=True)
model=['gz','model','-w','rgbd_corridor','-m','study06_second']
sdf=root/'second.sdf'
sdf.write_text("""<sdf version="1.6"><model name="study06_second"><static>true</static><link name="box"><visual name="red"><geometry><box><size>0.60 0.60 0.80</size></box></geometry><material><ambient>0.95 0.025 0.025 1</ambient><diffuse>0.95 0.025 0.025 1</diffuse></material></visual></link></model></sdf>""")
for n in range(1,4):
    for side,sign in [('left',-1),('right',1)]:
        name=f'{side}{n}'
        if len(sys.argv)>2 and name not in sys.argv[2:]:
            continue
        y=sign*.95
        subprocess.run(model+['-f',str(sdf),'-x','-0.35','-y',str(y),'-z','0.4'],check=True)
        try:
            for _ in range(12):
                time.sleep(.25)
                xyz=subprocess.check_output(model+['-p'],text=True).split()[:3]
                try:
                    if len(xyz)==3 and np.allclose(list(map(float,xyz)),[-.35,y,.4]):
                        break
                except ValueError:
                    pass
            else:
                raise RuntimeError(f'Model pose unavailable: {xyz}')
            subprocess.run([sys.executable,'study06_collect.py',str(root),name,'dual'],check=True)
        finally:
            subprocess.run(model+['-d'],check=True)
