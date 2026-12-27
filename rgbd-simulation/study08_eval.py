"""Offline scoring. Compare action policies and replay pose ablations."""
import csv,json,sys,math
from pathlib import Path
import numpy as np
from study08_vision import identify,select,estimate,rot,landmark,detect,choose
import cv2
cv2.setNumThreads(1)
def save(f,rows):
    with f.open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def assess(folder):
    d=json.loads((folder/'result.json').read_text())
    truth=np.loadtxt(folder/'truth.csv',delimiter=',')
    enc=np.loadtxt(folder/'encoder.csv',delimiter=',')
    def pose(rec):
        t=rec['time']
        assert min(abs(truth[:,0]-t))<.06
        return np.array([np.interp(t,truth[:,0],x) for x in truth[:,1:].T])
    def status(rec,answer):
        if answer is None:return 'reject',None
        T=pose(rec)
        actual=T[:2]+rot(T[2])@rec['boxes'][answer['index']]
        err=1000*np.linalg.norm(np.array(answer['xy'])-[10,0])
        if np.linalg.norm(actual-[10,0])>.20:return 'wrong_id',err
        return ('correct' if err<=100 else 'bad_position'),err
    for key in ['initial','blocked','final','retry']:
        if not (folder/(key+'.png')).exists():continue
        rec=d[{'final':'first_attempt','retry':'final'}.get(key,key)]
        rgb=cv2.imread(str(folder/(key+'.png')))
        z=np.load(folder/(key+'.npy'))
        assert np.allclose(detect(rgb,z),rec['boxes'])
        v=landmark(rgb,z)
        assert (v is None and rec['visual'] is None) or np.allclose(v,rec['visual'])
        if key=='blocked' and d['policy']!='fixed' and d['early'] is None:
            assert choose(rgb)==d['direction']
    init=d['initial'];last=d['final']
    passed=bool(truth[:,1].max()>3.8 and abs(truth[np.argmin(abs(truth[:,1]-3.5)),2])<.65)
    route=np.linalg.norm(np.diff(truth[:,1:3],axis=0),axis=1).sum()
    initial_error=np.linalg.norm(np.array(init['wheel'][:2])-pose(init)[:2])
    common=dict(run=folder.name,policy=d['policy'],pair=d['index'],mu=d['mu'],gap=d['gap'],
        side=d['side'],direction=d['direction'],passed=int(passed),travel_m=route,
        duration_s=last['time']-enc[0,0],review_s=last['time']-d['blocked']['time'],
        wheel_error_initial_mm=initial_error*1000,
        wheel_error_final_mm=1000*np.linalg.norm(np.array(last['wheel'][:2])-pose(last)[:2]),
        retry=int(last['time']!=d['first_attempt']['time']),landmark=int(last['visual'] is not None))
    rows=[]
    for mode in ['wheel','visual','fused','robust']:
        p=estimate(init,mode)
        first=identify(init['boxes'],d['policy'])
        memory=p[:2]+rot(p[2])@first
        block=select(d['blocked'],memory,mode)
        answer=select(last,memory,mode)
        if mode==('robust' if d['policy']=='robust' else 'fused'):
            assert block==d['early'] and answer==d['answer']
        early,_=status(d['blocked'],block)
        final,error=status(last,answer)
        rows.append(dict(**common,mode=mode,blocked=early,final=final,error_mm=error,
                         success=int(passed and early=='reject' and final=='correct')))
    return rows

def evaluate(root):
    rows=[]
    for f in sorted(root.glob('*/result.json')):
        rows.extend(assess(f.parent))
    save(root/'decisions.csv',rows)
    summary=[]
    for policy in ['fixed','active','smooth','robust']:
        for mode in ['wheel','visual','fused','robust']:
            for mu in [0,.85,.105]:
                group=[x for x in rows if x['mode']==mode and x['policy']==policy and (not mu or x['mu']==mu)]
                if not group:continue
                mean=lambda k:np.mean([x[k] for x in group])
                errors=[x['error_mm'] for x in group if x['final']=='correct']
                summary.append(dict(policy=policy,mode=mode,mu=mu or 'all',n=len(group),
                    pass_door=sum(x['passed'] for x in group),blocked_reject=sum(x['blocked']=='reject' for x in group),
                    correct=sum(x['final']=='correct' for x in group),joint=sum(x['success'] for x in group),
                    wrong_id=sum(x['final']=='wrong_id' for x in group),bad_position=sum(x['final']=='bad_position' for x in group),
                    unanswered=sum(x['final']=='reject' for x in group),mean_mm=np.mean(errors) if errors else None,
                    initial_mm=mean('wheel_error_initial_mm'),travel_m=mean('travel_m'),duration_s=mean('duration_s')))
    save(root/'summary.csv',summary)
    online=[x for x in rows if x['mode']==('robust' if x['policy']=='robust' else 'fused')]
    save(root/'online.csv',online)
    def mapping(p):return {r['pair']:r for r in online if r['policy']==p}
    stats=[]
    for a,b in [('active','fixed'),('smooth','active'),('smooth','fixed'),('robust','smooth'),('robust','active'),('robust','fixed')]:
        A,B=mapping(a),mapping(b)
        pairs=sorted(A.keys()&B.keys())
        if not pairs:continue
        diff=np.array([A[i]['success']-B[i]['success'] for i in pairs])
        wins=sum(diff>0);loss=sum(diff<0);n=int(wins+loss)
        p=min(1,2*sum(math.comb(n,k) for k in range(int(min(wins,loss))+1))/2**n)
        stats.append(dict(a=a,b=b,pairs=len(pairs),wins=wins,losses=loss,ties=len(pairs)-n,
                          rate_change=diff.mean(),exact_mcnemar_p=p))
    if stats:save(root/'paired.csv',stats)
if __name__=='__main__':evaluate(Path(sys.argv[1]))
