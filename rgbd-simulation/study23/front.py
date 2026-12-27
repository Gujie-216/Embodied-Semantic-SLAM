from pathlib import Path
import cv2,numpy as np,sys
from scipy.spatial.transform import Rotation
cv2.setNumThreads(1)
def transform(a,b):
    u,_,v=np.linalg.svd((a-a.mean(0)).T@(b-b.mean(0)))
    r=v.T@np.diag([1,1,np.linalg.det(v.T@u.T)])@u.T
    return r,b.mean(0)-r@a.mean(0)
def build(name,folder):
    rng=np.random.default_rng(23)
    a=np.loadtxt('public/'+name+'.txt')[::12]
    gt=np.loadtxt(folder/'groundtruth.txt')
    ix=np.abs(a[:,0,None]-gt[:,0]).argmin(1)
    keep=np.abs(a[:,0]-gt[ix,0])<.02
    a=a[keep];gt=gt[ix[keep]]
    fx,fy,cx,cy=(517.3064,516.4692,318.643,255.314) if name=='fr1' else (535.4,539.2,320.1,247.6)
    def frames(key):
        x=np.loadtxt(folder/(key+'.txt'),dtype=str)
        return [str(folder/x[np.argmin(abs(x[:,0].astype(float)-t)),1]) for t in a[:,0]]
    sift=cv2.SIFT_create(nfeatures=900)
    features=[]
    for img,z in zip(frames('rgb'),frames('depth')):
        kp,des=sift.detectAndCompute(cv2.imread(img,0),None)
        u,v=np.array([k.pt for k in kp]).T
        d=cv2.imread(z,-1)[np.rint(v).astype(int),np.rint(u).astype(int)]/5000.
        valid=(d>.4)&(d<5)
        features.append((des[valid],np.c_[d*(u-cx)/fx,d*(v-cy)/fy,d][valid]))
    loops=[]
    for j in range(12,len(a),3):
        i=np.linalg.norm(a[:j-10,1:4]-a[j,1:4],axis=1).argmin()
        ds,x=features[j];dt,y=features[i]
        good=[m for m,n in cv2.BFMatcher().knnMatch(ds,dt,k=2) if m.distance<.72*n.distance]
        if len(good)<15:continue
        x=x[[m.queryIdx for m in good]];y=y[[m.trainIdx for m in good]]
        best=np.zeros(len(x),bool)
        for _ in range(140):
            h=rng.choice(len(x),3,False)
            r,t=transform(x[h],y[h])
            ok=np.linalg.norm(x@r.T+t-y,axis=1)<.035
            if ok.sum()>best.sum():best=ok
        if best.sum()<12:continue
        r,t=transform(x[best],y[best])
        loops.append([i,j,*t,*Rotation.from_matrix(r).as_rotvec(),best.sum()])
    print(name,len(a),len(loops),flush=True)
    np.savez('public/'+name+'.npz',poses=a,truth=gt,loops=np.array(loops))
if __name__=='__main__':
    for key,n in [('fr1','1_xyz'),('walking','3_walking_xyz'),('sitting','3_sitting_xyz')]:
        build(key,Path(sys.argv[1])/('rgbd_dataset_freiburg'+n))
