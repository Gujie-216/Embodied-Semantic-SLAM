"""Test the archived atlas on a saved image; no simulator or motion needed."""
from pathlib import Path
import os,sys,struct,subprocess
import numpy as np
import cv2
r=Path(sys.argv[1])
f=r/'angles'/'15'
env=dict(os.environ,LD_LIBRARY_PATH=str(Path.home()/'.local/slam-g0/lib')+':'+os.getenv('LD_LIBRARY_PATH',''))
rgb=cv2.imread(str(f/'view.png'))
depth=np.nan_to_num(np.load(f/'depth.npy'),nan=0.,posinf=0.,neginf=0.)
raw=struct.pack('d',1.)+rgb.tobytes()+depth.tobytes()
with (r/'check.log').open('w') as log:
    read,write=os.pipe()
    proc=subprocess.Popen(['./study10_orb',str(Path.home()/'ORB_SLAM3/Vocabulary/ORBvoc.txt'),
        str(f/'config.yaml'),str(write)],env=env,pass_fds=(write,),stdin=subprocess.PIPE,stdout=log,stderr=log)
    os.close(write)
    proc.communicate(input=raw,timeout=90)
    with os.fdopen(read) as stream:lines=stream.read().splitlines()
assert proc.returncode==0 and lines[0]=='READY'
pose=np.fromstring(lines[1],sep=' ')
assert pose[0]==2 and np.linalg.norm(pose[1:3]-[1.35,-.08])<.15
assert abs(pose[3]-np.radians(15))<np.radians(5)
assert 'Relocalized!!' in (r/'check.log').read_text()
print('Saved 15 degree image matched the archived map',pose)
