from score import *
from fusion import refine
rows=[]
for root in ['raw','active']:
    for i in range(12):
        d=Path(root)/str(i)/'first'
        data=read(d/'events.json');events=data['events']
        mem=read(d/'memory.json')
        assert all(k in events[0]['obs'] for k in ['tall','short'])
        for mode in ['original','no_fixed','last_only']:
            e=copy.deepcopy(events)
            for ev in e:
                if mode=='no_fixed':
                    ev['obs']={k:v for k,v in ev['obs'].items() if k=='tall'}
                if mode=='last_only' and ev!=e[-1]:ev['obs'].pop('tall',None)
            result=refine(e)
            if mode=='original':
                assert np.allclose(mem['joint'],result['joint'],atol=1e-7)
            rows.append(dict(root=root,seed=i,mode=mode,
                error=np.linalg.norm(np.array(result['joint'])-data['goal'])))
save('ablation',rows)
for key in ['raw','active']:
    for mode in ['original','no_fixed','last_only']:
        print(key,mode,np.mean([x['error'] for x in rows if x['root']==key and x['mode']==mode]))
