"""Replay the same observations. A simulated fault affects only the localization channel."""
from study15_score import *
def replay(cache):
    rows=[]
    for scenario in ['clean','drop2','drop23','shift2','shift2_low']:
        for variant,opts in [('full',{}),('no_visual',dict(use_visual=False)),
                ('no_wheel',dict(use_wheel=False)),('constant25',dict(use_wheel=False,use_visual=False)),
                ('tight',dict(limit=.03)),('loose',dict(limit=.12))]:
            for tag,sequence in cache.items():
                model=Estimator(sequence[0][0]['scene'],**opts)
                for key,a,w,boxes,truth,info,online,motion in sequence:
                    p=a['pose'];n=a['inliers'];j=key['step']
                    if (j==2 and scenario.startswith('drop')) or (j==3 and scenario=='drop23'):
                        p=None;n=0
                    if j==2 and scenario.startswith('shift') and p is not None:
                        p=[p[0]+.30,*p[1:]]
                        if scenario=='shift2_low':n=40
                    pred,diag=model.update(p,n,w,boxes)
                    if scenario=='clean' and variant=='full':assert pred==online
                    if j:
                        rows.append(dict(**key,scenario=scenario,variant=variant,
                            **assess(pred.get('adaptive'),truth,info)))
    save('replay',rows)
    result=[]
    for s in sorted(set(a['scenario'] for a in rows)):
        for v in sorted(set(a['variant'] for a in rows)):
            subset=[a for a in rows if a['scenario']==s and a['variant']==v]
            for step in [0,2,3,4]:
                q=[a for a in subset if not step or a['step']==step]
                result.append(dict(scenario=s,variant=v,step=step,**stats(q)))
    save('ablation',result)
    sensitivity=[]
    for threshold in [.05,.075,.1,.125,.15,.175,.2,.25,.30]:
        q=[x[-1] for seq in cache.values() for x in seq[1:] if x[-1]['residual'] is not None]
        sensitivity.append(dict(threshold=threshold,**{k:sum(a['label']==y and
            int(a['residual']>threshold)==p for a in q)
            for k,y,p in [('tp',1,1),('tn',0,0),('fp',0,1),('fn',1,0)]}))
    save('thresholds',sensitivity)
if __name__=='__main__':replay(run())
