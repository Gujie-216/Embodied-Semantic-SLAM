"""Read a specific committed version or the newest version of red_box_01."""
import sqlite3,sys,json
from pathlib import Path
def query(path,seq=None):
    db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    try:
        row=db.execute("""SELECT seq,id,x,y,state FROM history
            WHERE id=? AND (? IS NULL OR seq=?) ORDER BY seq DESC LIMIT 1""",
            ('red_box_01',seq,seq)).fetchone()
    finally:
        db.close()
    if row is None:return {'state':'unknown','current':None}
    n,uid,x,y,status=row
    visible=status in ('learned','same','moved')
    return dict(version=n,id=uid,state=status,last_observed=[x,y],current=[x,y] if visible else None)
if __name__=='__main__':
    print(json.dumps(query(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else None)))
