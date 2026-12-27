from tum import *
from scipy.stats import binomtest
def readcsv(name):return list(csv.DictReader(open(D/(name+'.csv'))))
def calc():
    summary=[];stats=[]
    for file in ['multi','long']:
        data=readcsv(file)
        for scene in dict.fromkeys(x['scene'] for x in data):
            rows=[x for x in data if x['scene']==scene]
            def vec(mode,k):
                return np.array([float(x[k]) for x in rows if x['mode']==mode])
            for mode in dict.fromkeys(x['mode'] for x in rows):
                def v(k):return vec(mode,k)
                summary.append(dict(file=file,scene=scene,mode=mode,n=len(v('ate')),
                    ate=v('ate').mean(),sd=v('ate').std(ddof=1),box=v('box').mean(),
                    scatter=v('scatter').mean(),hits=sum(v('hit')),bad=sum(v('bad')),
                    fp=sum(v('fp')),loops=sum(v('loops')),max_it=max(v('it'))))
                if scene!='clean' and mode!='joint':
                    d=v('ate')-vec('joint','ate')
                    w=int(sum(d>0));n=int(sum(d!=0))
                    stats.append(dict(file=file,scene=scene,mode=mode,
                         delta=d.mean(),wins=w,loss=n-w,p=binomtest(w,n).pvalue if n else 1))
    save('summary',summary);save('paired',stats)
    for m in ['batch','new']:
        a=[x for x in readcsv('timing') if x['mode']==m]
        print(m,np.median([float(x['ms']) for x in a]),np.mean([float(x['ate']) for x in a]))
if __name__=='__main__':calc()
