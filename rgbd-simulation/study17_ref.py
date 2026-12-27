from study17_sim import *
from study17_geo import align
i=int(sys.argv[1]);os.environ.update(ROS_DOMAIN_ID=str(40+i),ROS_LOCALHOST_ONLY='1')
out=R/'ref'/f'm{i}'
with launch(out,i,5.1,0.,False) as (b,info):
    rgb,z,scan,h,t=b.snap17('base')
    pts=scan+[5.1,0]
    np.save(out/'cloud.npy',pts)
    mem={}
    for s in [1,-1]:
        b.spin(s*.72)
        rgb,z,cloud,h,t=b.snap17(str(s))
        p=landmark(rgb,z,s)
        assert p is not None,(i,s,h)
        pose,ratio=align(cloud,pts,i,[5.1,0,h],search=False)
        mem[str(s)]=(pose[:2]+rot(pose[2])@p).tolist()
    (out/'memory.json').write_text(json.dumps(mem));print(i,mem,flush=True)
