from score import *
count=0
for i in range(12):
    M=read(Path(f'maps/{i}.json'))['landmarks']
    for mode in modes:
        d=Path('raw')/str(i)/mode
        a=read(d/'run.json')
        if mode=='mirror':
            x=np.loadtxt(d/'truth.csv',delimiter=',')[0]
            b=np.loadtxt(d.parent/'lost/truth.csv',delimiter=',')[0]
            assert abs(x[1]+b[1]-10)<.01 and abs(x[2]+b[2])<.01 and np.cos(x[3]-b[3])<-.999
        for j,e in enumerate(z for z in a['events'] if 'C' in z):
            X=clip(np.load(d/f'scan{j}.npy'),a['fov'])
            C=candidates(X,e['used'],M,2.55 if mode=='corridor' else 3.35)
            assert len(C)==len(e['C'])
            for x,y in zip(C,e['C']):
                assert np.allclose(x['p'],y['p']) and abs(x['score']-y['score'])<1e-6
            count+=1
print('Recomputed',count,'views and verified all mirror starts')
