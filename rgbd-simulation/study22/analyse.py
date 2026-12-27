from experiment import *
from scipy.stats import binomtest
def readrows(name):return list(csv.DictReader(open(D/(name+'.csv'))))
def summary():
    a=readrows('trials');assert len(a)==30*len(MODES)*len(SCENES)
    rows=[];paired=[]
    for scene in SCENES:
        def get(m):
            return sorted([x for x in a if x['scene']==scene and x['mode']==m],
                          key=lambda x:int(x['seed']))
        def vec(m,k):return np.array([float(x[k]) for x in get(m)])
        for mode in MODES:
            def v(k):return vec(mode,k)
            n=v('positive').sum()
            delay=v('delay');delay=delay[delay>=0]
            rows.append(dict(scene=scene,mode=mode,final=v('final').mean(),
                sd=v('final').std(ddof=1),rmse=v('rmse').mean(),box=v('box').mean(),
                dirty=v('dirty').mean(),recall=v('tp').sum()/n if n else '',
                fpr=v('fp').sum()/v('negative').sum(),detected=len(delay),
                delay=delay.mean() if len(delay) else '',revised=v('revised').mean()))
        for m in ['fixed','huber','combined','no_switch','soft_only']:
            delta=vec(m,'final')-vec('adaptive','final')
            runs=np.array([x['run'] for x in get(m)])
            groups=np.array([delta[runs==r].mean() for r in np.unique(runs)])
            means=np.random.default_rng(22).choice(groups,(10000,len(groups))).mean(1)
            w=int(sum(groups>0));n=int(sum(groups!=0))
            paired.append(dict(scene=scene,control=m,mean=groups.mean(),
                 lo=np.quantile(means,.025),hi=np.quantile(means,.975),
                 wins=w,losses=n-w,p=binomtest(w,n).pvalue if n else 1))
    save('summary',rows);save('paired',paired)
if __name__=='__main__':summary()
