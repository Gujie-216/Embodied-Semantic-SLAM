"""Planar projection of RGB-D pixels. No Gazebo pose inputs."""
import numpy as np
import cv2
FX=320/np.tan(.6)
def choose(rgb):
    v,u=np.where((rgb[:,:,0]>90)&(rgb[:,:,2]<40))
    if len(u)<500:return 0
    return 1 if np.mean(u)>320 else -1

def project(u,z):
    return np.column_stack([z,(319.5-u)*z/FX])
def rot(yaw):
    c,s=np.cos(yaw),np.sin(yaw)
    return np.array([[c,-s],[s,c]])
def landmark(rgb,z):
    mask=(rgb[:,:,1]>90)&(rgb[:,:,2]<35)
    if mask.sum()<300:return None
    v=np.where(mask)[0].min()+18
    u=np.where(mask[v]&np.isfinite(z[v]))[0]
    if len(u)<30 or u.min()==0 or u.max()==639:return None
    points=project(u,z[v,u])
    a,b=np.polyfit(points[:,1],points[:,0],1)
    good=abs(points[:,0]-a*points[:,1]-b)<.012
    if good.sum()<25:return None
    points=points[good]
    a,b=np.polyfit(points[:,1],points[:,0],1)
    yaw=np.arctan(a)
    ends=points[[0,-1]]@rot(yaw).T
    if abs(abs(ends[0,1]-ends[1,1])-1.4)>.045:return None
    return [*(np.array([9.5,0])-ends.mean(axis=0)),yaw]

def detect(rgb,z):
    mask=(rgb[:,:,2]>90)&(rgb[:,:,1]<35)
    n,labels,stats,_=cv2.connectedComponentsWithStats(mask.astype('uint8'))
    boxes=[]
    for k in range(1,n):
        x,y,w,h,area=stats[k]
        if min(w,h)<22 or x==0 or x+w>=640:continue
        v=y+h//3
        u=np.where((labels[v]==k)&np.isfinite(z[v]))[0]
        if len(u)<20:continue
        pts=project(u,z[v,u])
        # Fit the front face, excluding side pixels.
        slopes=np.diff(pts[:,0])/np.minimum(np.diff(pts[:,1]),-1e-5)
        use=np.where(abs(slopes)<.5)[0]
        if len(use)<15:continue
        front=pts[use]
        slope=np.polyfit(front[:,1],front[:,0],1)[0]
        yaw=np.arctan(slope)
        ends=front[[0,-1]]@rot(yaw).T
        if abs(abs(ends[0,1]-ends[1,1])-.60)>.05:continue
        center=ends.mean(axis=0)+[.30,0]
        boxes.append((rot(-yaw)@center).tolist())
    return boxes
def estimate(rec,mode):
    wheel=np.array(rec['wheel'])
    if mode=='wheel' or rec['visual'] is None:return wheel
    vis=np.array(rec['visual'])
    if mode=='visual':return vis
    if mode=='robust':
        gap=np.linalg.norm(wheel[:2]-vis[:2])+3*abs(wheel[2]-vis[2])
        weight=min(.15,.025/max(.001,gap))
        return weight*wheel+(1-weight)*vis
    return .15*wheel+.85*vis
def select(rec,memory,mode):
    pose=estimate(rec,mode)
    if not rec['boxes']:return None
    candidates=np.array(rec['boxes'])@rot(pose[2]).T+pose[:2]
    dist=np.linalg.norm(candidates-memory,axis=1)
    j=int(np.argmin(dist))
    if dist[j]>.10:return None
    return dict(index=j,xy=candidates[j].tolist(),distance=float(dist[j]))

def identify(boxes,policy):
    if policy=='robust' and len(boxes)==3:
        return sorted(boxes,key=lambda p:p[1])[1]
    return min(boxes,key=lambda p:abs(p[1]))
