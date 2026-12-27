import cv2,numpy as np
from study08_vision import FX,rot
def separate(p,rgb,z):
    # Extract horizontal runs on front faces, independent of RGB connectivity.
    b,g,r=cv2.split(rgb)
    estimates=[]
    for v in [260,275,290,305]:
        mask=(r[v]>90)&(g[v]<35)&(b[v]<35)&np.isfinite(z[v])
        depth=z[v].astype(float)
        u=np.where(mask[:-1]&mask[1:]&(abs(np.diff(depth))<.004))[0]
        faces=[]
        for part in np.split(u,np.where(np.diff(u)>1)[0]+1):
            if len(part)<20:continue
            x=np.median(depth[part])
            width=x*(part[-1]-part[0]+2)/FX
            if .36<width<.66:
                y=x*(319.5-(part[0]+part[-1]+1)/2)/FX
                faces.append([x+.30,y])
        if len(faces)==3:estimates.append(faces[1])
    if len(estimates)<2:return None
    return (p[:2]+rot(p[2])@np.median(estimates,axis=0)).tolist()
