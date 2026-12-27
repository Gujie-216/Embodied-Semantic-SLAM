from solver import *
from front import transform
import csv
from pathlib import Path
D=Path('results');D.mkdir(exist_ok=True)
def save(name,rows):
    with open(D/(name+'.csv'),'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def ate(p,gt):
    r,t=transform(p,gt)
    return np.sqrt(np.mean(np.sum((p@r.T+t-gt)**2,axis=1)))
def main():
    rows=[]
    for name in ['fr1','sitting','walking']:
        a=np.load('public/'+name+'.npz')
        x=a['poses'];gt=a['truth'][:,1:4]
        p=x[:,1:4];A=R.from_quat(x[:,4:]).as_matrix()
        e=[]
        for j in range(1,len(x)):
            i=j-1
            z=A[i].T@(p[j]-p[i]);h=R.from_matrix(A[i].T@A[j]).as_rotvec()
            e.append([i,j,*z,*h,.008,.006,0])
        for l in a['loops']:e.append([*l[:8],.025,.018,1])
        for trial in range(-1,10):
            E=np.array(e);rng=np.random.default_rng(2300+max(0,trial))
            if trial>=0:
                bad=rng.choice(len(a['loops']),3,replace=False)
                noise=rng.normal(size=(3,3))
                E[len(x)-1+bad,2:5]+=.35*noise/np.linalg.norm(noise,axis=1)[:,None]
            for mode in ['plain','huber','dcs','joint']:
                q,B,w,L,it=solve(p,A,E,mode)
                rows.append(dict(name=name,n=len(x),loops=len(w),trial=trial,mode=mode,
                    baseline=ate(p,gt),ate=ate(q,gt),iterations=it,
                    suppressed=int(sum(w<.5)),hit=int(sum(w[bad]<.5)) if trial>=0 else 0))
                if trial in [-1,0] and mode=='joint':
                    np.savez(D/f'{name}_{trial}.npz',xyz=q,rotation=B,switch=w)
    save('tum',rows)
    for n in ['fr1','sitting','walking']:
        for m in ['plain','huber','dcs','joint']:
            v=[x for x in rows if x['name']==n and x['mode']==m]
            print(n,m,*np.round([v[0]['baseline'],v[0]['ate'],np.mean([x['ate'] for x in v[1:]])],6),
                  sum(x['hit'] for x in v),max(x['iterations'] for x in v))
if __name__=='__main__':main()
