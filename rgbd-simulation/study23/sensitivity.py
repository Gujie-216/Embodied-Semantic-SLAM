from tum import *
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
    for lam in (1,4,9,25,100,400):
        q,H,w,_,it=solve(p,A,np.array(e),'joint',lam=lam)
        rows.append(dict(name=name,lam=lam,ate=ate(q,gt),below=sum(w<.5),it=it))
        if name=='walking':print(rows[-1])
save('sensitivity',rows)
