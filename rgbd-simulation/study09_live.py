"""Live RGB-D SLAM, closed-loop approach, and restartable semantic queries."""
import os,sys,struct,select,subprocess,time,json,signal,sqlite3
from pathlib import Path
import numpy as np
import cv2,rclpy
from study08_live import Car
from study08_vision import rot,detect,FX
from study09_world import scene
from record_rgbd import gazebo_environment

ENHANCED=os.getenv('STUDY09_V2')=='1'
if ENHANCED:
    from study09_detect import detect

class Tracker:
    def __init__(self,out):
        base=Path.home()
        self.log=(out/'orb.log').open('w')
        rd,wr=os.pipe()
        env=dict(os.environ,LD_LIBRARY_PATH=str(base/'.local/slam-g0/lib')+':'+os.getenv('LD_LIBRARY_PATH',''))
        self.proc=subprocess.Popen(['./study09_orb',str(base/'ORB_SLAM3/Vocabulary/ORBvoc.txt'),'study09.yaml',str(wr)],
            stdin=subprocess.PIPE,stdout=self.log,stderr=self.log,pass_fds=(wr,),env=env)
        os.close(wr);self.reader=os.fdopen(rd,'rb',buffering=0)
        if self.receive(100)!='READY':raise RuntimeError('ORB init')
    def receive(self,timeout):
        if not select.select([self.reader],[],[],timeout)[0]:raise TimeoutError('tracker')
        line=self.reader.readline().decode().strip()
        if not line:raise RuntimeError('See orb.log')
        return line
    def track(self,t,rgb,z):
        stream=self.proc.stdin
        stream.write(struct.pack('d',t))
        stream.write(rgb.tobytes())
        stream.write(np.nan_to_num(z,nan=0.,posinf=0.,neginf=0.).tobytes())
        stream.flush()
        return np.fromstring(self.receive(10),sep=' ')
    def close(self):
        self.proc.stdin.close()
        try:self.proc.wait(timeout=8)
        except subprocess.TimeoutExpired:self.proc.kill();self.proc.wait()
        self.reader.close();self.log.close()

def observe(pose,rgb,z,prior):
    points=[pose[:2]+rot(pose[2])@p for p in detect(rgb,z)]
    if prior is None:
        if len(points)!=3:return 'unknown',None
        return 'learned',sorted(points,key=lambda p:p[1])[1].tolist()
    if points:
        candidate=min(points,key=lambda p:np.linalg.norm(p-prior))
        gap=np.linalg.norm(candidate-prior)
        if gap<=.15:return 'same',candidate.tolist()
        if gap<=.60:return 'moved',candidate.tolist()
    p=rot(-pose[2])@(prior-pose[:2])
    u=int(round(319.5-FX*p[1]/p[0]))
    if not 12<u<628:return 'unknown',None
    samples=z[266:290,u-10:u+11]
    valid=samples[np.isfinite(samples)&(samples>.1)]
    if len(valid)<.8*samples.size:return 'unknown',None
    delta=np.median(valid)-(p[0]-.3)
    return ('occluded' if delta<-.20 else 'clear' if delta>.20 else 'unknown'),None

