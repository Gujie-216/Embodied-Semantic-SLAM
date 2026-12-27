from study import *
def read(n):
    with open(D/(n+'.csv')) as f:return list(csv.DictReader(f))
def get(a,**keys):return [x for x in a if all(x[k]==v for k,v in keys.items())]
def avg(a,k):return np.mean([float(x[k]) for x in a])
if __name__=='__main__':
    a=sum([read(n) for n in names+['box0','box1','box2']],[])
    assert len(set((x['name'],x['scene'],x['trial'],x['mode']) for x in a))==len(a)==3738
    assert all(np.isfinite(float(x['mm'])) for x in a)
    print('limits',sum(int(x['iterations'])>=300 for x in a))
    save('development',[x for x in a if int(x['trial'])<10])
    a=[x for x in a if int(x['trial'])>=10 or (x['name'].startswith('box') and x['scene']=='clean')]
    out=[];pairs=[]
    for dataset,scenes in [('tum',['clean','swap','move','mixed']),('box',['clean','outlier'])]:
        for s in scenes:
            b=[x for x in a if x['scene']==s and x['name'].startswith('box')==(dataset=='box')]
            for m in modes:
                z=get(b,mode=m)
                out.append(dict(dataset=dataset,scene=s,mode=m,n=len(z),
                    **{k:avg(z,k) for k in ['mm','first','ate','success']},
                    **{k:sum(int(x[k]) for x in z) for k in ['hit','false']}))
    for n in names:
        b=get(a,name=n,scene='mixed')
        for m in modes[:-1]:
            z=get(b,mode='guarded');u=get(b,mode=m)
            assert [x['trial'] for x in z]==[x['trial'] for x in u] and len(z)==10
            v=np.array([float(x['mm'])-float(y['mm']) for x,y in zip(z,u)])
            lo,hi=np.percentile(np.random.default_rng(26).choice(v,(5000,10)).mean(1),[2.5,97.5])
            pairs.append(dict(name=n,ref=m,delta=v.mean(),low=lo,high=hi,wins=sum(v<0)))
    save('summary',out);save('paired',pairs)
