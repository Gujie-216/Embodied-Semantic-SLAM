from experiment import *
def follow(seed):
    rng=np.random.default_rng(23000+seed)
    blocks=source(Path(f'raw/m{seed%3}r{seed%4}'))
    rows=[]
    for scene in ['slow','steady','eight','step','noisy']:
        angle=rng.uniform(-np.pi,np.pi)
        direction=np.array([np.cos(angle),np.sin(angle)])
        monitors=[Monitor(),Monitor()];active=[False,False]
        logs=[[],[]];back=[];alarm=[[],[]];truth=[]
        for j in range(24):
            e,o,z,gt,b=blocks[rng.integers(4)]
            inside=5<=j<19
            size=dict(slow=.005*(j-4),steady=.04,eight=.08,step=.16,noisy=0)[scene] if inside else 0
            scale=2.8 if inside and scene=='noisy' else 1.
            e=e+rng.normal(size=e.shape)*[.005,.005,.002]*scale
            o=o+rng.normal(0,.008*scale,o.shape)
            z=z+rng.normal(size=3)*[.004,.004,.002]*scale
            z[:2]+=direction*size
            base=fit(e,o,{})
            delta,sigma=evidence(e,o,base,z)
            back.append((base[-1],gt,center(base,o),b));truth.append(size>0)
            soft=None
            for k in range(2):
                # Use only current measurements, never the known fault schedule.
                if k and active[k] and np.linalg.norm(delta[:2])/sigma<2 and abs(delta[2])<.07:
                    monitors[k]=Monitor()
                ins,win,acc,w,_,_=monitors[k].step(delta,sigma)
                flag=ins or win or acc
                if flag and not active[k]:
                    u=max(0,j-4);logs[k][u:j]=back[u:j]
                if not flag and soft is None:
                    p=solve_one(e,o,z,base,w);soft=(p[-1],gt,center(p,o),b)
                logs[k].append(back[-1] if flag else soft)
                alarm[k].append(flag);active[k]=flag
        for k in range(2):
            y=np.array(truth);f=np.array(alarm[k])
            rows.append(dict(seed=seed,scene=scene,reset=k,tp=sum(f&y),
                fp=sum(f&~y),final=path_error(logs[k])[0][-1]))
    return rows
if __name__=='__main__':
    with ProcessPoolExecutor(5) as pool:rows=sum(pool.map(follow,range(30)),[])
    save('release',rows)
    for s in ['slow','steady','eight','step','noisy']:
        for k in range(2):
            a=[r for r in rows if r['scene']==s and r['reset']==k]
            print(s,k,sum(x['tp'] for x in a),sum(x['fp'] for x in a),np.mean([x['final'] for x in a]))
