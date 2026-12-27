from graph import *
from policy import Monitor,evidence
from concurrent.futures import ProcessPoolExecutor
MODES=['plain','huber','fixed','constant','instant','window','combined','no_switch','soft_only','adaptive']
SCENES=['clean','slow','steady','flip','step','eight','noisy']
def source(d):
    e,o,l,s=extract(d);t,box=ground(d)
    blocks=[]
    for j in range(0,16,4):
        a=t[j];gt=rel(a,t[j+4])
        b=rot(-a[2])@(box-a[:2])
        blocks.append((e[j:j+4],o[j:j+5],l[j+4],gt,b))
    return blocks
def center(p,o):
    return np.nanmean([a[:2]+rot(a[2])@b for a,b in zip(p,o)],axis=0)
def solve_one(e,o,z,baseline,weight):
    if weight==0:return baseline
    return fit(e,o,{4:z},weight=weight,warm=baseline)
def path_error(seq):
    p=np.zeros(3);t=np.zeros(3);err=[];box=[]
    for move,gt,obj,b in seq:
        box.append(np.linalg.norm(p[:2]+rot(p[2])@obj-t[:2]-rot(t[2])@b))
        p=compose(p,move);t=compose(t,gt)
        err.append(np.linalg.norm(p[:2]-t[:2]))
    return np.array(err),np.array(box)
def session(seed):
    rng=np.random.default_rng(22000+seed)
    d=Path(f'raw/m{seed%3}r{seed%4}')
    blocks=source(d);out=[];events=[]
    angle=rng.uniform(-np.pi,np.pi);direction=np.array([np.cos(angle),np.sin(angle)])
    # Matched perturbations across all scenarios and methods.
    inputs=[]
    for j in range(24):
        e,o,z,g,b=blocks[rng.integers(4)]
        inputs.append((e,o,z,g,b,rng.normal(size=e.shape),
                       rng.normal(size=o.shape),rng.normal(size=3)))
    for scene in SCENES:
        mon=Monitor();constant=Monitor();logs={m:[] for m in MODES};alarms={m:[] for m in MODES}
        truth=[];revisions=0;active=False;undo=[]
        for j,(edges,obs,loop,gt,b,de,do,dz) in enumerate(inputs):
            scale=2.8 if scene=='noisy' and 5<=j<19 else 1.
            e=edges+de*[.005,.005,.002]*scale
            o=obs+do*.008*scale
            size=0.
            if 5<=j<19:
                size=dict(clean=0,slow=.005*(j-4),steady=.04,
                          flip=.06*(-1)**j,step=.16,eight=.08,noisy=0)[scene]
            z=loop+dz*[.004,.004,.002]*scale
            z[:2]+=direction*size
            truth.append(size!=0)
            base=fit(e,o,{})
            delta,sig=evidence(e,o,base,z)
            ins,win,acc,w,avg,cus=mon.step(delta,sig)
            ci,cw,ca,_,_,_=constant.step(delta,.018)
            flag=ins or win or acc
            fixed=np.linalg.norm(delta[:2])>.12 or abs(delta[2])>.07
            plain=solve_one(e,o,z,base,1.)
            hub=fit(e,o,{4:z},loss='huber',warm=base)
            soft=base if flag else solve_one(e,o,z,base,w)
            rejected=[False,False,fixed,ci or cw or ca,ins,ins or win,flag,flag,flag,flag]
            fits=[plain,hub,plain,plain,plain,plain,plain,plain,soft,soft]
            # combined = hard gate without rollback; no_switch = hard gate with rollback.

            for m,stop,p in zip(MODES,rejected,fits):
                if stop:p=base
                logs[m].append((p[-1],gt,center(p,o),b))
                alarms[m].append(stop)
            undo.append((base[-1],gt,center(base,o),b))
            start=j
            if flag and not active:
                start=max(0,j-4)
                for m in ['no_switch','adaptive']:
                    logs[m][start:j]=undo[start:j]
                revisions+=j-start
            active=flag
            if seed==0:
                events.append(dict(scene=scene,j=j,offset=size,sigma=sig,
                    residual=np.linalg.norm(delta[:2]),window=avg,cusum=cus,
                    instant=int(ins),win=int(win),acc=int(acc),alarm=int(flag),
                    weight=0 if flag else w,start=start))
        for m in MODES:
            err,obj=path_error(logs[m])
            f=np.array(alarms[m]);y=np.array(truth)
            out.append(dict(seed=seed,run=d.name,scene=scene,mode=m,
                tp=sum(f&y),fp=sum(f&~y),positive=sum(y),negative=sum(~y),
                delay=int(np.argmax(f&y))-5 if any(f&y) else -1,
                final=err[-1],rmse=np.sqrt(np.mean(err**2)),box=obj.mean(),
                dirty=np.mean(obj>.10),revised=revisions if m in ['adaptive','no_switch'] else 0))
    return out,events
if __name__=='__main__':
    with ProcessPoolExecutor(6) as pool:res=list(pool.map(session,range(30)))
    save('trials',sum([a for a,b in res],[]));save('events',res[0][1])
