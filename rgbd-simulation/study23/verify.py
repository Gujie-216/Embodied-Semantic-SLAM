from report import *
from solver import *
from scipy.optimize import least_squares
# Cross-check a small joint graph against finite-difference least squares.
p=np.c_[np.arange(5)*.3,np.zeros((5,2))]
a=R.from_rotvec(np.zeros((5,3))).as_matrix()
e=np.array([[i,i+1,.3,0,0,0,0,0,.02,.01,0] for i in range(4)]
           +[[0,4,1.5,.12,.04,.01,-.02,.03,.015,.01,1]])
o=np.array([[j,3-.30*j,1.1,.7] for j in range(5)])
q,h,s,l,it=solve(p,a,e,'joint',o)
def residual(x):
    t=np.vstack([np.zeros(3),x[:12].reshape(-1,3)])
    r=R.from_rotvec(np.vstack([np.zeros(3),x[12:24].reshape(-1,3)])).as_matrix()
    out=[]
    for edge in e:
        i,j=edge[:2].astype(int);z=edge[2:5];b=R.from_rotvec(edge[5:8]).as_matrix()
        u=r[i].T@(t[j]-t[i])-z
        v=R.from_matrix(b.T@r[i].T@r[j]).as_rotvec()
        out.extend(np.r_[u/edge[8],v/edge[9]]*(x[-1] if edge[10] else 1))
    return np.r_[out,((t+mv(r,o[:,1:])-x[24:27])/.04).ravel(),3*(1-x[-1])]
x=np.r_[q[1:].ravel(),R.from_matrix(h[1:]).as_rotvec().ravel(),l,s]
ref=least_squares(residual,np.r_[p[1:].ravel(),np.zeros(12),o[0,1:],1.])
print('finite difference max error',np.max(abs(ref.x-x)))
assert np.max(abs(ref.x-x))<.0001
assert len(readcsv('multi'))==738 and len(readcsv('long'))==60
assert len(readcsv('tum'))==132
for name in ['multi','long','tum','sensitivity']:
    assert max(int(x['it' if name!='tum' else 'iterations']) for x in readcsv(name))<240
rows=[]
for name in ['fr1','sitting','walking']:
    g=np.load(f'public/{name}.npz')
    gt=g['truth'];A=R.from_quat(gt[:,4:]).as_matrix()
    weights=np.load(D/f'{name}_-1.npz')['switch']
    assert np.max(abs(gt[:,0]-g['poses'][:,0]))<.02
    for j,v in enumerate(g['loops']):
        u,k=v[:2].astype(int)
        dist=np.linalg.norm(A[u].T@(gt[k,1:4]-gt[u,1:4])-v[2:5])
        rows.append(dict(name=name,edge=j,s=weights[j],error=dist))
save('diagnosis',rows)
