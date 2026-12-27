"""Read a single recorded run, e.g. python3 inspect_run.py 12 repair."""
from pathlib import Path
import argparse
from score import read,evaluate
def show(i,mode,root):
    d=Path(root)/str(i)/mode
    a=read(d/'run.json')
    if 'hold' in a:print('stopped samples',len(a['hold']),'release',round(a['restored']-a['start'][1],2))
    for e in a['events']:
        if e['label']=='arrival':
            print('arrival observations',list(e['obs']));continue
        if 'q' not in e:
            print(e['label'],'insufficient geometry');continue
        m=e['evidence'];action=e.get('action')
        print(e['label'],'rays',m['support'],'votes',round(m['structure'],3),m['vision'],
              'q(A)',round(e['q'],4),'next (rad,m)',
              (action['yaw'],action['length']) if action else '-')
        if 'votes' in e:print('  cylinder counts',e['votes'])
    if 'proposal' in a:print('proposal',a['proposal'])
    print('pose',a.get('pos'),'reason',a['reason'])
    r=evaluate(d)
    print({k:round(float(r[k]),4) for k in ('recovered','wrong','refused','success',
                                            'explore_s','explore_m','min_free')})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('seed',type=int);p.add_argument('mode')
    p.add_argument('--root',default='raw')
    args=p.parse_args();show(args.seed,args.mode,args.root)
