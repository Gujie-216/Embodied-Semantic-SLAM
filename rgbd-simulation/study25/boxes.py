from experiment import *
def main():
    rows=[]
    for layout in range(3):
        d=np.load(f'public/box{layout}.npz')
        p,A,E,O,T,B=[d[k] for k in 'p A E O T B'.split()]
        ids=np.flatnonzero(E[:,10])
        for scene in ('clean','badT','badR','mixed'):
            for trial in range(1 if scene=='clean' else 15):
                rng=np.random.default_rng(25600+100*layout+trial)
                e=E.copy()
                if scene!='clean':
                    for j,k in enumerate(rng.choice(ids,5,False)):
                        a=rng.uniform(-np.pi,np.pi)
                        if scene=='badT' or (scene=='mixed' and j%2):
                            e[k,2:4]+=.35*np.array([np.cos(a),np.sin(a)])
                        else:e[k,7]+=np.sign(a)*np.radians(20)
                for mode in ('plain','fixed','split9'):
                    if mode=='split9':
                        q,H,*_=split(p,A,e,np.full((len(ids),2),9.))
                    else:q,H,*_=solve(p,A,e,'joint' if mode=='fixed' else mode)
                    i=O[:,0].astype(int)
                    xy=(q[i]+mv(H[i],O[:,1:]))[:,:2]
                    err=np.linalg.norm(xy-B,axis=1)
                    rows.append(dict(layout=layout,scene=scene,trial=trial,mode=mode,
                        ate_mm=1000*np.mean(np.sum((q[:,:2]-T)**2,axis=1))**.5,
                        box_mm=1000*np.linalg.norm(xy.mean(0)-B),
                        within10cm=np.mean(err<=.10)))
    save('boxes',rows)
if __name__=='__main__':main()
