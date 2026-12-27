from experiment import *
# Fixed inlier count, different transverse spread. True motion is identity.
rows=[]
for width in [.005,.02,.05,.10,.20,.40]:
    for seed in range(60):
        r=np.random.default_rng(25900+seed)
        a=r.normal(size=(40,3))*[.4,width,width]
        a[:,2]+=2
        b=a+r.normal(size=a.shape)*.01
        x=a-a.mean(0);c=x.T@x/len(x)
        e=np.linalg.eigvalsh(np.trace(c)*np.eye(3)-c)
        U,t=transform(a,b)
        rows.append(dict(width=width,seed=seed,weak=e[0],deg=np.degrees(R.from_matrix(U).magnitude()),
                         mm=1000*np.linalg.norm(t)))
save('calibration',rows)
