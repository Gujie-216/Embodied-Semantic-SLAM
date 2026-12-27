"""Offline reconstruction of the decision trace from saved sensor products."""
from pathlib import Path
from collections import Counter
import numpy as np
from belief import room,track,opposite,measure,update,clearance,wrap
from task import sensor,advance,select
from crosscheck import votes,consistent
from score import read,base,second,evaluate
from PIL import Image

def equal(x,y):
    if isinstance(x,dict):
        assert x.keys()==y.keys()
        for k in x:equal(x[k],y[k])
    else:np.testing.assert_allclose(x,y,rtol=1e-6,atol=1e-7)

def verify(d,i,mode,n):
    a=read(d/'run.json')
    assert (i,mode)==(a['seed'],a['mode'])
    t=np.loadtxt(d/'truth.csv',delimiter=',')
    assert np.isfinite(t).all() and (np.diff(t[:,0])>=0).all()
    initial=np.random.default_rng(3200+i).uniform([-.24,-.25,-.31],[.23,.25,.31])
    if i%4 in [1,2]:initial=opposite(initial)
    z=t[a['start'][0],1:4]
    assert np.linalg.norm(z[:2]-initial[:2])<.004 and abs(wrap(z[2]-initial[2]))<.004
    model=room(i%12,mode)
    M=read(f'maps/{i%12}.json')['landmarks'];M.pop('tall')
    if mode=='prolonged':
        assert a['restored']-a['start'][1]>=60
        for j,(ts,count) in enumerate(a['hold']):
            X=np.load(d/f'hold{j}.npy');Z=X[X[:,0]>0]
            assert len(Z)==count and track(Z,np.zeros(3),model['width']) is None
            n['holds']+=1
        wait=t[(t[:,0]>=a['start'][1])&(t[:,0]<=a['restored'])]
        drift=np.linalg.norm(wait[:,1:3]-z[:2],axis=1).max()
        # Observed physical motion is an outcome, independent of replay integrity.
        if drift>=.01:
            n['hold_drift_alerts']+=1
            print('HOLD ALERT >=10 mm',i,'max displacement (mm)',round(drift*1000,2))
    pred=np.zeros(3);old=np.zeros(3);q=.5;budget=2.85;visited=[]
    history=[];corrupt=False;accepted=False
    one=mode in ('instant','pulse_single')
    for j,e in enumerate(a['events']):
        with Image.open(d/(e['label']+'.png')) as img:img.verify()
        if e['label']=='arrival':continue
        assert e['label']==f'view{j}' and j<6
        X=np.load(d/f'scan{j}.npy')
        od=np.array(e['odom']);pred=advance(pred,old,od);old=od
        equal(pred,e['pred'])
        Z,used=sensor(X,e['obs'],mode,j,od[2])
        equal(used,e['used']);assert 'tall' not in used
        p=track(Z,pred,model['width']);n['views']+=1
        if p is None:
            assert a['reason']=='unobservable' and 'q' not in e
            continue
        pred=p.copy();m=measure(Z,p,model,used,M)
        if mode in ('pulse','pulse_single') and not corrupt and abs(m['structure'])>.8:
            assert e['flipped_vote']
            m['structure']*=-1;corrupt=True
        else:assert not e.get('flipped_vote',False)
        q=update(q,m,one)
        equal(e['evidence'],m);equal(e['local'],p);equal(q,e['q'])
        if mode in ('audit','repair','missing','common'):
            history.append(votes(Z,p,M));equal(history[-1],e['votes'])
        if max(q,1-q)>=(.88 if one else .97):
            best=p if q>=.5 else opposite(p)
            if history:
                equal(best,a['proposal']);branch=consistent(history)
                if branch is None:
                    assert a['reason']=='no_crosscheck'
                    continue
                assert int(branch!=int(q<.5))==a['switched']
                best=opposite(p) if branch else p
            equal(best,a['pos']);accepted=True
            assert 'action' not in e
        elif j<5:
            visited.append(p[:2])
            act=select(X,p,q,model,mode,visited,budget,j)
            if act is None:
                assert a['reason']=='no_gain_or_path' and 'action' not in e
                continue
            equal(act,e['action']);n['actions']+=1
            budget-=act['length'];assert budget>=-.001
            assert any(label==f'guard{j}' for label,_,_ in a['checks'])
        else:assert a['reason']=='limit'
    assert accepted==('pos' in a)
    for j,(label,length,gap) in enumerate(a['checks']):
        X=np.load(d/(label+'.npy'))
        equal(clearance(X,np.array([length,0.])),gap);n['checks']+=1
        if gap<.43:assert j==len(a['checks'])-1 and a['reason']=='path_guard'
    row=evaluate(d)
    assert row['recovered']+row['wrong']+row['refused']==1
    n['episodes']+=1

if __name__=='__main__':
    assert __debug__, 'Do not disable assertions'
    counts=Counter()
    for i in range(24):
        for mode in (base if i<12 else second):
            d=Path('raw')/str(i)/mode
            try:verify(d,i,mode,counts)
            except Exception:
                print('Check failed in',d);raise
    assert counts['episodes']==len(list(Path('raw').glob('*/*/run.json')))
    print('Verified',dict(counts))
