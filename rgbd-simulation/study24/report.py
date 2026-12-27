from adaptive import *
from scipy.stats import binomtest
names=['fr1','sitting','walking','sitting_static','walking_static','walking_halfsphere']
modes=['plain','huber','dcs','joint','adaptive','selective','no_mask','no_history','no_reactivation','no_visual']
scenes=['native','drift','false','mixed']
def read(name):return list(csv.DictReader(open(D/(name+'.csv'))))
def main():
    stats=[];paired=[];checks=[]
    for name in names:
        data=np.load('public/'+name+'.npz');a=read(name);e=read(name+'_edges')
        assert len(a)==310 and max(int(x['iterations']) for x in a)<240
        assert len(e)==len(data['loops']) and len(e)>=3
        assert np.max(abs(data['poses'][:,0]-data['truth'][:,0]))<.02
        # Ground truth used here only, after decisions have been recorded.
        gt=data['truth'];A=R.from_quat(gt[:,4:]).as_matrix()
        for row,l in zip(e,data['loops']):
            i,j=l[:2].astype(int)
            err=np.linalg.norm(A[i].T@(gt[j,1:4]-gt[i,1:4])-l[2:5])
            checks.append(dict(**row,translation_error=err,
                          restored=int(float(row['before'])<.5<=float(row['after']))))
        for scene in scenes:
            def vec(mode,key='ate'):
                return np.array([float(x[key]) for x in a if x['scenario']==scene and x['mode']==mode])
            for m in modes:
                v=vec(m)
                stats.append(dict(name=name,scene=scene,mode=m,n=len(v),ate=v.mean(),
                    sd=v.std(ddof=1) if len(v)>1 else '',hits=int(vec(m,'hit').sum()),
                    below=int(vec(m,'low').sum()),iterations=int(max(vec(m,'iterations')))))
            if scene=='native':continue
            for m in ['plain','joint','dcs','adaptive']:
                delta=vec(m)-vec('selective')
                rng=np.random.default_rng(20261226)
                lo,hi=np.quantile(rng.choice(delta,(10000,len(delta))).mean(1),[.025,.975])
                n=sum(abs(delta)>1e-9);w=sum(delta>1e-9)
                paired.append(dict(name=name,scene=scene,control=m,delta=delta.mean(),lo=lo,hi=hi,
                   wins=w,losses=n-w,p=binomtest(w,n).pvalue if n else 1))
    save('summary',stats);save('paired',paired);save('edges',checks)
if __name__=='__main__':main()
