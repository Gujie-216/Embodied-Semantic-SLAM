"""Audit raw frames and score at the time of each method's answer."""
from pathlib import Path
from study08_vision import FX
import csv,json,cv2,math
from study17_geo import *
R=Path('runs/study17')
def load(f):return json.loads(f.read_text())
def save(name,rows):
    with (R/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def read(name):return list(csv.DictReader((R/(name+'.csv')).open()))
def avg(xs):
    q=[x for x in xs if x is not None]
    return float(np.mean(q)) if q else None
def frame(f):
    return (cv2.imread(str(f/'final.png')),np.load(f/'depth.npy'),
            np.load(f/'scan.npy'),load(f/'frame.json'))
def label(rgb,z,s):
    c=1 if s==1 else 0
    v,u=np.where((rgb[:,:,c]>100)&(rgb[:,:,2]<35)&(rgb[:,:,1-c]<35)&np.isfinite(z))
    if len(u)<400 or u.min()<2 or u.max()>637:return None
    d=z[v,u]
    return np.median(np.c_[d,d*(319.5-u)/FX],axis=0)
def audit(out):
    d=load(out/'result.json');i=d['i'];tag=d['tag'];ref=R/'ref'/f'm{i}'
    cloud=np.load(ref/'cloud.npy');anchors=load(ref/'memory.json')
    gt=np.loadtxt(out/'truth.csv',delimiter=',')
    def truth(t):
        k=np.argmin(abs(gt[:,0]-t))
        assert abs(gt[k,0]-t)<.09
        return gt[k,1:]
    rgb,z,scan,q=frame(out/'query')
    key=dict(tag=tag,scene=i,cond=d['cond'],fault=d['cond']%2,
             changed=d['cond']//2,side=d['side'],repeat=d['rep'])
    p=np.array(d['base']['pose']);g,ratio=align(scan,cloud,i,p)
    assert np.allclose(g,d['geometry']) and alert(p,g,ratio)==d['alarm']
    assert np.allclose(target(p,rgb,z),d['candidate'])
    for stage in ['start','query']:
        a=load(R/'log'/tag/stage/str(i)/'result.json')
        assert a['destination']==i and a['matched']
    now=np.array([d['truth1'][k] for k in ['x','y']])
    old=np.array([d['truth0'][k] for k in ['x','y']])
    def err(point):return 1000*np.linalg.norm(np.array(point)-now) if point is not None else None
    def score(method,pose,point,t):
        x=truth(t);mm=1000*np.linalg.norm(np.array(pose[:2])-x[:2])
        deg=abs(np.degrees(math.remainder(pose[2]-x[2],math.tau)))
        obj=err(point)
        return dict(**key,method=method,pos=mm,deg=deg,box=obj,
            good=int(obj is not None and obj<=100),joint=int(mm<=150 and deg<=5 and obj is not None and obj<=100))
    rows=[score('three',p,d['base']['memory'],q['t'])]
    flag=d['alarm']
    held=d['rollback'] if flag else d['base']['memory']
    rows.append(score('rollback',p,held,q['t']))
    rows.append(score('geometry',g if flag else p,target(g,rgb,z) if flag else held,q['t']))
    checks=[];verified=False
    def register(scan,h):
        if tag.startswith('yaw_'):return yaw_search(scan,cloud,i,[*g[:2],h])
        return align(scan,cloud,i,[*g[:2],h],search=False)
    for a in d['attempts']:
        sign=a['sign'];im,dep,cloud2,h=frame(out/str(sign))
        pose,r=register(cloud2,h['heading'])
        local=label(im,dep,sign)
        e=None if local is None else np.linalg.norm(pose[:2]+rot(pose[2])@local-anchors[str(sign)])
        assert (e is None and a['error'] is None) or np.isclose(e,a['error'])
        verified=e is not None and e<.12 and r>.42
        checks.append(dict(**key,sign=sign,err_mm=None if e is None else e*1000,
                           accepted=int(verified),coverage=r))
    assert verified==d['verified']
    if flag:
        assert np.allclose(held,d['first']['memory'])
        im,dep,cloud2,h=frame(out/'return')
        pose,r=register(cloud2,h['heading'])
        if verified and r>.42:
            assert np.allclose(pose,d['pose'])
            point=target(pose,im,dep)
            assert np.allclose(point if point is not None else held,d['memory'])
    rows.append(score('one_anchor',p,held,q['t']) if len(checks)>1 else
                score('one_anchor',d['pose'],d['memory'],d['stamp']))
    rows.append(score('full',d['pose'],d['memory'],d['stamp']))
    details=dict(**key,state=d['base']['state'],written=int(d['base']['write']),
        hz=d['imu']['hz'],gap_mm=1000*np.linalg.norm(p[:2]-g[:2]),coverage=ratio,
        alarm=int(flag),verified=int(verified),views=len(checks),seconds=d['stamp']-q['t'],
        move_mm=1000*np.linalg.norm(now-old),before=err(d['base']['memory']),
        held=err(held),after=err(d['memory']),initial=1000*np.linalg.norm(d['first']['memory']-old))
    parts=[]
    for name in ['wall','door','fixed','all','static']:
        pose,r=align(scan,cloud,i,p,name)
        parts.append(dict(**key,subset=name,coverage=r,
            pos_mm=1000*np.linalg.norm(pose[:2]-truth(q['t'])[:2]),
            gap_mm=1000*np.linalg.norm(pose[:2]-p[:2]),alarm=int(alert(p,pose,r))))
    return details,rows,checks,parts
def main():
    events=[];results=[];views=[];parts=[]
    for f in sorted((R/'trials').glob('m*')):
        a,b,c,d=audit(f);events.append(a);results+=b;views+=c;parts+=d
    assert len(events)==48
    save('events',events);save('methods',results);save('anchors',views);save('subsets',parts)
    summary=[]
    for field,values in [('all',[0]),('cond',range(4)),('fault',[0,1]),('changed',[0,1]),('scene',range(3))]:
        for v in values:
            for m in ['three','rollback','geometry','one_anchor','full']:
                q=[x for x in results if x['method']==m and (field=='all' or x[field]==v)]
                summary.append(dict(group=field,value=v,method=m,n=len(q),
                    pos=avg(x['pos'] for x in q),box=avg(x['box'] for x in q),
                    good=sum(x['good'] for x in q),joint=sum(x['joint'] for x in q)))
    save('summary',summary)
    sweep=[]
    for mm in [50,100,150,200,250,300,350,400,450]:
        for mode in ['wall','door','fixed','all','static']:
            q=[x for x in parts if x['subset']==mode]
            sweep.append(dict(limit=mm,subset=mode,pos=avg(x['pos_mm'] for x in q),
               tp=sum(x['fault'] and x['coverage']>=.42 and x['gap_mm']>mm for x in q),
               fp=sum(not x['fault'] and x['coverage']>=.42 and x['gap_mm']>mm for x in q)))
    save('sweep',sweep)
    paired=[]
    for name in ['three','rollback','geometry','one_anchor']:
        for metric in ['joint','box']:
            z={x['tag']:x[metric] for x in results if x['method']==name}
            diff=[(x[metric]-z[x['tag']])*(1 if metric=='joint' else -1)
                  for x in results if x['method']=='full']
            w=sum(a>0 for a in diff);l=sum(a<0 for a in diff);n=w+l
            paired.append(dict(reference=name,metric=metric,better=w,worse=l,ties=len(diff)-n,
                gain=avg(diff),p=min(1,2*sum(math.comb(n,k) for k in range(min(w,l)+1))/2**n)))
    save('paired',paired)
if __name__=='__main__':main()
