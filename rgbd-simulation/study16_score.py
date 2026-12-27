"""Audit acquisition and measurements, then score. Truth is confined to evaluation."""
from study16_model import *
from study16_imu import sample
def nearest(a,t):
    row=a[np.argmin(abs(a[:,0]-t))]
    assert abs(row[0]-t)<.08
    return row
from pathlib import Path
import json,cv2,csv
R=Path('runs/study16')
def load(f):return json.loads(f.read_text())
def save(name,rows):
    with (R/(name+'.csv')).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
def read(name):return list(csv.DictReader((R/(name+'.csv')).open()))
def avg(v):
    a=[x for x in v if x is not None]
    return float(np.mean(a)) if a else None
def assess(out,gt,target):
    d=delta(np.array(out['pose']),gt)
    pos=1000*np.linalg.norm(d[:2]);deg=abs(np.degrees(d[2]))
    mm=None if out['memory'] is None else 1000*np.linalg.norm(out['memory']-target)
    ok=mm is not None and mm<=100
    pose=pos<=150 and deg<=5
    return dict(state=out['state'],wv=out['weights'][0],ww=out['weights'][1],
        wi=out['weights'][2],pos=pos,deg=deg,mem_mm=mm,valid=int(ok),
        write=int(out['write']),bad=int(out['write'] and not ok),
        pose_ok=int(pose),joint=int(pose and ok),fresh=int(pose and ok and out['write']))
def collect(folder):
    tag=folder.name;info=load(folder/'scene.json');i=info['layout']
    gt=np.loadtxt(folder/'truth.csv',delimiter=',')
    enc=np.loadtxt(folder/'encoder.csv',delimiter=',')
    imu_data=np.loadtxt(folder/'imu.csv',delimiter=',')
    target=np.array([info['x'],info['y']])
    old=None;model=Filter(i);frames=[]
    for j in range(5):
        f=R/'input'/f'{tag}_{j}';log=R/'log'/f.name/str(i)
        rec=load(f/'output.json');a=load(log/'result.json')
        assert a['destination']==i and a['frame']==f.name
        if a['matched']:assert 'Relocalized!!' in (log/'orb.log').read_text(errors='replace')
        p=a['pose']
        if p is not None and j==2:p=[p[0],p[1]+.35,p[2]]
        if j==3:p=None
        assert p==rec['used']
        t=rec['t'];truth=nearest(gt,t)[1:4];w=np.array(rec['wheel'])
        assert np.linalg.norm(nearest(enc,t)[3:]-w)<.03
        imu=sample(imu_data[:rec['count']],rec['start'],t)
        assert imu==rec['imu']
        boxes=detect(cv2.imread(str(f/'final.png')),np.load(f/'depth.npy'))
        result=model.update(p,a['inliers'],w,imu,boxes)
        assert result==rec['result']
        data=dict(tag=tag,mode='wait' if tag.startswith('wait') else 'active',
            scene=i,mu=info['mu'],repeat=int(tag[-1]),step=j,t=t,
            matched=a['matched'],nimu=imu['n'],sync_ms=1000*imu['sync'],
            drift=imu['drift'],nbox=len(boxes))
        if j:
            prev,w0,t0=old
            true_w=advance(prev,w0,w)
            true_i=advance(prev,np.zeros(3),np.array(imu['inc']))
            ew=distance(true_w,truth);ei=distance(true_i,truth)
            data.update(dt=t-t0,turn=abs(np.degrees(wrap(truth[2]-prev[2]))),
                wheel_gap=ew,imu_gap=ei,wheel_fault=int(ew>.16),
                imu_fault=int(ei>.16),vision_fault=int(j==2),
                wheel_mm=1000*np.linalg.norm(true_w[:2]-truth[:2]),
                imu_mm=1000*np.linalg.norm(true_i[:2]-truth[:2]))
        old=truth,w,t
        frames.append((data,a,w,imu,boxes,truth,target,assess(result,truth,target)))
    return frames
def summary(q):
    return dict(n=len(q),pos=avg(a['pos'] for a in q),deg=avg(a['deg'] for a in q),
        mem=avg(a['mem_mm'] for a in q),**{k:sum(a[k] for a in q)
        for k in ['write','bad','pose_ok','valid','joint','fresh']})
def audit():
    cache={d.name:collect(d) for d in sorted((R/'worlds').glob('*'))}
    assert len(cache)==54
    rows=[dict(**q[0],**q[-1]) for seq in cache.values() for q in seq[1:]]
    save('online',rows)
    grouped=[]
    for mode in ['active','wait','paired_active']:
        z=[a for a in rows if (a['mode']==mode if mode!='paired_active' else
                               a['mode']=='active' and a['repeat']==0)]
        for j in range(1,5):
            q=[a for a in z if a['step']==j]
            grouped.append(dict(mode=mode,step=j,**summary(q),turn=avg(a['turn'] for a in q),
                dt=avg(a['dt'] for a in q),imu_mm=avg(a['imu_mm'] for a in q),
                wheel_mm=avg(a['wheel_mm'] for a in q)))
    save('stages',grouped)
    return cache
if __name__=='__main__':audit()
