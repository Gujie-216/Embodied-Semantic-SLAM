"""Read-only query in a fresh process. Never return a stale point as current."""
import sqlite3,sys,json
from pathlib import Path
def query(file,object_id):
    conn=sqlite3.connect(Path(file).resolve().as_uri()+'?mode=ro',uri=True)
    try:
        row=conn.execute('SELECT x,y,state FROM memory WHERE id=?',(object_id,)).fetchone()
    finally:
        conn.close()
    if row is None:return dict(id=object_id,state='unknown',current=None)
    x,y,state=row
    return dict(id=object_id,state=state,last_observed=[x,y],
                current=[x,y] if state in ('learned','same','moved') else None)
if __name__=='__main__':
    print(json.dumps(query(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else 'red_box_01')))
