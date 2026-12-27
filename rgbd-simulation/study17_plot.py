from study17_score import *
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def export(fig,name):
    for a in fig.axes:
        a.spines[['top','right']].set_visible(False)
        a.grid(axis='y',alpha=.14)
    for ext in ['png','pdf']:fig.savefig(R/(name+'.'+ext),dpi=190)
    plt.close(fig)
teal,red,blue,gold='#00766c','#ba511f','#315d95','#96751a'
fig,(a,b)=plt.subplots(1,2,figsize=(10,3.5),layout='constrained')
d=read('summary');x=np.arange(4)
for j,(m,l,c) in enumerate([('three','Three sources',red),('rollback','Rollback',gold),
                            ('geometry','LiDAR',blue),('full','Active',teal)]):
    q=[float(t['box']) for t in d if t['group']=='cond' and t['method']==m]
    a.bar(x+(j-1.5)*.2,q,.2,label=l,color=c)
a.set_xticks(x,['Clean','Drift','Change','Both'])
a.legend(fontsize=8,ncol=2);a.set_ylim(0,550);a.set_title('Mean target error (mm)')
for mode,l,c in [('geometry','Geometry biased',red),('shared','Both references biased',blue)]:
    r=read('stress');u=[0,5,10,15,20,30,40]
    b.plot(u,[sum(int(t['passed']) for t in r if t['mode']==mode and int(t['cm'])==v) for v in u],'o-',label=l,color=c)
b.set_title('Semantic check / accepted out of 24');b.set_xlabel('Added Y bias (cm)');b.legend(fontsize=8)
export(fig,'comparison')
fig,axes=plt.subplots(1,2,figsize=(10,3.6),layout='constrained',sharey=True)
out=R/'trials/m0_c3_s1_r0';d=load(out/'result.json')
ref=np.load(R/'ref/m0/cloud.npy');pts=np.load(out/'query/scan.npy')
for a,p,title in zip(axes,[d['base']['pose'],d['geometry']],['Common drift','After scan registration']):
    q=pts@rot(p[2]).T+p[:2]
    a.scatter(*ref.T,s=4,color=blue,label='Reference')
    a.scatter(*q.T,s=3,color=red,label='Live scan')
    a.scatter(*p[:2],s=50,marker='^',color=teal)
    a.set_aspect('equal');a.set_title(title);a.set_xlabel('X (m)');a.legend(fontsize=8,ncol=2,loc='lower center')
export(fig,'registration')
