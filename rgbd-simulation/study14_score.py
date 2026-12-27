"""Recover commands and estimators from the saved input. Truth is only read here."""
from study14_model import *
import csv,json,math,cv2,sys
R=Path('runs/study14')
methods=['raw','fixed','scale','local','fusion']
def read(f):return json.loads(f.read_text())
def save(name,rows):
    with (R/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def audit(ctrl,i,c,r):
    tag=(ctrl+'_' if ctrl!='fusion' else '')+f'm{i}_c{c}_r{r}'
    out=R/'worlds'/tag
    info=read(out/'scene.json')
    truth=np.loadtxt(out/'truth.csv',delimiter=',')
    model=Model(i)
    rows=[]
    for j in range(5):
        name=tag+f'_{j}'
        f=R/'input'/name
        output=read(f/'output.json')
        log=R/'log'/name/str(i)
        a=read(log/'result.json')
        assert a['frame']==name and a['destination']==i
        if a['matched']:assert 'Relocalized!!' in (log/'orb.log').read_text(errors='replace')
        t=output['t']
        time,x,y,b=truth[np.argmin(abs(truth[:,0]-t))]
        assert abs(time-t)<.1
        est=model.update(a['pose'],np.array(output['wheel']),
                         cv2.imread(str(f/'final.png')),np.load(f/'depth.npy'))
        assert est==output['estimates']
        step=.9 if j<3 else 0.
        if j==3 and est:step=float(np.clip(6.50-est[ctrl]['pose'][0],0,.95))
        assert abs(step-output['next_step'])<1e-8
        for m in methods:
            pos=yaw=obj=dx=None
            if est:
                u,v,w=est[m]['pose']
                dx=(u-x)*1000
                pos=1000*math.hypot(u-x,v-y)
                yaw=abs(math.degrees(math.remainder(w-b,2*math.pi)))
                p=est[m]['point']
                if p:obj=1000*math.hypot(p[0]-info['x'],p[1]-info['y'])
            passed=pos is not None and pos<=150 and yaw<=5
            rows.append(dict(ctrl=ctrl,scene=i,changed=c,start=r,step=j,method=m,
                t=t,x=x,y=y,yaw=b,inliers=a['inliers'],dx_mm=dx,pos_mm=pos,deg=yaw,
                box_mm=obj,pose_ok=int(passed),joint=int(passed and obj is not None and obj<=100),
                strict=int(passed and pos<=50 and obj is not None and obj<=50),
                command=step,stop_mm=1000*abs(x-6.5) if j==4 else None))
        if j==3 and not est:break
    return rows
def stats(rows):
    p=[r['pos_mm'] for r in rows if r['pos_mm'] is not None]
    o=[r['box_mm'] for r in rows if r['box_mm'] is not None]
    avg=lambda x:round(float(np.mean(x)),4) if x else None
    return dict(n=len(rows),located=len(p),boxes=len(o),pos=avg(p),
        p95=round(float(np.percentile(p,95)),4) if p else None,box=avg(o),
        pose_ok=sum(r['pose_ok'] for r in rows),joint=sum(r['joint'] for r in rows),
        strict=sum(r['strict'] for r in rows))
def score():
    rows=[];ends=[];summary=[]
    for ctrl in ['fusion','raw','scale']:
        for i in range(3):
            for c in range(2):
                for r in range(3):
                    run=audit(ctrl,i,c,r)
                    rows+=run
                    last=next(a for a in run if a['step']==run[-1]['step'] and a['method']==ctrl)
                    done=last['step']==4
                    hit=done and last['stop_mm']<=50
                    ends.append(dict(ctrl=ctrl,scene=i,changed=c,start=r,done=int(done),
                        x=last['x'],stop_mm=last['stop_mm'],stop_ok=int(hit),
                        joint_stop=int(hit and last['joint']),box_mm=last['box_mm']))
        for m in methods:
            z=[r for r in rows if r['ctrl']==ctrl and r['method']==m and r['step']<4]
            for k,n in [('all',1),('step',4),('scene',3),('changed',2)]:
                for v in range(n):
                    a=z if k=='all' else [r for r in z if r[k]==v]
                    summary.append(dict(ctrl=ctrl,method=m,group=k,value=v,**stats(a)))
    save('frames',rows);save('summary',summary);save('stops',ends)
    paired=[]
    for i in range(3):
        for c in range(2):
            for r in range(3):
                key=dict(scene=i,changed=c,start=r)
                match=lambda a:all(a[k]==v for k,v in key.items())
                q=[a for a in rows if match(a) and a['ctrl']=='fusion' and a['step']<4]
                for m in methods:
                    key[m]=stats([a for a in q if a['method']==m])['pos']
                for a in ends:
                    if (a['scene'],a['changed'],a['start'])==(i,c,r):
                        key[a['ctrl']+'_stop']=a['stop_mm']
                paired.append(key)
    save('paired',paired)
    tests=[]
    for a,b in [('raw','fusion'),('fixed','fusion'),('scale','fusion'),
                ('local','fusion'),('raw_stop','fusion_stop'),('raw_stop','scale_stop'),('fusion_stop','scale_stop')]:
        d=np.array([q[a]-q[b] for q in paired if q[a]!=None and q[b]!=None])
        wins=int(sum(d>0));loss=int(sum(d<0));n=wins+loss
        p=min(1,2*sum(math.comb(n,j) for j in range(min(wins,loss)+1))/2**n)
        tests.append(dict(ref=a,test=b,n=len(d),better=wins,worse=loss,
            mean_reduction_mm=np.mean(d),p_sign=p))
    save('tests',tests)
    for a in summary:
        if a['group']=='all':print(a)
    for ctrl in ['fusion','raw','scale']:
        q=[a for a in ends if a['ctrl']==ctrl]
        print(ctrl,np.mean([a['stop_mm'] for a in q if a['done']]),
              sum(a['stop_ok'] for a in q),sum(a['joint_stop'] for a in q))
if __name__=='__main__':score()
