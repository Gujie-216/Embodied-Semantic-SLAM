from helpers import HumanMask
from pathlib import Path
import cv2,numpy as np,sys
cv2.setNumThreads(1)
def prepare(name,folder):
    data=np.load('public/'+name+'.npz')
    a=data['poses'];loops=data['loops']
    model=HumanMask(Path.home()/'slam-data/models/pphumanseg_2023mar.onnx')
    orb=cv2.ORB_create(3000,fastThreshold=9)
    fx,fy,cx,cy=(517.3064,516.4692,318.643,255.314) if name=='fr1' else (535.4,539.2,320.1,247.6)
    def path(key,t):
        ix=np.loadtxt(folder/(key+'.txt'),dtype=str)
        return str(folder/ix[np.argmin(abs(ix[:,0].astype(float)-t)),1])
    feat={}
    for i in np.unique(loops[:,:2].astype(int)):
        rgb=cv2.imread(path('rgb',a[i,0]));z=cv2.imread(path('depth',a[i,0]),-1)
        mask=model(rgb,z)[0]
        kp,des=orb.detectAndCompute(cv2.cvtColor(rgb,cv2.COLOR_BGR2GRAY),None)
        u,v=np.array([k.pt for k in kp]).T
        px=np.rint(v).astype(int),np.rint(u).astype(int)
        d=z[px]/5000.;valid=(d>.4)&(d<5)
        feat[i]=(des[valid],np.c_[d*(u-cx)/fx,d*(v-cy)/fy,d][valid],mask[px][valid]>0)
    matches=[]
    for k,l in enumerate(loops):
        i,j=l[:2].astype(int)
        a1,x,m=feat[j];a2,y,n=feat[i]
        for u,v in cv2.BFMatcher(cv2.NORM_HAMMING).knnMatch(a1,a2,k=2):
            if u.distance<.78*v.distance:
                h,t=u.queryIdx,u.trainIdx
                matches.append([k,*x[h],*y[t],int(m[h] or n[t])])
    np.save('public/'+name+'.npy',np.array(matches))
    print(name,len(matches),flush=True)
if __name__=='__main__':prepare(sys.argv[1],Path(sys.argv[2]))
