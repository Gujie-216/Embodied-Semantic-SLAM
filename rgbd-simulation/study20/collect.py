import study17_sim as sim
from study17_sim import *
from natural import solve,trigger
i,r,k=map(int,sys.argv[1:4])
split=len(sys.argv)>4
os.environ.update(ROS_DOMAIN_ID=str(101+2*i+r%2),ROS_LOCALHOST_ONLY='1')
root=Path("extra" if split else "data")/f"m{i}r{r}";out=root/str(k)
original=sim.scene
def scene(*args):
    info=original(*args)
    f=out/'scene.world';tree=ET.parse(f);w=tree.find('world')
    for sign in [-1,1]:w.remove(w.find(f"model[@name='post{sign}']"))
    if k and r%2:
        w.append(ET.fromstring(box('shelf',6.95,1.85,1,'.4 1.05 2')))
        w.append(ET.fromstring(box('crate',4.2,-1.28,.6,'.58 .62 1.2')))
        info['y']+=.36
        w.find("model[@name='red0']/pose").text=f"{info['x']} {info['y']} .5 0 0 0"
    tree.write(f);return info
sim.scene=scene
x=5.05+.02*r+.035*k;y=.025*(r-1)-.018*k
if split:x+=.085;y-=.045
prior=[0.,0.,0.]
if k==1 and r>=2:prior=[.76,-.41,.09]
if k==2:prior=[-.54,.37,-.08]
prev=root/str(k-1) if k else None
with launch(out,i,x,y,False) as (b,info):
    b.smooth=True;truth=[];steps=[]
    for j in range(3):
        _,_,s,_,_=b.snap17(str(j))
        steps.append(b.pose.copy().tolist());truth.append(b.truth[-1][1:])
        if j==0:
            active=bool(prev and trigger(s,np.load(prev/'map.npz')['cloud'],prior))
            if active:b.move(dist=.40)
        if j==1 and active:b.move(dist=-.40)
    a,cloud,obj=solve(out,prev,prior,steps,split)
    np.savez(out/'temp.npz',cloud=cloud,obj=obj)
    (out/'temp.npz').replace(out/'map.npz')
    for name,v in [('truth',dict(poses=truth,box=[info['x']-.3,info['y']])),
                   ('inputs',dict(prior=prior,steps=steps,active=active)),('online',a)]:
        (out/(name+'.json')).write_text(json.dumps(v))
    print(out,active,a['accept'],a['detections'],round(min(a['scores']),3),a['obj'],flush=True)
