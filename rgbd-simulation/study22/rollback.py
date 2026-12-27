from experiment import *
from time import perf_counter
def replay(blocks,scans,state,start,end,corrupt):
    pose,points,objects=state
    # Older chunks are immutable and shared between versions.
    points=list(points);objects=list(objects)
    for j in range(start,end):
        e,o,z,gt,b=blocks[j%4]
        if j>=20:
            loops={4:z+[.08,0,0]} if corrupt else {}
        else:loops={4:z}
        p=fit(e,o,loops)
        q=[compose(pose,x) for x in p]
        u=4*(j%4)
        cloud,boxes=project_map(q[1:],o[1:],scans[u+1:u+5])
        points.append(cloud);objects.append(boxes)
        pose=q[-1]
    return pose,points,objects
def distance(state,ref):
    a,b=[np.vstack(x) for x in state[1:]]
    c,d=[np.vstack(x) for x in ref[1:]]
    return np.linalg.norm(a-c,axis=1).max(),np.linalg.norm(b-d,axis=1).max()
def main():
    rows=[];raw=[]
    for d in sorted(Path('raw').glob('m*r*')):
        blocks=source(d);scans=extract(d)[3]
        for j,(e,o,z,g,b) in enumerate(blocks):
            base=fit(e,o,{})
            delta,sig=evidence(e,o,base,z)
            raw.append(dict(run=d.name,window=j,dist=np.linalg.norm(delta[:2]),
                            sigma=sig,obs=int(np.isfinite(o[:,0]).sum())))
        empty=(np.zeros(3),[],[])
        def run(state,start,end,bad=False):
            return replay(blocks,scans,state,start,end,bad)
        checkpoint=run(empty,0,20)
        dirty=run(checkpoint,20,24,True)
        times=[[],[]]
        for repeat in range(3):
            for k in ([0,1] if repeat%2==0 else [1,0]):
                t=perf_counter()
                if k:full=run(empty,0,24)
                else:local_map=run(checkpoint,20,24)
                times[k].append(1000*(perf_counter()-t))
        a,b=distance(local_map,full)
        assert max(a,b)<1e-8
        c,f=distance(dirty,full)
        rows.append(dict(run=d.name,local_ms=np.median(times[0]),
            full_ms=np.median(times[1]),point_max=a,box_max=b,
            dirty_point=c,dirty_box=f))
        if d.name=='m0r0':
            for name,state in [('v20',checkpoint),('wrong',dirty),('restored',local_map)]:
                np.savez_compressed(D/(name+'.npz'),end=state[0],
                    cloud=np.vstack(state[1]),boxes=np.vstack(state[2]))
    save('benchmark',rows);save('measurements',raw)
if __name__=='__main__':main()
