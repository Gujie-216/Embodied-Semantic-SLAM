from multi import *
from tum import ate
def long_test():
    rows=[];timing=[]
    for i in range(3):
        parts=[]
        for r in range(4):
            d=Path(f'raw/m{i}r{r}')
            parts.append((*extract(d),read(d,'gt')))
        bundle=build(parts*3)
        for seed in range(i,12,3):
            for m in ['plain','huber','dcs','joint','local']:
                rows.append(evaluate(bundle,'random',seed,m))
        p,A,E,O,T,B=build(parts)
        e,_=inject(E,'random',i)
        u,V,*_=solve(p[:51],A[:51],e[e[:,1]<51],'joint',O[O[:,0]<51])
        p[:51]=u;A[:51]=V
        for rep in range(6):
            for mode in (['batch','new'] if rep%2 else ['new','batch']):
                t=perf_counter()
                q,H,w,L,it=solve(p,A,e,'joint',O,1 if mode=='batch' else 51)
                ms=1000*(perf_counter()-t)
                timing.append(dict(layout=i,repeat=rep,mode=mode,ms=ms,
                    ate=np.sqrt(np.mean(np.sum((q[:,:2]-T)**2,axis=1))),it=it))
    save('long',rows);save('timing',timing)
if __name__=='__main__':long_test()
