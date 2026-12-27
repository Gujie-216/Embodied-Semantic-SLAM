from car import *
from study08_world import ET,shape
def build(out,i,phase):
    make(out,1,1,1)
    tree=ET.parse(out/'scene.world');w=tree.find('world')
    for m in w.findall('model'):
        if m.get('name').startswith(('red','landmark','divider')):w.remove(m)
    w.find('physics/real_time_update_rate').text='0'
    r=np.random.default_rng(2800+i);side=(-1)**i
    goal=[r.uniform(2.95,3.45),side*r.uniform(1.53,1.92)]
    items={'tall':goal if phase!='first' else [3.2,0],
           'short':[3.2,-side*1.42],'green':[4.4,side*.83],'blue':[4.6,-side*.85]}
    for key,(x,y) in items.items():
        h=.82 if key=='short' else 1.23
        color={'green':'.01 .95 .01','blue':'.01 .01 .95'}.get(key,'.95 .01 .01')
        geom=f'<cylinder><radius>.17</radius><length>{h}</length></cylinder>'
        w.append(ET.fromstring(f'<model name="{key}"><static>true</static><pose>{x} {y} {h/2} 0 0 0</pose><link name="base">{shape(geom,color)}</link></model>'))
    tree.write(out/'scene.world')
    return goal
def detect(rgb,z):
    h,w=z.shape;f=w/2/np.tan(.6);obs={}
    for c,key in enumerate(['blue','green','red']):
        mask=(rgb[:,:,c]>85)&(np.max(np.delete(rgb,c,axis=2),2)<50)&np.isfinite(z)
        n,lab=cv2.connectedComponents(mask.astype('uint8'))
        for j in range(1,n):
            v,u=np.where(lab==j)
            if len(u)<120 or u.min()<3 or u.max()>w-4:continue
            a=((w-1)/2-(u.min()+u.max())/2)/f
            depth=float(np.percentile(z[v,u],5))
            top=1+((h-1)/2-v.min())*depth/f
            name=('tall' if top>1.02 else 'short') if key=='red' else key
            d=depth+.17/np.hypot(1,a)
            obs[name]=[d,a*d]
    return obs
def snap(b,label):
    t=b.enc[-1][0];b.wait(lambda:b.frame[0]>t+.25)
    ts,img,z=b.frame;obs=detect(img,z)
    cv2.imwrite(str(b.out/(label+'.png')),img)
    b.events.append(dict(label=label,time=ts,pose=b.pose.tolist(),obs=obs,idx=len(b.truth)-1))
    print(label,obs,flush=True)
    return obs
def rot(a):
    return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])
def aim(b,v,stop):
    b.move(turn=np.arctan2(v[1],v[0]))
    dist=np.linalg.norm(v)-stop
    if dist>.04:b.move(dist=dist)
