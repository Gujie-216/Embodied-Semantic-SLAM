"""Offline scoring. Truth enters here, not the navigation policy."""
import csv,json
import numpy as np
from pathlib import Path
from scipy.stats import binomtest
from belief import opposite,wrap
from bounds import safety_distance
base='active turn fixed instant normal bias sparse front blocked symmetric alias late pulse pulse_single stride'.split()
second='active turn fixed audit alias repair stride prolonged missing common'.split()
def read(p):return json.loads(Path(p).read_text())
def save(n,rows):
    with open(n+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
def distance(t):
    return np.linalg.norm(np.diff(t[:,1:3],axis=0),axis=1).sum()
def errors(p,t):
    d=np.linalg.norm(p[:2]-t[1:3]);ang=abs(np.degrees(wrap(p[2]-t[3])))
    return d,ang,int(d<=.15 and ang<=5)
def evaluate(d):
    a=read(d/'run.json');t=np.loadtxt(d/'truth.csv',delimiter=',')
    start,ts=a['start'];end,te=a['end']
    ev=[e for e in a['events'] if e['label'].startswith('view')]
    i=a['seed'];mode=a['mode']
    accepted=int('pos' in a)
    idx=a.get('idx',end);ta=a.get('at',te)
    err=yaw=None;ok=0
    if accepted:err,yaw,ok=errors(a['pos'],t[idx])
    dest=np.array(a['scene']['centers']['tall'])
    radius=np.linalg.norm(dest-t[end,1:3])
    visible=a['reason']=='arrived' and 'tall' in a['events'][-1]['obs']
    success=int(visible and .8<=radius<=1.3)
    margin=safety_distance(t[start:end+1],a['scene'])
    return dict(cohort=1+i//12,seed=i,layout=i%12,side='B' if a['scene']['flipped'] else 'A',
        mode=mode,accepted=accepted,recovered=ok,wrong=accepted-ok,refused=1-accepted,
        visible=int(visible),success=success,reason=a['reason'],err=err,yaw=yaw,
        hold_s=a.get("restored",ts)-ts,post_s=ta-a.get("restored",ts) if ok else None,
        recovery_s=ta-ts if ok else None,explore_s=ta-ts,explore_m=distance(t[start:idx+1]),
        total_s=te-ts,total_m=distance(t[start:end+1]),views=len(ev),gap=radius,
        min_free=margin.min(),explore_free=margin[:idx-start+1].min(),
        switched=a.get('switched',0),pulse=int(any(e.get('flipped_vote') for e in ev)),
        peak=max([max(x['q'],1-x['q']) for x in ev if 'q'in x],default=.5))
def aggregate(z):
    r={'n':len(z)}
    for k in 'accepted recovered wrong refused success visible switched pulse'.split():
        r[k]=sum(x[k] for x in z)
    for k in 'err yaw hold_s post_s recovery_s explore_s explore_m total_s total_m views'.split():
        v=[x[k] for x in z if x[k]!=None]
        r[k]=np.mean(v) if v else None
    for k in ['min_free','explore_free']:r[k]=min(x[k] for x in z)
    return r
def main():
    rows=[];summary=[];pairs=[]
    for cohort,modes in enumerate([base,second],1):
        for m in modes:
            z=[evaluate(Path('raw')/str(i)/m) for i in range((cohort-1)*12,cohort*12)]
            rows+=z;summary.append(dict(cohort=cohort,mode=m,**aggregate(z)))
    for m in ['active','fixed','turn','stride']:
        summary.append(dict(cohort='both',mode=m,**aggregate([x for x in rows if x['mode']==m])))
    rng=np.random.default_rng(3200)
    for c,u,v in [('both','active','turn'),('both','active','fixed'),(1,'active','instant'),
                  (1,'pulse','pulse_single'),(2,'repair','alias'),(2,'audit','active'),('both','active','stride'),(2,'repair','common'),(2,'repair','missing')]:
        g,h=[[x for x in rows if x['mode']==m and (c=='both' or x['cohort']==c)] for m in [u,v]]
        assert [x['seed'] for x in g]==[x['seed'] for x in h]
        for k in ('recovered','wrong','success','explore_s','explore_m','views','total_s','total_m'):
            diff=np.array([x[k]-y[k] for x,y in zip(g,h)]).reshape(-1,12).mean(0)
            lo,hi=np.percentile(rng.choice(diff,(10000,12)).mean(1),[2.5,97.5])
            pos=int(sum(diff>0));neg=int(sum(diff<0))
            pairs.append(dict(cohort=c,a=u,b=v,metric=k,delta=diff.mean(),low=lo,high=hi,
                       positive=pos,negative=neg,p=binomtest(pos,pos+neg).pvalue if pos+neg else 1.))
    save('trials',rows);save('summary',summary);save('paired',pairs)
if __name__=='__main__':main()
