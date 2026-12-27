"""Probe map specificity with known and revisited images, no motion."""
from pathlib import Path
import sys,os,struct,subprocess,re,json,cv2,numpy as np
def probe(root,source,dest,observation):
    f=root/f'm{source}'/observation
    out=root/'cross'/f'{observation}_{source}_{dest}'
    out.mkdir(parents=True)
    cfg=out/'config.yaml'
    cfg.write_text(Path('study09.yaml').read_text()+f'\nSystem.LoadAtlasFromFile: "{root}/m{dest}/atlas"\n')
    im=cv2.imread(str(f/'final.png'))
    z=np.nan_to_num(np.load(f/'depth.npy'),nan=0.,neginf=0.,posinf=0.)
    payload=struct.pack('d',1.)+im.tobytes()+z.tobytes()
    r,w=os.pipe()
    env=dict(os.environ,LD_LIBRARY_PATH=str(Path.home()/'.local/slam-g0/lib')+':'+os.getenv('LD_LIBRARY_PATH',''))
    with (out/'orb.log').open('w') as fp:
        p=subprocess.Popen(['./study10_orb',str(Path.home()/'ORB_SLAM3/Vocabulary/ORBvoc.txt'),str(cfg),str(w)],
            stdin=subprocess.PIPE,pass_fds=(w,),stdout=fp,stderr=fp,env=env)
        os.close(w)
        p.communicate(input=payload,timeout=100)
    with os.fdopen(r) as stream:lines=stream.read().splitlines()
    log=(out/'orb.log').read_text(errors='replace')
    tracks=re.findall(r'TRACK (\S+) (\d+) (\d+) (\d+) (\d+)',log)
    assert tracks and lines[0]=='READY' and p.returncode in (0,6)
    ok=len(lines)>1 and tracks[-1][1]=='2' and 'Relocalized!!' in log
    data=dict(frame=observation,source=source,destination=dest,matched=int(ok),inliers=int(tracks[-1][3]),code=p.returncode)
    (out/'result.json').write_text(json.dumps(data))
    print(data,flush=True)
if __name__=='__main__':
    for s in range(3):
        for d in range(3):probe(Path(sys.argv[1]),s,d,sys.argv[2])
