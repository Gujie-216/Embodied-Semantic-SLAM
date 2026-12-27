"""Hold one map's calibration out. Keep RGB-D localization on its proper atlas."""
from study14_score import *
def transfer():
    rows=list(csv.DictReader((R/'frames.csv').open()))
    params=[Model(i).scale for i in range(3)]
    result=[]
    for i in range(3):
        model=Model(i)
        idx=np.unique(np.floor(model.w/.25),return_index=True)[1]
        v,w=model.v[idx],model.w[idx]
        uniform=v@w/(v@v)
        mask=model.w<=4
        v,w=model.v[mask],model.w[mask]
        short=v@w/(v@v)
        other=np.mean([p for k,p in enumerate(params) if k!=i])
        for kind,k in [('identity',1),('own',params[i]),('other_two',other),
                       ('binned',uniform),('first4',short)]:
            errors=[]
            for row in rows:
                if int(row['scene'])!=i or row['ctrl']!='fusion':continue
                if row['method']!='raw' or int(row['step'])>=4 or not row['pos_mm']:continue
                x=float(row["x"])
                tag=f"m{i}_c{row['changed']}_r{row['start']}_{row['step']}"
                px,py,_=read(R/"input"/tag/"output.json")["estimates"]["raw"]["pose"]
                err=1000*math.hypot(k*px-x,py-float(row["y"]))
                errors.append(err)
            result.append(dict(scene=i,calibration=kind,factor=k,n=len(errors),
                               mean_mm=np.mean(errors),p95_mm=np.percentile(errors,95)))
    save('transfer',result)
if __name__=='__main__':transfer()
