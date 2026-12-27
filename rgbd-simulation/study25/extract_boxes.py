from pathlib import Path
import sys
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'study23'))
from multi import build,extract,read,np
for i in range(3):
    parts=[]
    for r in range(4):
        d=base.parent/'study23'/f'raw/m{i}r{r}'
        parts.append((*extract(d),read(d,'gt')))
    np.savez(base/f'public/box{i}.npz',**dict(zip('p A E O T B'.split(),build(parts))))
