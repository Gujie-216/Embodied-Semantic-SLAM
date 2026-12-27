from score import *
def main():
    rows=[]
    for i in range(12):
        d=Path('archive')/str(i);a=read(d/'run.json')
        t=np.loadtxt(d/'truth.csv',delimiter=',')[a['idx']]
        M=read(Path(f'maps/{i}.json'))['landmarks']
        X=clip(np.load(d/'start.npy'),180)
        obs={k:v for k,v in a['events'][0]['obs'].items() if k in keys}
        for case,y in [('normal',obs),('none',{}),('shift',{k:np.add(v,[.6,.45]) for k,v in obs.items()}),
                       ('swap',{'green' if k=='blue' else 'blue' if k=='green' else k:v for k,v in obs.items()})]:
            C=candidates(X,y,M,3.35)
            for name,accept in [('top',True),('wall',C[0]['wall']>.42),
                                ('margin',C[0]['score']-C[1]['score']>.18),
                                ('full',decide(C,y))]:
                e,b,ok=error(C[0]['p'],t)
                rows.append(dict(seed=i,case=case,rule=name,accepted=int(accept),
                    correct=int(accept and ok),wrong=int(accept and not ok),flipped=int(accept and b>150)))
    save('risk',rows)
if __name__=='__main__':main()
