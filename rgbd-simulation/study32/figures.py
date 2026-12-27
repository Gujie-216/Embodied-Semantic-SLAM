"""Figures are regenerated from actual logs. English labels for manuscript reuse."""
import csv
from pathlib import Path
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle,Circle
from score import read
from belief import rot,opposite
from collections import Counter
out=Path('figures');out.mkdir(exist_ok=True)
mpl.rcParams.update({'font.size':10,'font.family':'DejaVu Sans','axes.spines.top':False,
 'axes.spines.right':False,'axes.edgecolor':'#8aa1aa','axes.labelcolor':'#243f50',
 'xtick.color':'#385766','ytick.color':'#385766','text.color':'#173748',
 'legend.frameon':False,'legend.fontsize':9,'svg.fonttype':'none'})
teal='#00796f';blue='#315d9a';red='#bc4d22';ink='#193443';grey='#637d8a'
def save(fig,name):
    for ext in ('png','svg'):fig.savefig(out/(name+'.'+ext),dpi=240,facecolor='white')
    plt.close(fig)
def load(i,m,root='raw'):
    d=Path(root)/str(i)/m
    return d,read(d/'run.json'),np.loadtxt(d/'truth.csv',delimiter=',')
def map_plot():
    d,a,t=load(0,'active')
    fig,ax=plt.subplots(figsize=(8,3.82));fig.subplots_adjust(.066,.16,.986,.968)
    s=a['scene'];w=s['width']
    ax.add_patch(Rectangle((-2.35,-w),14.7,2*w,ec=ink,fc='#f4f8f9',lw=1.3))
    for j,(x,y,dx,dy) in enumerate(s['blocks']):
        ax.add_patch(Rectangle((x-dx/2,y-dy/2),dx,dy,color=red if j==4 else grey))
    for k,(x,y) in s['centers'].items():
        ax.add_patch(Circle((x,y),.17,color={'blue':blue,'green':teal,'tall':red,'short':red}[k]))
        ax.text(x+.29,y-.11,k,fontsize=9)
    idx=a['idx'];start=a['start'][0]
    ax.plot(t[start:idx+1,1],t[start:idx+1,2],lw=2,c=teal)
    ax.plot(t[idx:,1],t[idx:,2],lw=2,c=blue,ls='--')
    for j,e in enumerate(a['events'][:-1]):
        x,y=t[e['idx'],1:3];ax.scatter(x,y,color=teal,ec='white',s=30,zorder=5)
    ax.scatter(*t[-1,1:3],s=40,marker='s',color=blue)
    x,y=t[start,1:3];ax.scatter(10-x,-y,color=grey,marker='x',s=44)
    ax.text(x-.64,y+.4,'Start A',color=teal)
    ax.text(8.2,.43,'Alternative B',color=grey)
    ax.annotate('Hidden wall',xy=(1.39,-2.86),xytext=(2.66,-3.02),color=red,
                arrowprops=dict(arrowstyle='->',color=red))
    ax.annotate('Stop',xy=t[-1,1:3],xytext=(.60,1.70),color=blue,
                arrowprops=dict(arrowstyle='->',color=blue))
    ax.set(aspect='equal',xlim=(-2.55,12.55),ylim=(-3.57,3.57),xlabel='Map x (m)',ylabel='Map y (m)')
    save(fig,'01_map')
def drift_plot():
    fig,ax=plt.subplots(figsize=(8,2.8));fig.subplots_adjust(.1,.21,.98,.96)
    for root,i,col,label,style in [('raw',18,red,'Start 18','-'),('probe',18,ink,'18 with command log','--'),('probe',19,blue,'19 with command log','-')]:
        _,a,t=load(i,'prolonged',root);u=t[a['start'][0]:];u=u[u[:,0]<=a['restored']]
        ax.plot(u[:,0]-u[0,0],np.linalg.norm(u[:,1:3]-u[0,1:3],axis=1)*1e3,
                color=col,label=label,ls=style,lw=2.6 if root=='raw' else 1.4)
    ax.axhline(10,c=grey,ls=':',lw=1);ax.text(37,13,'10 mm diagnostic alert',size=9,color=grey)
    ax.set(xlabel='Time under restricted localization (s)',ylabel='Displacement (mm)',xlim=(0,62),ylim=(-2,68))
    ax.legend(loc='upper left');save(fig,'02_hold')
