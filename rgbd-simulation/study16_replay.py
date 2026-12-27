"""Paired counterfactual faults. All use the saved camera observations and raw probes."""
from study16_score import *
from math import comb
def replay(seq,variant,scenario,th=.16):
    f=Filter(seq[0][0]['scene'],variant,th)
    for k,a,w,imu,boxes,truth,target,original in seq:
        j=k['step'];p=a['pose'];imu=imu.copy();w=w.copy()
        if scenario=='online':
            if j==2 and p is not None:p=[p[0],p[1]+.35,p[2]]
            if j==3:p=None
        if scenario in ('loss1','loss2','loss3') and 1<=j<=int(scenario[-1]):p=None
        if j==2:
            if scenario in ('vision','vi_same','vi_opposite','all_same') and p:
                p=[p[0],p[1]+.35,p[2]]
            if scenario in ('imu','vi_same','vi_opposite','all_same'):
                imu['inc']=(np.array(imu['inc'])+[0,-.35 if scenario=='vi_opposite' else .35,0]).tolist()
        if j>=2 and scenario in ('wheel','all_same'):w[1]+=.35
        pred=f.update(p,a['inliers'],w,imu,boxes)
        score=assess(pred,truth,target)
        if variant=='full' and scenario=='online' and th==.16:assert score==original
        if j:yield dict(**k,variant=variant,scenario=scenario,threshold=th,**score)
def paired(rows,variants):
    table=[]
    for v in variants[1:]:
        for metric in ['pos','bad','joint','fresh']:
            vals={}
            for a in rows:
                if a['scenario']=='online' and a['variant'] in (v,'full'):
                    vals.setdefault((a['tag'],a['variant']),[]).append(a[metric])
            diff=[]
            for tag,k in vals:
                if k!='full':continue
                d=np.mean(vals[tag,v])-np.mean(vals[tag,k])
                diff.append(float(d if metric in ('pos','bad') else -d))
            win=sum(x>0 for x in diff);loss=sum(x<0 for x in diff);n=win+loss
            p=min(1.,2*sum(comb(n,i) for i in range(min(win,loss)+1))/2**n)
            table.append(dict(reference=v,metric=metric,better=win,worse=loss,
                tie=len(diff)-n,improvement=avg(diff),p=p))
    save('paired',table)
def run(cache):
    active=[seq for tag,seq in cache.items() if not tag.startswith('wait')]
    variants=['full','no_imu','no_wheel','equal','no_gate','no_zupt']
    rows=[];table=[]
    for s in ['online','clean','vision','imu','wheel','vi_same','vi_opposite',
              'all_same','loss1','loss2','loss3']:
        for v in variants if s=='online' else ['full']:
            q=[a for seq in active for a in replay(seq,v,s)]
            rows+=q
            for j in range(5):
                z=[a for a in q if not j or a['step']==j]
                table.append(dict(scenario=s,variant=v,step=j,**summary(z)))
    save('replay',rows);save('ablation',table);paired(rows,variants)
    sweep=[]
    for t in [.06,.10,.13,.16,.20,.25,.30,.40]:
        q=[a for seq in active for a in replay(seq,'full','online',t)]
        sweep.append(dict(threshold=t,**summary(q)))
    save('sweep',sweep)
    # Score single-fault isolation on the high-friction subset; commands unchanged.
    confusion=[]
    for s in ['clean','vision','imu','wheel','vi_same','vi_opposite','all_same']:
        q=[a for a in rows if a['scenario']==s and a['step']==2 and a['mu']==.85]
        confusion.append(dict(scenario=s,n=len(q),**{name:sum(a['state']==name for a in q)
            for name in ['agree','vision','wheel','imu','uncertain','lost']},
            bad=sum(a['bad'] for a in q),joint=sum(a['joint'] for a in q)))
    save('confusion',confusion)
    dist=[]
    for step in [1,2,3,4]:
        for m in [.85,.2,.06]:
            q=[a for a in rows if a['scenario']=='online' and a['variant']=='full'
               and a['step']==step and a['mu']==m]
            dist.append(dict(step=step,mu=m,**summary(q),wheel_fault=sum(a['wheel_fault'] for a in q),
                imu_fault=sum(a['imu_fault'] for a in q),**{name:sum(a['state']==name for a in q)
                for name in ['agree','vision','wheel','imu','uncertain','lost']}))
    save('by_surface',dist)
    comp=[]
    for name,seq in cache.items():
        if not name.startswith('wait'):continue
        row=dict(tag=name[5:])
        for mode,key in [('active',name[5:]),('wait',name)]:
            q=cache[key][-1]
            for metric in ['pos','pose_ok','joint','fresh','state']:
                row[mode+'_'+metric]=q[-1][metric]
            row[mode+'_turn']=q[0]['turn']
        comp.append(row)
    save('recovery',comp)
if __name__=='__main__':run(audit())
