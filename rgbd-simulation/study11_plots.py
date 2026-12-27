from study11_analysis import read,Path,sys,np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
root=Path(sys.argv[1])
def export(fig,name):
    fig.tight_layout()
    for ext in ['png','pdf']:fig.savefig(root/(name+'.'+ext),dpi=230)
    plt.close(fig)
c1='#11756a';c2='#bc4c24';c3='#396c9c'
fig,axes=plt.subplots(1,2,figsize=(8.6,3.3))
cross=read(root/'cross.csv')
for ax,name,label in zip(axes,['map','v1_0'],['A   Mapping frames','B   Changed-layout revisits']):
    mat=np.zeros((3,3))
    for row in cross:
        if row['frame']==name:mat[int(row['source']),int(row['destination'])]=int(row['inliers'])
    ax.imshow(mat,cmap='GnBu',vmin=0,vmax=400)
    for (i,j),val in np.ndenumerate(mat):
        ax.text(j,i,str(int(val)),ha='center',va='center',color='white' if val>240 else '#162835',fontsize=12)
    ax.set(xticks=range(3),yticks=range(3),title=label,xlabel='Loaded map',ylabel='Image source')
export(fig,'maps')
fig,ax=plt.subplots(1,2,figsize=(10,3.7))
for pos,(path,color,title) in enumerate([(root,c2,'Baseline'),(root/'aligned',c1,'Aligned')]):
    table=read(path/'summary.csv')[0]
    values=[int(table[k]) for k in ('first','locked','nav','state_ok','joint')]
    bars=ax[0].bar(np.arange(5)+.34*(pos-.5),values,.34,color=color,label=title)
    ax[0].bar_label(bars,fontsize=8)
    b=read(path/'budget.csv')
    ax[1].plot([int(x['max_turns']) for x in b],[int(x['completed']) for x in b],
               color=color,marker='o',label=title)
ax[0].set_xticks(range(5),['First','Search','Navigate','State','Joint'])
ax[0].set(title='A   Success by stage',ylim=(0,31),ylabel='Runs out of 24')
ax[1].set(title='B   Joint success by search budget',ylim=(0,25),xticks=range(5),xlabel='Maximum turns',ylabel='Runs out of 24')
for a in ax:a.legend(frameon=False,ncol=2,fontsize=8)
export(fig,'stages')
fig,axes=plt.subplots(1,3,figsize=(11,3.6))
for j,ax in enumerate(axes):
    for changed,color in [(0,c3),(1,c2)]:
        f=root/'aligned'/f'm{j}'/f'v{changed}_180'
        gt=np.loadtxt(f/'truth.csv',delimiter=',')
        ax.plot(gt[:,1],gt[:,2],color=color,lw=1.4,label=['Original','Changed'][changed])
    ax.set(title=['M0  Single doorway','M1  Shelves','M2  Two doorways'][j],
           xlabel='World X (m)',ylabel='World Y (m)',ylim=(-.26,.26))
    for x in [[3.05],[3.85],[3.35,5.65]][j]:ax.axvline(x,ls='--',lw=1,color='#888')
    ax.legend(frameon=False,fontsize=8)
export(fig,'routes')
