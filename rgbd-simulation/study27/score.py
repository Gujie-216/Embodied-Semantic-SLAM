import json,csv
from pathlib import Path
import numpy as np
from scipy.stats import binomtest
def read(f):return json.loads(f.read_text())
def save(f,a):
    with open(f+'.csv','w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=a[0]);w.writeheader();w.writerows(a)
def evaluate(f):
    d=f.parent;e=read(f);events=e['events']
    target=e['target'];goal=np.array(e['items'][target])
    truth=np.loadtxt(d/'truth.csv',delimiter=',')
    start,arrival,end=events[1],events[2],events[-1]
    def distance(event):
        return np.linalg.norm(truth[event['idx'],1:3]-goal)
    traj=truth[start['idx']:end['idx']+1,1:3]
    selected=target
    if d.parent.name=='blind':
        for event in events[2:-1]:
            obs=event['obs']
            if obs:
                selected=min(obs,key=lambda k:np.linalg.norm(obs[k]))
                break
    verified=end['label']=='verify'
    dist=distance(end)
    ok=verified and selected==target and target in end['obs'] and .8<=dist<=1.3
    old=read(d/'map.json');new=read(d/'updated.json') if verified else old
    return dict(scene=e['scene'],seed=e['seed'],mode=d.parent.name,target=target,
        chosen=selected if verified else 'none',success=int(ok),wrong=int(verified and selected!=target),
        missing=int(not verified),stop=int(target in arrival['obs'] and .8<=distance(arrival)<=1.3),
        gap=dist,path=np.linalg.norm(np.diff(traj,axis=0),axis=1).sum(),
        seconds=end['time']-start['time'],recovery=end['time']-arrival['time'],
        scans=sum(x['label'].startswith('scan') for x in events),
        before=np.linalg.norm(np.array(old[target])-goal),after=np.linalg.norm(np.array(new[target])-goal))
if __name__=='__main__':
    a=[evaluate(f) for root in ['raw','blind'] for f in sorted(Path(root).glob('*/episode.json'))]
    print('runs',len(a))
    b=[]
    for mode,scene in sorted(set((z['mode'],z['scene']) for z in a)):
        g=[x for x in a if (x['mode'],x['scene'])==(mode,scene)]
        s=sum(x['success'] for x in g)
        lo,hi=binomtest(s,len(g)).proportion_ci()
        b.append(dict(mode=mode,scene=scene,n=len(g),success=s,lo=lo,hi=hi,
            **{k:sum(x[k] for x in g) for k in ['wrong','missing','stop']},
            **{k:np.mean([x[k] for x in g]) for k in ['gap','path','seconds','recovery','scans','before','after']}))
    save('trials',a);save('summary',b)
    if len(a)==60:
        pairs=[]
        for sc in ['moved','occupied']:
            x,y=[{z['seed']:z['success'] for z in a if z['scene']==sc and z['mode']==m} for m in ['raw','blind']]
            assert x.keys()==y.keys()==set(range(12))
            win=sum(x[k]>y[k] for k in x);loss=sum(x[k]<y[k] for k in x)
            pairs.append(dict(scene=sc,win=win,loss=loss,p=binomtest(win,win+loss).pvalue if win+loss else 1))
        save('paired',pairs)
