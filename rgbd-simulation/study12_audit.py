from study12_policy import *
records=[]
for i in range(6):
    tag=f'on{i}_g1'
    files=sorted((R/'input').glob(tag+'_*'))
    assert 1<=len(files)<=3
    truth=np.loadtxt(R/'worlds'/tag/'truth.csv',delimiter=',',ndmin=2)
    for j,f in enumerate(files):
        a=json.loads((f/'choice.json').read_text())
        scores={}
        for d in range(3):
            b=json.loads((R/'log'/f.name/str(d)/'result.json').read_text())
            scores[d]=b['inliers'] if b['matched'] else 0
        p=decide(scores,width(f),'semantic',188)
        assert p==a['pred'] and (p<0 or j==len(files)-1)
        angle=np.degrees(truth[np.argmin(abs(truth[:,0]-a['t'])),3])
        records.append(dict(scene=i,step=j,time=a['t'],heading=angle,
                            M0=scores[0],M1=scores[1],M2=scores[2],pred=p))
    assert len(files)==3 or p>=0
    print(tag,len(files),p)
save('online',records)
