"""Offline stress tests on recorded views. Never modify the historical records."""
from study17_score import *
def stress():
    rows=[];alerts=[];journal=[]
    for out in sorted((R/'trials').glob('m*')):
        d=load(out/'result.json');i=d['i'];tag=d['tag']
        mem=load(R/'ref'/f'm{i}'/'memory.json')
        now=np.array([d['truth1'][k] for k in ['x','y']])
        old=np.array(d['first']['memory']);base=np.array(d['base']['memory'])
        alerts.append(dict(tag=tag,changed=d['cond']//2,fault=d['cond']%2,
            naive=int(np.linalg.norm(base-old)>.15),laser=int(d['alarm'])))
        for event,p in [('initial',old),('tentative',base),('rollback',d['rollback']),
                        ('final',d['memory'])]:
            if p is not None:
                journal.append(dict(tag=tag,event=event,x=p[0],y=p[1],
                                error_to_current_mm=1000*np.linalg.norm(p-now)))
        if not d['alarm']:continue
        for mode in ['geometry','shared']:
            for cm in [0,5,10,15,20,30,40]:
                shift=np.array([0,cm/100])
                passed=False
                for a in d['attempts']:
                    s=a['sign'];im,z,_,h=frame(out/str(s))
                    obj=label(im,z,s)
                    if obj is None:continue
                    pose=a['pose']
                    ref=np.array(mem[str(s)])+(shift if mode=='shared' else 0)
                    error=np.linalg.norm(pose[:2]+rot(pose[2])@obj+shift-ref)
                    if error<.12 and a['ratio']>.42:
                        passed=True;break
                rows.append(dict(tag=tag,mode=mode,cm=cm,passed=int(passed)))
    save('stress',rows);save('memory_log',journal);save('alerts',alerts)
if __name__=='__main__':stress()
