from study16_score import *
def turns():
    table=[]
    for d in sorted((R/'turns').glob('turn*')):
        info=load(d/'scene.json');i=info['layout']
        gt=np.loadtxt(d/'truth.csv',delimiter=',')
        files=sorted((R/'input').glob(d.name+'_*'))
        for j,f in enumerate(files):
            a=load(f/'output.json')
            raw=load(R/'log'/f.name/str(i)/'result.json')
            truth=nearest(gt,a['t'])[1:4]
            assert raw['matched']==int(a['pose'] is not None)
            pos=deg=box=None
            if a['pose'] is not None:
                assert np.allclose(a['pose'],Filter(i).base.align(raw['pose']))
                e=delta(np.array(a['pose']),truth)
                pos=1000*np.linalg.norm(e[:2]);deg=abs(np.degrees(e[2]))
            if a['point'] is not None:
                box=1000*np.linalg.norm(np.array(a['point'])-[info['x'],info['y']])
            table.append(dict(tag=d.name,step=j,time=a['t'],gyro_deg=np.degrees(a['gyro']),
                truth_deg=np.degrees(truth[2]),matched=raw['matched'],inliers=raw['inliers'],
                pos=pos,deg=deg,box=box,joint=int(pos is not None and pos<=150 and
                    deg<=5 and box is not None and box<=100)))
    assert len(set(a['tag'] for a in table))==6
    save('turns',table)
def diagnose():
    q=[r for r in read('online') if r['mode']=='active']
    out=[]
    for step in [1,2,3,4]:
        for typ in ['all','isolated','compound']:
            z=[d for d in q if int(d['step'])==step and (typ=='all' or
               (typ=='isolated')==(d['wheel_fault']=='0' and d['imu_fault']=='0'))]
            if not z:continue
            out.append(dict(step=step,subset=typ,n=len(z),
                **{s:sum(d['state']==s for d in z) for s in
                   ['agree','wheel','imu','vision','uncertain','lost']},
                protected=sum(d['write']=='0' for d in z),
                bad=sum(int(d['bad']) for d in z),valid=sum(int(d['valid']) for d in z)))
    save('isolation',out)
    checks=[]
    for m in ['0.85','0.2','0.06']:
        z=[d for d in q if d['mu']==m and d['step']=='1']
        for k in ['wheel','imu']:
            a=[d for d in z if int(d[k+'_fault'])]
            checks.append(dict(mu=m,sensor=k,n=len(z),large=len(a),
                identified=sum(r['state']==k for r in a),false_alarm=sum(
                r['state']==k and r[k+'_fault']=='0' for r in z),
                mean_mm=avg(float(r[k+'_mm']) for r in z)))
    save('diagnosis',checks)
if __name__=='__main__':turns();diagnose()
