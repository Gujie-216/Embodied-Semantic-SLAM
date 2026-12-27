from pathlib import Path
import numpy as np,json,csv
from scipy.stats import binomtest
modes='origin clean unchecked fault common consensus repeat persistent'.split()
def save(n,r):
    with open(n+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=r[0]);w.writeheader();w.writerows(r)
def read(d):return json.loads(d.read_text())
def evaluate(d):
    a=read(d/'run.json');ev=a['events'];mode=d.name
    t=np.loadtxt(d/'truth.csv',delimiter=',')
    idx,time=a['start'];end=ev[-1];path=t[idx:end['idx']+1,1:3]
    goal=np.array(a['goal']);looks=[x for x in ev if x['label'].startswith('look')]
    arr=next((x for x in ev if x['label']=='arrival'),None)
    def ok(x):
        return int(x is not None and 'tall' in x['obs'] and
                   .8<=np.linalg.norm(t[x['idx'],1:3]-goal)<=1.3)
    err=angle=None
    if a.get("timeout") and mode in ('common','persistent'):
        from geometry import fit
        e=next(x for x in reversed(looks) if "injected" in x)
        M=read(Path("maps")/(d.parent.name+".json"))["landmarks"]
        pos,R,_=fit(e["injected"],M)
        a.update(estimate=pos,yaw=np.arctan2(R[1,0],R[0,0]),idx=e["idx"])
    if 'estimate' in a:
        g=t[a['idx']]
        err=np.linalg.norm(g[1:3]-a['estimate'])
        angle=abs(np.degrees(np.angle(np.exp(1j*(a['yaw']-g[3])))))
    return dict(mode=mode,seed=int(d.parent.name),x=t[idx,1],y=t[idx,2],
        yaw=np.degrees(t[idx,3]),looks=len(looks),injected=sum('injected' in x for x in looks),
        rejected=sum(x.get('residual',0)>=.1 and mode!='unchecked' for x in looks),
        timeout=int(a.get('timeout',False)),located=int(err is not None and err<=.15 and angle<=5),
        err=err,angle=angle,via=int(a.get('waypoint') is not None),direct=ok(arr),
        success=ok(end) if end['label']=='final' else 0,
        gap=np.linalg.norm(path[-1]-goal),min_center=np.linalg.norm(path-a['obstacle'],axis=1).min(),
        path=np.linalg.norm(np.diff(path,axis=0),axis=1).sum(),seconds=end['time']-time)
def main():
    a=[];summary=[];pairs=[]
    for m in modes:
        z=[evaluate(Path('raw')/str(i)/m) for i in range(12)]
        a+=z;r=dict(mode=m,n=len(z))
        for k in 'injected rejected timeout located via direct success'.split():r[k]=sum(x[k] for x in z)
        r['estimates']=sum(x['err'] is not None for x in z)
        for k in 'err angle looks gap path seconds'.split():
            v=[x[k] for x in z if x[k] is not None];r[k]=np.mean(v) if v else ''
        summary.append(r)
    for m,n in [('clean','origin'),('fault','unchecked'),('consensus','common'),('repeat','clean'),('persistent','consensus')]:
        for k in ['direct','success']:
            x=np.array([r[k] for r in a if r['mode']==m])
            y=np.array([r[k] for r in a if r['mode']==n])
            w=int(sum(x>y));l=int(sum(y>x))
            pairs.append(dict(method=m,reference=n,metric=k,wins=w,losses=l,
                p=binomtest(w,w+l).pvalue if w+l else 1.))
    save('trials',a);save('summary',summary);save('paired',pairs)
if __name__=='__main__':main()
