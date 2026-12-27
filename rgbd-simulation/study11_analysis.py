"""Paired summaries, coordinate-frame diagnostics, and cross-map negative controls."""
from pathlib import Path
import sys,csv,json,math,itertools
import numpy as np
from study11_eval import save
def read(f):
    with f.open() as fp:return list(csv.DictReader(fp))
def paired(a,b):
    d=np.array(b)-np.array(a)
    w=int((d>0).sum());l=int((d<0).sum());n=w+l
    p=min(1.,2*sum(math.comb(n,k) for k in range(min(w,l)+1))/2**n)
    return dict(pairs=len(d),wins=w,losses=l,ties=len(d)-n,delta=float(d.mean()),p=p)
def analyze(root):
    tables=[read(f/'sessions.csv') for f in (root,root/'aligned')]
    assert all(len(t)==24 for t in tables)
    keys=lambda t:[(r['scene'],r['yaw'],r['event'],r['changed']) for r in t]
    assert keys(tables[0])==keys(tables[1])
    results=[];metrics=[];replay=[]
    for version,folder,t in zip(['base','aligned'],[root,root/'aligned'],tables):
        for r in t:
            d=folder/('m'+r['scene'])/('v'+r['changed']+'_'+r['yaw'])
            trace=d/'trajectory.csv'
            if not trace.stat().st_size:continue
            tr=np.loadtxt(trace,delimiter=',',ndmin=2);tr=tr[tr[:,1]==2]
            if len(tr)<2:continue
            a=tr[0,4]-tr[0,8];c,s=np.cos(a),np.sin(a)
            visual=np.diff(tr[:,2:4],axis=0)
            wheel=np.diff(tr[:,6:8],axis=0)
            raw=np.linalg.norm(visual-wheel,axis=1)
            aligned=np.linalg.norm(visual-wheel@np.array([[c,s],[-s,c]]),axis=1)
            replay.append(dict(version=version,scene=r['scene'],yaw=r['yaw'],changed=r['changed'],
                raw_max_m=max(raw),aligned_max_m=max(aligned),jump=r['result']=='jump'))
        for limit in (50,75,100,125,150):
            ok=sum(int(r['nav']) and int(r['state_ok']) and
                  (r['event'] in ('hidden','absent') or bool(r['object_mm']) and float(r['object_mm'])<=limit) for r in t)
            metrics.append(dict(version=version,limit_mm=limit,passed=ok,total=len(t)))
        for key in ('first','nav','joint'):
            a=[int(r[key]) for r in t if r['changed']=='0']
            b=[int(r[key]) for r in t if r['changed']=='1']
            results.append(dict(test=version+'_changed_vs_original',metric=key,**paired(a,b)))
    for key in ('nav','joint'):
        results.append(dict(test='aligned_vs_base',metric=key,**paired(*[[int(r[key]) for r in t] for t in tables])))
    save(root/'tests.csv',results);save(root/'motion_check.csv',replay);save(root/'sensitivity.csv',metrics)
    cross=[json.loads(f.read_text()) for f in sorted((root/'cross').glob('*/result.json'))]
    assert len(cross)==18
    save(root/'cross.csv',cross)
    ranks=[]
    for name in ('map','v1_0'):
        for i in range(3):
            case=[x for x in cross if x['source']==i and x['frame']==name]
            best=max(case,key=lambda x:x['inliers'])
            ranks.append(dict(frame=name,source=i,chosen=best['destination'],right=int(best['destination']==i and best['matched']),
                        other_accepts=sum(x['matched'] for x in case if x['destination']!=i)))
    save(root/'rank.csv',ranks)
if __name__=='__main__':analyze(Path(sys.argv[1]))
