"""Exploratory diagnostics only. Never alter primary predictions."""
from study13_score import *
def offsets():
    table=[]
    for i in range(3):
        f=Path(f'runs/study11/m{i}/map/trajectory.csv')
        t=np.loadtxt(f,delimiter=',')
        tail=t[(t[:,1]==2)&(t[:,6]>6.0)]
        dx=float(np.median(tail[:,2]-tail[:,6]))
        table.append(dict(scene=i,n=len(tail),dx=dx))
    save('offsets',table)
    return [r['dx'] for r in table]
def analyze():
    dx=offsets()
    corrected=[];scan=[]
    cases=list(online())
    for mode,i,side,h,logs,gt in cases:
        p=choose(h)
        if p<0:continue
        x,y,b=logs[p]['pose']
        def err(u):return 1000*math.hypot(u-gt[1],y-gt[2])
        angle=abs(math.degrees(math.remainder(b-gt[3],2*math.pi)))
        corrected.append(dict(mode=mode,scene=i,side=side,pred=p,
            raw=err(x),corrected=err(x-dx[p]),angle=angle,
            pass_raw=int(p==i and err(x)<=150 and angle<=5),
            pass_corrected=int(p==i and err(x-dx[p])<=150 and angle<=5)))
    save('correction',corrected)
    for mode in ['active','fixed']:
        for base in range(125,196,5):
            for margin in [.12,.18,.24]:
                correct=fa=wrong=0
                for action,i,side,h,logs,gt in cases:
                    if action!=mode:continue
                    def score(s):
                        k,e,g,t=feature(s)
                        b=sorted(s.values())[-2]
                        return k,s[k]-min(205,base+.55*max(0,b-100)),g
                    k,e,g=score(h[-1])
                    prev=[(v,m) for d,v,m in map(score,h[:-1]) if d==k and m>0]
                    if not prev or g<=0:continue
                    v,m=max(prev)
                    if e+v>=0 and g+m>=2*margin:
                        correct+=int(i==k)
                        fa+=int(i>=3)
                        wrong+=int(i<3 and i!=k)
                scan.append(dict(mode=mode,base=base,margin=margin,
                                 correct=correct,false_accept=fa,wrong=wrong))
    save('sweep',scan)
if __name__=='__main__':analyze()
