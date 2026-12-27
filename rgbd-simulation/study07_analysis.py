"""Synthetic lateral SLAM drift and paired statistics. Requires study07_eval first."""
from study07_eval import *
import csv
from scipy.stats import spearmanr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def read(file):
    with file.open() as f:
        return list(csv.DictReader(f))
def compare(root):
    raw=read(root/'decisions.csv')
    q=read(root/'quality.csv')
    dirs=[root/x['run'] for x in q]
    n=len(dirs)
    rng=np.random.default_rng(710)
    bootstrap=rng.integers(0,n,(20000,n))
    rows=[]
    for rate in [-.04,-.02,-.01,0,.01,.02,.04]:
        for f in dirs:
            _,items=trial(f,rate,True)
            for x in items:
                x['drift_mm_per_m']=rate*1000
            rows.extend(items)
    save(root/'stress_decisions.csv',rows)
    assert [(x['run'],x['method'],x['status']) for x in rows if x['drift_mm_per_m']==0]==[(x['run'],x['method'],x['status']) for x in raw]
    methods=['fixed50','fixed100','study06','multi_gate','multi_fused']
    table=[]
    for rate in sorted(set(x['drift_mm_per_m'] for x in rows)):
        for method in methods:
            group=[x for x in rows if x['method']==method and x['drift_mm_per_m']==rate]
            joint=[int(a['status']=='reject' and b['status']=='correct') for a,b in zip(group[::2],group[1::2])]
            table.append(dict(rate=rate,method=method,joint=sum(joint),N=len(joint)))
    save(root/'stress.csv',table)
    pairs=[]; correlations=[]
    for f in dirs:
        def group(m):
            return [x for x in raw if x['run']==f.name and x['method']==m and x['blocked']=='0']
        a,b=group('study06'),group('multi_fused')
        matches=[(float(x['error_mm']),float(y['error_mm'])) for x,y in zip(a,b) if x['status']==y['status']=='correct']
        if matches:
            e1,e2=np.mean(matches,axis=0)
            pairs.append(dict(run=f.name,common=len(matches),study06_mm=e1,fused_mm=e2,change_mm=e2-e1))
        log=read(f/'odometry.csv')
        z=[(abs(float(x['orb_y'])-(float(x['command_y'])+float(x['flow_y']))/2),abs(float(x['orb_y'])-float(x['gt_y']))) for x in log if x['orb_y']]
        correlations.append(dict(run=f.name,spearman_y=spearmanr(*zip(*z))[0]))
    save(root/'agreement.csv',correlations);save(root/'common.csv',pairs)
    delta=np.array([p['change_mm'] for p in pairs])
    if len(delta)==n:
        lo,hi=np.percentile(delta[bootstrap].mean(axis=1),[2.5,97.5])
        signs=np.array(list(itertools.product([-1,1],repeat=n)))
        p=np.mean(np.abs(signs@delta)>=abs(delta.sum())-1e-10)
        save(root/'error_stats.csv',[dict(change_mm=delta.mean(),low=lo,high=hi,paired_p=p)])
    fig,ax=plt.subplots(1,2,figsize=(11,4))
    for method,mark in zip(methods,'os^Dx'):
        s=[x for x in table if x['method']==method]
        ax[1].plot([x['rate'] for x in s],[x['joint'] for x in s],marker=mark,label=method,alpha=.8)
    ax[1].set(xlabel='Injected SLAM drift (mm / m)',ylabel='Successful pairs out of 24',title='B   Synthetic stress test')
    ax[1].legend(fontsize=8,frameon=False,ncol=2)
    ax[1].set_ylim(0,30)
    for r in pairs:
        ax[0].plot([0,1],[r['study06_mm'],r['fused_mm']],marker='o',label=r['run'])
    ax[0].set_xticks([0,1],['Study06','Multi-source fusion'])
    ax[0].set(xlim=(-.2,1.3),ylabel='Common-answer error (mm)',title='A   Recorded trajectories')
    ax[0].legend(fontsize=7,frameon=False,ncol=2)
    fig.tight_layout()
    for ext in ['png','pdf']:
        fig.savefig(root/('comparison.'+ext),dpi=220)
if __name__=='__main__':
    compare(Path(sys.argv[1]))
