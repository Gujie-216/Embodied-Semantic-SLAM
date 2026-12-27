from score import *
for mode in modes:
    for i in range(12):
        d=Path('raw')/str(i)/mode
        a=read(d/'run.json')
        if 'laser' in a:
            p=walls(np.load(d/'start.npy'))[0]
            assert np.linalg.norm(p-a['laser'])<1e-5
        if a.get('recovered'):
            q=walls(np.load(d/'retry.npy'))[0]
            assert np.linalg.norm(q-a['pos'])<1e-5 and np.linalg.norm(p-q)<=.1
        assert (d/'change.json').exists()==(mode in ['halt','moved'])
print('96 records checked')
