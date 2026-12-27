"""Two separate simulator restarts at known docks per reference map."""
from robot import simulator,capture,track,wrap,advance
from depth import plane
from pathlib import Path
from world import layout
from belief import room
import numpy as np
import json,sys
def survey(i,root):
    ref={'front':[],'rear':[]}
    dest=Path(root)/str(layout(i))
    for side in [0,1]:
        d=dest/str(side);pred=np.zeros(3);old=pred.copy()
        with simulator(d,i,'clean',side) as (b,_):
            for look in ['front','rear']:
                if look=='rear':b.step(np.pi,0.,'turn')
                mm=capture(b,look);X=b.scan('scan_'+look)
                pred=advance(pred,old,b.pose);old=b.pose.copy()
                pred=track(X,pred,room(i%12,'active')['width'])
                assert pred is not None
                feat=plane(mm,pred,look)
                print(i,side,look,feat,flush=True)
                assert feat['n']>=35 and feat['ratio']>=.65
                b.events[-1].update(p=pred.tolist(),od=old.tolist(),plane=feat)
                ref[look].append(feat['x'])
            (d/'record.json').write_text(json.dumps(b.events))
    (dest/'reference.json').write_text(json.dumps(ref,indent=2))
if __name__=='__main__':survey(int(sys.argv[1]),sys.argv[2])
