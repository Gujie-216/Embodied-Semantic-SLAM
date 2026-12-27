from pathlib import Path
import csv,tempfile
from engine import *
from study17_geo import align
from scipy.stats import binomtest
D=Path('results');D.mkdir(exist_ok=True)
def save(name,rows):
    with (D/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def load(d,key):
    return json.loads((d/(key+'.json')).read_text())
def run():
    rows=[];methods=[];faults=[]
    roots=sorted(Path('data').glob('m*r*'))
    assert len(roots)==12
    for root in roots:
        i=int(root.name[1]);r=int(root.name[3])
        with tempfile.TemporaryDirectory() as temp:
            prev=None
            for k in range(3):
                d=root/str(k);gt=load(d,'truth');dest=Path(temp)/str(k);dest.mkdir()
                a=process(d,prev,gt['offset'],dest)
                assert a==load(d,'online')
                for key in ['cloud','obj']:
                    assert np.array_equal(np.load(dest/'map.npz')[key],
                                          np.load(d/'map.npz')[key])
                actual=np.array(gt['truth']);p=np.array(a['pose'])
                target=np.array([8.125,gt['y']])
                error=lambda v:float(np.linalg.norm(v-target))
                rows.append(dict(run=root.name,session=k,scenario=r,swap=int(a['replace']),
                    old=a['old_test'],new=a['test'],validation=a['before'],
                    candidate=a['proposal'],obj=error(a['obj']),prior=error(a['prior']),
                    position=np.linalg.norm(p[:,:2]-actual[:,:2],axis=1).mean(),
                    travel=np.linalg.norm(actual[4,:2]-actual[0,:2]),frames=a['frames']))
                if k==1:
                    old=np.load(prev/'map.npz')['cloud']+gt['offset']
                    active=np.load(dest/'map.npz')['cloud']
                    scans=[np.load(d/str(j)/'scan.npy') for j in range(5)]
                    world=[s@rot(h[2]).T+h[:2] for s,h in zip(scans,p)]
                    proposal=np.vstack(world[:2])
                    for method,ref,obj in [('frozen',old,a['prior']),
                          ('semantic',old,a['obj']),('replace',proposal,a['obj']),
                          ('select',active,a['obj'])]:
                        errs=[]
                        for j in [3,4]:
                            # Same coarse start for every map, no beacon pose input.
                            pose,q=align(scans[j],ref,i,[5.2,0,0],mode='all')
                            errs.append(np.linalg.norm(pose[:2]-actual[j,:2]))
                        loss=np.mean([change(ref,x) for x in world[3:]])
                        methods.append(dict(run=root.name,method=method,
                            mismatch=loss,max_pos=max(errs),obj=error(obj),
                            ok=int(max(errs)<.15 and error(obj)<.12 and loss<.05)))
                    for kind in ['clean','one_bad','persistent','shared','missing']:
                        corrupt=[x.copy() for x in world]
                        if kind=='one_bad':corrupt[0]+=[.30,0]
                        if kind=='persistent':
                            for x in corrupt[:3]:x+=[.30,0]
                        if kind=='shared':
                            for x in corrupt:x+=[.30,0]
                        if kind=='missing':
                            rgb=cv2.imread(str(d/'0/final.png'))
                            rgb[(rgb[:,:,0]>95)&(rgb[:,:,1]>95)&(rgb[:,:,2]<35)]=0
                            assert project(rgb,np.load(d/'0/depth.npy'))[0] is None
                            chosen=old;swap=False
                        else:chosen,_,_,swap=select(old,corrupt)
                        faults.append(dict(run=root.name,kind=kind,swap=int(swap),
                            reverse=change(world[2],chosen),
                            reject=int(swap and change(corrupt[2],chosen)>.04),
                            loss=np.mean([change(chosen,x) for x in world[3:]])))
                prev=dest
    save('sessions',rows);save('methods',methods);save('faults',faults)
    table=[]
    for m in ['frozen','semantic','replace','select']:
        sub=[x for x in methods if x['method']==m]
        delta=np.array([x['ok'] for x in methods if x['method']=='select'])-[
                        x['ok'] for x in sub]
        n=int(sum(delta!=0));w=int(sum(delta>0))
        table.append(dict(method=m,ok=sum(x['ok'] for x in sub),
             loss=np.mean([x['mismatch'] for x in sub]),
             pos=np.mean([x['max_pos'] for x in sub]),
             obj=np.mean([x['obj'] for x in sub]),wins=w,losses=n-w,
             p=binomtest(w,n).pvalue if n else 1))
    save('summary',table)
if __name__=='__main__':run()
