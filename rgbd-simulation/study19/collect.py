import study17_sim as sim
from study17_sim import *
from engine import process
i,r,k=map(int,sys.argv[1:])
os.environ.update(ROS_DOMAIN_ID=str(91+2*i+r%2),ROS_LOCALHOST_ONLY='1')
root=Path(f'data/m{i}r{r}')
out=root/str(k)
original=sim.scene
changed=k>0 and r%2==1
target_y=-.34 if changed else .28
def scene(*args):
    info=original(*args)
    f=out/'scene.world';tree=ET.parse(f);w=tree.find('world')
    for name,y,color in [('cyan',.9,'.01 .95 .95'),('pink',-.9,'.95 .01 .95')]:
        w.append(ET.fromstring(box(name,7.5,y,1.15,'.05 .22 .46',color)))
    w.append(ET.fromstring(box('yellow',8.15,target_y,1,'.05 .32 2','.96 .96 .01')))
    if changed:w.append(ET.fromstring(box('shelf',6.92,1.46,1,'.18 1.00 2')))
    tree.write(f)
    return info
sim.scene=scene
x=4.98+.025*r+.035*k
y=[-.04,.04,-.025,.025][r]+.015*k
with launch(out,i,x,y,False) as (b,info):
    truth=[];b.smooth=True
    for j in range(5):
        if j==3:b.move(dist=.13)
        b.snap17(str(j));truth.append(b.truth[-1][1:])
    previous=root/str(k-1) if k else None
    offset=[.30 if k==1 and r>=2 else 0.,0.]
    result=process(out,previous,offset)
    (out/'truth.json').write_text(json.dumps(dict(truth=truth,y=target_y,offset=offset)))
    (out/'online.json').write_text(json.dumps(result))
    print(out,result['replace'],result['before'],result['obj'],flush=True)