class Navigator(Car):
    def navigate(self,tracker,prior,log):
        self.wait(lambda:self.enc and self.frame and self.pub.get_subscription_count())
        last=-1; arrived=False;lost=0;votes=[];last_pose=None
        goal=6.4 if prior is None else prior[0]-3.55
        result=dict(goal=goal,status='timeout',point=None)
        for i in range(280):
            self.wait(lambda:self.frame[0]>last)
            last,rgb,z=self.frame
            state,x,y,yaw,h=tracker.track(last,rgb,z)
            log.append([last,state,x,y,yaw,h,*self.pose])
            if i==0:cv2.imwrite(str(self.out/'start.png'),rgb)
            if state!=2 or not np.isfinite([x,y,yaw]).all():
                self.send();lost+=1
                if lost>=5:result['status']='lost';break
                continue
            if last_pose is not None and np.linalg.norm(np.array([x,y])-last_pose[:2]-(self.pose[:2]-last_pose[2:]))>.45:
                self.send();result['status']='jump';break
            last_pose=np.r_[x,y,self.pose[:2]];lost=0
            if ENHANCED:
                x=.30*x+.70*self.pose[0]
            if not arrived:
                if x<goal-.035:
                    if np.nanmedian(z[210:280,280:360])<.65:
                        result['status']='obstacle';break
                    if abs(x-3.5)<.35 and not (self.out/'door.png').exists():
                        cv2.imwrite(str(self.out/'door.png'),rgb)
                    self.send(min(.53,max(.06,1.2*(goal-x))),np.clip(-1.5*yaw-.47*y,-.35,.35))
                    continue
                self.send();arrived=True;stop_time=last
            if last-stop_time<.8:continue
            status,point=observe(np.array([x,y,yaw]),rgb,z,prior)
            votes.append([status,point])
            if len(votes)>=3 and len({a for a,b in votes[-3:]})==1 and status!='unknown':
                result.update(status=status,point=np.mean([b for a,b in votes[-3:]],axis=0).tolist() if point else None)
                break
            if len(votes)>=10:result['status']='unknown';break
        self.send()
        cv2.imwrite(str(self.out/'final.png'),rgb);np.save(self.out/'depth.npy',z)
        result.update(votes=votes,frames=len(log),duration=last-log[0][0])
        return result

def trial(root,case,variant):
    folder=root/f'c{case}'
    out=folder/variant
    out.mkdir(parents=True)
    truth=scene(out,case,variant)
    db=folder/'memory.sqlite'
    if variant!='learn' and not db.is_file():raise RuntimeError('No memory')
    with sqlite3.connect(db) as conn:
        conn.execute('CREATE TABLE IF NOT EXISTS memory(id TEXT PRIMARY KEY,x REAL,y REAL,state TEXT)')
        row=conn.execute("SELECT x,y FROM memory WHERE id='red_box_01'").fetchone()
        prior=None if variant=='learn' else np.array(row,float)
        if variant!='learn' and row is None:raise RuntimeError('Missing record')
    conn.close()
    tracker=Tracker(out);bot=Navigator(out);log=[]
    env=gazebo_environment(out)
    with (out/'server.log').open('w') as fp:
        sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=env,stdout=fp,stderr=fp)
        try:
            result=bot.navigate(tracker,prior,log)
            result.update(prior=row,truth=truth,case=case,enhanced=ENHANCED)
        finally:
            bot.send();sim.send_signal(signal.SIGINT)
            try:sim.wait(timeout=5)
            except subprocess.TimeoutExpired:sim.kill();sim.wait()
            np.savetxt(out/'trajectory.csv',log,delimiter=',')
            np.savetxt(out/'truth.csv',bot.truth,delimiter=',')
            tracker.close();bot.destroy_node()
    # Each branch starts from the same committed baseline. Preserve changes separately.
    if result['status']=='learned' or prior is not None:
        dest=db if variant=='learn' else out/'after.sqlite'
        with sqlite3.connect(dest) as conn:
            conn.execute('CREATE TABLE IF NOT EXISTS memory(id TEXT PRIMARY KEY,x REAL,y REAL,state TEXT)')
            point=result['point'] or row
            conn.execute('INSERT OR REPLACE INTO memory VALUES(?,?,?,?)',('red_box_01',*point,result['status']))
        conn.close()
    (out/'result.json').write_text(json.dumps(result,indent=2))
    print(case,variant,result['status'],result['point'],len(log),flush=True)

if __name__=='__main__':
    os.environ.update(ROS_DOMAIN_ID=sys.argv[2],ROS_LOCALHOST_ONLY='1')
    rclpy.init()
    for variant in sys.argv[4:]:trial(Path(sys.argv[1]),int(sys.argv[3]),variant)
    rclpy.shutdown()