def belief_plot():
    fig,ax=plt.subplots(figsize=(8,2.95));fig.subplots_adjust(.10,.2,.74,.96)
    for m,col,l,sty in [('active',teal,'Intact map','o-'),('pulse',blue,'One reversed vote','s--'),('alias',red,'Stale wall','^:')]:
        _,a,_=load(0,m);v=[e['q'] for e in a['events'] if 'q' in e]
        ax.plot(range(len(v)),v,sty,lw=2,color=col,label=l,ms=6)
    for value in [.03,.97]:ax.axhline(value,color=grey,lw=.9,ls='--')
    ax.set(xlim=(-.12,4.12),ylim=(-.04,1.04),xticks=np.arange(5),yticks=[0,.25,.5,.75,1],
           xlabel='View index',ylabel='Weight for end A')
    ax.legend(loc='center left',bbox_to_anchor=(1,.5));save(fig,'03_evidence')
def paired_plot():
    data=list(csv.DictReader(open('trials.csv')))
    fig,aa=plt.subplots(1,2,figsize=(8,3.1));fig.subplots_adjust(.084,.22,.975,.88,wspace=.30)
    for ax,k,label in zip(aa,['explore_s','explore_m'],['Decision time (s)','Exploration distance (m)']):
        vals=np.array([[float(x[k]) for x in sorted(data,key=lambda z:int(z['seed'])) if x['mode']==m]
                     for m in ['fixed','active','stride']])
        assert vals.shape==(3,24)
        ax.plot(vals,color='#91a8b5',alpha=.37,lw=.78)
        ax.plot(vals.mean(1),color=ink,lw=1.4)
        for j,(v,col) in enumerate(zip(vals.mean(1),[grey,teal,blue])):
            ax.plot(j,v,'o',c=col,ms=7)
            ax.annotate(f'{v:.2f}',(j,v),xytext=(0,9),textcoords='offset points',ha='center',size=9,color=ink)
        ax.set(xticks=[0,1,2],xticklabels=['Short','Active','Long'],xlim=(-.32,2.32))
        ax.set_title(label,loc='left',fontsize=10);ax.margins(y=.2);ax.grid(axis='y',color='#dfe9ec')
    fig.text(.52,.035,'Thin lines connect matched starts. Dark lines connect means.',ha='center',size=9,color=grey)
    save(fig,'04_cost')
def cylinders():
    d,a,t=load(12,'repair');X=np.load(d/'scan2.npy');p=np.array(a['events'][2]['local'])
    M=read('maps/0.json')['landmarks']
    fig,axes=plt.subplots(1,2,figsize=(8,3.2));fig.subplots_adjust(.088,.19,.965,.88,wspace=.08)
    for ax,z,label,co in zip(axes,[p,opposite(p)],['A  /  verified pose','B  /  doorway proposal'],[teal,red]):
        pts=X@rot(z[2]).T+z[:2];ax.scatter(*pts.T,s=3,c=grey)
        for k in ('green','blue','short'):
            center=M[k]
            mask=abs(np.linalg.norm(pts-center,axis=1)-.17)<.055
            ax.add_patch(Circle(center,.17,ec=co,fc='none',lw=1.4))
            ax.scatter(*pts[mask].T,s=8,c=co)
            ax.text(center[0]+.25,center[1]-.08,str(int(mask.sum()))+' hits',color=co,fontsize=9)
        ax.set(xlim=(2.4,6.5),ylim=(-1.9,1.35),aspect='equal',xlabel='Map x (m)')
        ax.set_title(label,color=co,fontsize=10,loc='left');ax.grid(color='#edf2f4')
    axes[0].set_ylabel('Map y (m)');save(fig,'05_crosscheck')
def blocked():
    fig,axes=plt.subplots(1,2,figsize=(8,3.35));fig.subplots_adjust(.09,.18,.965,.88,wspace=.22)
    for ax,i in zip(axes,[0,1]):
        d,a,t=load(i,'blocked');x=np.load(d/'scan0.npy');e=a['events'][0]
        pose=np.array(e['local'])
        ax.scatter(*x.T,color=grey,s=4)
        v=rot(-pose[2])@np.array([1.47,0])
        ax.plot([0,v[0]],[0,v[1]],ls='--',color=red,lw=1.5)
        ax.add_patch(Circle((0,0),.31,ec=ink,fc='#e1eff1'))
        if 'action' in e:
            step=e['action'];v=rot(step['yaw']-pose[2])@np.array([step['length'],0])
            ax.annotate('',xy=v,xytext=(0,0),arrowprops=dict(arrowstyle='-|>',lw=2.5,color=teal))
        ax.set_title('Start 0  /  change heading' if i==0 else 'Start 1  /  stop',fontsize=10,loc='left')
        ax.set(aspect='equal',xlim=(-.65,1.95),ylim=(-1.05,1.05),xlabel='Forward (m)')
        ax.grid(color='#e4edf0');ax.set_axisbelow(True)
    axes[0].set_ylabel('Left (m)');save(fig,'06_guard')
if __name__=='__main__':
    map_plot();drift_plot();belief_plot();paired_plot();cylinders();blocked()
