from pathlib import Path
import json,cv2,numpy as np
from study17_geo import align,rot
from study08_vision import FX
cv2.setNumThreads(1)
def observe(d,ref,i):
    h=json.loads((d/'frame.json').read_text())['heading']
    s=np.load(d/'scan.npy')
    pose,q=align(s,ref,i,[5.1,0,h])
    b,g,r=cv2.split(cv2.imread(str(d/'final.png')))
    z=np.load(d/'depth.npy')
    def locate(mask):
        v,u=np.where(mask & (g>100)&(b<35)&np.isfinite(z))
        if len(u)<400 or u.min()<2 or u.max()>637:return None
        depth=z[v,u]
        xy=np.median(np.c_[depth,depth*(319.5-u)/FX],axis=0)
        return (pose[:2]+rot(pose[2])@xy).tolist()
    # Keep a horizontal depth profile for visibility tests.
    rays=np.nanmedian(z[230:250],axis=0)
    return dict(p=pose.tolist(),q=q,h=h,green=locate(r<35),
                yellow=locate(r>100),z=np.nan_to_num(rays,posinf=0).tolist())
if __name__=='__main__':
    for folder in sorted(Path('raw').glob('m*r*')):
        i=int(folder.name[1])
        ref=np.load(f'runs/study17/ref/m{i}/cloud.npy')
        rows=[observe(folder/f'{k}_{j}',ref,i) for k in range(7) for j in range(4)]
        (folder/'obs.json').write_text(json.dumps(rows))
        print(folder,round(min(a['q'] for a in rows),2),
              [(np.round(a['green'],2).tolist() if a['green'] else None,
                np.round(a['yellow'],2).tolist() if a['yellow'] else None) for a in rows[::4]])
