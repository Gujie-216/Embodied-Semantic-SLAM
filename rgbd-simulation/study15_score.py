"""Score frozen runs. No scoring truth is supplied to the estimator."""
import csv,json,cv2,math,sys
from study15_model import *
R=Path('runs/study15')
methods=['raw','visual','wheel','fixed','adaptive']
def load(f):return json.loads(f.read_text())
def save(name,rows):
    with (R/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def read(name):return list(csv.DictReader((R/(name+'.csv')).open()))
def nearest(a,t):
    row=a[np.argmin(abs(a[:,0]-t))]
    assert abs(row[0]-t)<.08
    return row
def assess(x,gt,info):
    pos=yaw=box=None
    if x:
        d=delta(np.array(x['pose']),gt)
        pos=1000*np.linalg.norm(d[:2]);yaw=abs(np.degrees(d[2]))
        if x['point'] is not None:
            box=1000*np.linalg.norm(np.array(x['point'])-[info['x'],info['y']])
    passed=pos is not None and pos<=150 and yaw<=5
    return dict(mm=pos,deg=yaw,box=box,pose_ok=int(passed),
                joint=int(passed and box is not None and box<=100))
def collect(tag):
    out=R/'worlds'/tag
    info=load(out/'scene.json');i=info['layout']
    gt=np.loadtxt(out/'truth.csv',delimiter=',')
    enc=np.loadtxt(out/'encoder.csv',delimiter=',')
    model=Estimator(i)
    last=None
    for j in range(5):
        f=R/'input'/f'{tag}_{j}'
        log=R/'log'/f.name/str(i)
        rec=load(f/'output.json');a=load(log/'result.json')
        assert a['frame']==f.name and a['destination']==i
        if a['matched']:assert 'Relocalized!!' in (log/'orb.log').read_text(errors='replace')
        t=rec['t'];truth=nearest(gt,t)[1:4];w=np.array(rec['wheel'])
        assert np.linalg.norm(w-nearest(enc,t)[3:])<.025
        boxes=detect(cv2.imread(str(f/'final.png')),np.load(f/'depth.npy'))
        pred,diag=model.update(a['pose'],a['inliers'],w,boxes)
        assert pred==rec['estimates'] and diag==rec['diag']
        key=dict(tag=tag,scene=i,mu=info['mu'],side=int(tag.split('_')[2][1:]),
                 repeat=int(tag[-1]),step=j)
        if j:
            prev,old=last
            diff=delta(advance(prev,old,w),truth)
            travel=np.linalg.norm(truth[:2]-prev[:2])
            odo=np.linalg.norm(w[:2]-old[:2])
            slip=np.linalg.norm(diff[:2])
            motion=dict(**key,t=t,x=truth[0],y=truth[1],yaw_deg=np.degrees(truth[2]),
                turn_deg=np.degrees(wrap(truth[2]-prev[2])),wheel_m=odo,body_m=travel,
                mismatch_m=slip,heading_gap_deg=abs(np.degrees(diff[2])),
                label=int(slip>.15),matched=a['matched'],inliers=a['inliers'],
                residual=diag.get('residual'),gain=diag.get('gain'),
                alarm=int(diag['residual']>.15) if diag else None)
        else:motion=None
        last=truth,w
        yield key,a,w,boxes,truth,info,pred,motion
def mean(values):
    v=[x for x in values if x is not None]
    return float(np.mean(v)) if v else None
def stats(rows):
    pos=[a['mm'] for a in rows if a['mm'] is not None]
    return dict(n=len(rows),located=len(pos),pos=mean(pos),
        p95=np.percentile(pos,95) if pos else None,yaw=mean(a['deg'] for a in rows),
        boxes=sum(a['box'] is not None for a in rows),box=mean(a['box'] for a in rows),
        pose_ok=sum(a['pose_ok'] for a in rows),joint=sum(a['joint'] for a in rows))
def run():
    frames=[];moves=[];runs=[];cache={}
    for f in sorted((R/'worlds').glob('m*')):
        seq=list(collect(f.name));cache[f.name]=seq
        for key,a,w,boxes,truth,info,pred,motion in seq:
            if motion:moves.append(motion)
            for m in methods:
                frames.append(dict(**key,method=m,**assess(pred.get(m),truth,info)))
        for m in methods:
            rows=[x for x in frames if x['tag']==f.name and x['method']==m and x['step']]
            runs.append(dict(tag=f.name,method=m,**stats(rows)))
    assert len(cache)==48 and len(moves)==192
    save('frames',frames);save('motion',moves);save('routes',runs)
    summary=[];slip=[]
    for field,values in [('all',[0]),('mu',[.85,.20,.06,.012]),('step',range(1,5)),
                         ('scene',range(3)),('repeat',range(2))]:
        for v in values:
            group=lambda a:field=='all' or a[field]==v
            for m in methods:
                rows=[a for a in frames if a['step'] and a['method']==m and group(a)]
                summary.append(dict(group=field,value=v,method=m,**stats(rows)))
            q=[a for a in moves if group(a)]
            z=[a for a in q if a['alarm'] is not None]
            slip.append(dict(group=field,value=v,n=len(q),valid=len(z),
                wheel=mean(a['wheel_m'] for a in q),body=mean(a['body_m'] for a in q),
                gap=mean(a['mismatch_m'] for a in q),turn=mean(abs(a['turn_deg']) for a in q),
                gain=mean(a['gain'] for a in q),positive=sum(a['label'] for a in q),
                **{k:sum(a['label']==y and a['alarm']==p for a in z)
                   for k,y,p in [('tp',1,1),('tn',0,0),('fp',0,1),('fn',1,0)]}))
    save('summary',summary);save('slip',slip)
    tests=[]
    for m in methods[:-1]:
        for metric in ['pos','joint']:
            pairs=[]
            for tag in cache:
                a,b=[next(r for r in runs if r['tag']==tag and r['method']==k)[metric]
                     for k in (m,'adaptive')]
                if a is not None and b is not None:pairs.append(a-b if metric=='pos' else b-a)
            win=sum(x>0 for x in pairs);loss=sum(x<0 for x in pairs);n=win+loss
            p=min(1,2*sum(math.comb(n,j) for j in range(min(win,loss)+1))/2**n)
            tests.append(dict(ref=m,metric=metric,win=win,loss=loss,tie=len(pairs)-n,
                              mean_improvement=mean(pairs),p_sign=p))
    save('tests',tests)
    return cache
if __name__=='__main__':run()
