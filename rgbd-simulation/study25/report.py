from tum import *
names='fr1 sitting sitting_static walking walking_static walking_halfsphere walking_rpy'.split()
modes='plain fixed study24 coupled no_geom split9 proposed'.split()
scenes='native translation rotation combined badT badR mixed'.split()
def read(k):
    with open(D/(k+'.csv')) as f:return list(csv.DictReader(f))
def mean(r,k):return np.mean([float(a[k]) for a in r])
def group(r,**kw):return [a for a in r if all(a[k]==v for k,v in kw.items())]
if __name__=='__main__':
    summary=[];pairs=[];rng=np.random.default_rng(250)
    for n in names:
        r=read(n)
        assert len(r)==len(set((x['trial'],x['scene'],x['mode']) for x in r))==637
        for s in scenes:
            b=group(r,scene=s)
            for m in modes:
                a=group(b,mode=m)
                assert len(a)==(1 if s=='native' else 15)
                v=np.array([float(x['mm']) for x in a])
                assert np.isfinite(v).all()
                summary.append(dict(name=n,scene=s,mode=m,n=len(a),mm=v.mean(),
                    sd=v.std(ddof=1) if len(v)>1 else '',deg=mean(a,'deg'),
                    rejected=sum(int(x['rejected']) for x in a),kept=sum(int(x['kept']) for x in a),
                    both=sum(int(x['both']) for x in a),limit=sum(int(x['it'])>=240 for x in a)))
                if s!='native' and m!='proposed':
                    z=group(b,mode='proposed')
                    assert [x['trial'] for x in z]==[x['trial'] for x in a]
                    delta=np.array([float(x['mm']) for x in z])-v
                    lo,hi=np.percentile(rng.choice(delta,(5000,len(delta))).mean(1),[2.5,97.5])
                    pairs.append(dict(name=n,scene=s,reference=m,delta_mm=delta.mean(),
                        low=lo,high=hi,wins=int(sum(delta<0))))
    save('summary',summary);save('paired',pairs)
    box=read('boxes')
    assert len(box)==414
    save('box_summary',[dict(scene=s,mode=m,**{k:mean(group(box,scene=s,mode=m),k)
        for k in ['ate_mm','box_mm','within10cm']}) for s in ['clean','badT','badR','mixed']
        for m in ['plain','fixed','split9']])
    print('validated',len(summary),len(pairs),'iteration limits',sum(a['limit'] for a in summary))
