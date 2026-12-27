from solver import solve,R,np
def refine(events):
    poses=np.array([e['pose'] for e in events]);p=np.c_[poses[:,:2],np.zeros(len(events))]
    A=R.from_euler('z',poses[:,2]).as_matrix()
    E=[];O=[];keys=[];points=[]
    for j,e in enumerate(events):
        if j:
            v=A[j-1].T@(p[j]-p[j-1])
            E.append([j-1,j,*v,0,0,poses[j,2]-poses[j-1,2],.025,.085,0])
        for key,v in e['obs'].items():
            if j==0 and key=='tall':continue
            if key not in keys:keys.append(key)
            O.append([j,keys.index(key),*v,0])
            if key=='tall':points.append(p[j,:2]+A[j,:2,:2]@v)
    q,H,_,L,it=solve(p,A,np.array(E),'plain',np.array(O),directional=False)
    return dict(joint=L[keys.index('tall'),:2].tolist(),single=points[-1].tolist(),
        mean=np.mean(points,0).tolist(),views=len(points),it=it,landmarks=dict(zip(keys,L[:,:2].tolist())),
        corrected=q[:,:2].tolist(),yaw=R.from_matrix(H).as_euler('xyz')[:,2].tolist())
