import study17_sim as sim
from study17_sim import *
i,r=map(int,sys.argv[1:])
os.environ.update(ROS_DOMAIN_ID=str(91+2*i+r%2),ROS_LOCALHOST_ONLY='1')
out=Path(f'raw/m{i}r{r}')
original=sim.scene
def scene(*args):
    info=original(*args)
    f=out/'scene.world';tree=ET.parse(f);w=tree.find('world')
    for sign in [-1,1]:w.remove(w.find(f"model[@name='post{sign}']"))
    if r%2:w.append(ET.fromstring(box('shelf',6.98,1.94,1,'.3 .95 2')))
    tree.write(f);return info
sim.scene=scene
with launch(out,i,4.99+.038*r,.055*(r-1.5),False) as (b,info):
    b.smooth=True;truth=[];odo=[]
    step=.265+.018*r
    for j in range(17):
        if j%4==1:b.spin((1 if j%8==1 else -1)*(.052+.007*r+.004*(j//4)))
        if j:b.move(dist=step if j%4 in (1,2) else -step)
        if j%4==0 and j:b.spin(0.)
        b.snap17(str(j));truth.append(b.truth[-1][1:]);odo.append(b.pose.tolist())
    (out/'gt.json').write_text(json.dumps(dict(poses=truth,box=[info['x'],info['y']])))
    (out/'odo.json').write_text(json.dumps(odo))
    print(out,odo[-1],flush=True)
