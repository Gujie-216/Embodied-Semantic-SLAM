from graph import extract,local,compose,rel,read
from solver import *
from tum import D,save
from pathlib import Path
from time import perf_counter
def edge(i,j,v,xy=.025,ang=.015,loop=0):
    return [i,j,v[0],v[1],0,0,0,v[2],xy,ang,loop]
def build(parts):
    ori=parts[0][-1]['poses'][0]
    X=[];edges=[];obj=[];gt=[];starts=[]
    for h,(e,o,loops,s,g) in enumerate(parts):
        off=len(X)
        if h:
            m=local(s[0],parts[h-1][3][0],np.zeros(3))
            edges.append(edge(off-17,off,m,.045,.025))
            u=compose(X[off-17],m)
        else:u=np.zeros(3)
        starts.append(u)
        for j in range(17):
            if j:
                for t,d in enumerate(e[j-1]):
                    edges.append(edge(off+j-1,off+j,d,.035,.025) if not t else edge(off+j-1,off+j,d))
                u=compose(u,e[j-1,0])
            X.append(u.copy());gt.append(rel(np.array(ori),np.array(g['poses'][j])))
            if np.isfinite(o[j]).all():obj.append([off+j,*o[j],0])
            if j in loops:edges.append(edge(off+j-4,off+j,loops[j],.012,.009,1))
        if h:
            for j in [4,12,16]:
                v=local(s[j],parts[0][3][0],np.zeros(3))
                edges.append(edge(0,off+j,v,.018,.012,1))
    X=np.array(X);gt=np.array(gt)
    b=rel(np.array(ori),np.r_[parts[0][-1]['box'],0])
    return (np.c_[X[:,:2],np.zeros(len(X))],R.from_euler('z',X[:,2]).as_matrix(),
            np.array(edges),np.array(obj),gt[:,:2],b[:2])
def inject(edges,kind,seed):
    e=edges.copy();idx=np.where(e[:,10]>0)[0]
    rng=np.random.default_rng(23000+seed)
    count=dict(clean=0,one=1,random=5,coherent=5,weak=5)[kind]
    bad=rng.choice(len(idx),count,replace=False)
    theta=rng.uniform(-np.pi,np.pi,count)
    if count and kind in ['coherent','weak']:theta[:]=theta[0]
    e[idx[bad],2:4]+=(.08 if kind=='weak' else .40)*np.c_[np.cos(theta),np.sin(theta)]
    return e,bad
def evaluate(bundle,kind,seed,mode):
    p,A,E,O,T,B=bundle
    e,bad=inject(E,kind,seed)
    tic=perf_counter()
    if mode=='local':
        for j in range(17,len(p)+1,17):
            q,H,w,L,it=solve(p[:j],A[:j],e[e[:,1]<j],'joint',O[O[:,0]<j],max(1,j-17))
            p=np.vstack((q,p[j:]));A=np.vstack((H,A[j:]))
    else:
        algo='joint' if mode=='no_sem' else mode
        q,H,w,L,it=solve(p,A,e,algo,None if mode=='no_sem' else O)
    ms=1000*(perf_counter()-tic)
    k=O[:,0].astype(int)
    boxes=q[k]+mv(H[k],O[:,1:])
    good=np.ones(len(w),bool);good[bad]=False
    row=dict(seed=seed,layout=seed%3,scene=kind,mode=mode,
        ate=np.sqrt(np.mean(np.sum((q[:,:2]-T)**2,axis=1))),
        box=np.linalg.norm(boxes.mean(0)[:2]-B),
        scatter=np.sqrt(np.mean(np.sum((boxes-boxes.mean(0))**2,axis=1))),
        loops=len(w),bad=len(bad),hit=sum(w[bad]<.5),fp=sum(w[good]<.5),ms=ms,it=it)
    if seed==0 and kind=='random' and mode in ('plain','joint'):
        np.savez(D/(mode+'.npz'),p=q,gt=T,box=boxes,s=w,bad=bad,edges=e)
    return row
def main():
    layouts=[]
    for i in range(3):
        parts=[]
        for r in range(4):
            d=Path(f'raw/m{i}r{r}')
            parts.append((*extract(d),read(d,'gt')))
        layouts.append(build(parts))
    rows=[]
    for seed in range(30):
        for kind in ['clean','one','random','coherent','weak']:
            if kind=='clean' and seed>=3:continue
            for m in ['plain','huber','dcs','no_sem','local','joint']:
                rows.append(evaluate(layouts[seed%3],kind,seed,m))
    save('multi',rows)
    print('max iterations',max(x['it'] for x in rows))
if __name__=='__main__':main()
