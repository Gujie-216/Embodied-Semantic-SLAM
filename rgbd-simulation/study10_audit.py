"""Verify the map, query history and search outcomes after a complete run."""
from pathlib import Path
import sys,csv,json,math
import numpy as np
from study10_eval import save

def audit(root):
    assert (root/'atlas.osa').stat().st_size>10000
    rows=[]
    for angle in [90,180]:
        folder=root/'search'/str(angle)
        attempts=json.loads((folder/'search.json').read_text())
        for r in attempts:
            log=(folder/f"try{r['attempt']}"/'orb.log').read_text()
            p=r['estimate'];gt=r['truth']
            tracked=bool(p and p[0]==2 and 'Relocalized!!' in log)
            error=np.linalg.norm(np.subtract(p[1:3],gt[:2]))*1000 if tracked else None
            deg=abs(math.degrees(math.remainder(p[3]-gt[2],math.tau))) if tracked else None
            rows.append(dict(start_deg=angle,turns=r['attempt'],actual_deg=math.degrees(gt[2]),
                        error_mm=error,heading_error_deg=deg,passed=int(tracked and error<=150 and deg<=5)))
    save(root/'search.csv',rows)
    with (root/'sessions.csv').open() as f:trials=list(csv.DictReader(f))
    start_rows=[]
    for x in sorted({r['start'] for r in trials},key=float):
        a=[r for r in trials if r['start']==x]
        def mean(k):
            vals=[float(r[k]) for r in a if r[k]]
            return np.mean(vals) if vals else None
        start_rows.append(dict(start_x=x,n=len(a),relocalized=sum(int(r['relocalized']) for r in a),
              init_mm=mean('init_mm'),angle_deg=mean('angle_deg'),stop_m=mean('stop_m')))
    save(root/'starts.csv',start_rows)
if __name__=='__main__':audit(Path(sys.argv[1]))
