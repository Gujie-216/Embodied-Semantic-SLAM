from study17_score import *
def evaluate():
    rows=[];replay=[]
    for out in sorted((R/'trials').glob('yaw_*')):
        a,b,views,parts=audit(out)
        rows.append(dict(**a,position=b[-1]['pos'],joint=b[-1]['joint']))
    assert len(rows)==12
    save('followup',rows)
    for out in sorted((R/'trials').glob('m*_c3_*')):
        d=load(out/'result.json');g=d['geometry'];i=d['i']
        f=R/'ref'/f'm{i}';ref=np.load(f/'cloud.npy');mem=load(f/'memory.json')
        gt=np.loadtxt(out/'truth.csv',delimiter=',')
        for view in ['-1','return']:
            if not (out/view).exists():continue
            im,z,q,h=frame(out/view);p=[*g[:2],h['heading']]
            truth=gt[np.argmin(abs(gt[:,0]-h['t'])),1:4]
            for name,(pose,r) in [('original',align(q,ref,i,p,search=False)),
                                   ('search',yaw_search(q,ref,i,p))]:
                e=None
                if view=='-1':
                    x=label(im,z,-1)
                    if x is not None:e=np.linalg.norm(pose[:2]+rot(pose[2])@x-mem['-1'])*1000
                replay.append(dict(tag=out.name,view=view,method=name,
                    yaw_deg=abs(np.degrees(math.remainder(pose[2]-truth[2],math.tau))),
                    ratio=r,anchor_mm=e))
    save('yaw_replay',replay)
if __name__=='__main__':evaluate()
