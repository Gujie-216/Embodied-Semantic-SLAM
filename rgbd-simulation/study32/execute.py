from base import *
from sensor_msgs.msg import LaserScan
from world import setup
from belief import room,track,measure,update,choose,clearance,opposite,wrap
from crosscheck import votes,consistent
from task import sensor,advance,select

class Stop(Exception):pass
class Robot(Car):
    def laser(self,msg):
        a=msg.angle_min+msg.angle_increment*np.arange(len(msg.ranges))
        r=np.asarray(msg.ranges);ok=np.isfinite(r)
        self.X=np.c_[r*np.cos(a),r*np.sin(a)][ok]
        self.ts=stamp_ns(msg.header)*1e-9
    def scan(self,tag):
        t=self.enc[-1][0];self.wait(lambda:self.ts>t+.1)
        np.save(self.out/(tag+'.npy'),self.X)
        return self.X.copy()
    def send(self,v=0.,w=0.):
        if v or w:
            if self.enc[-1][0]-self.ts>.40 or len(self.X)<100:
                super().send();raise Stop('scan_stale')
            stop=.38+max(v,0)*.20+v*v/4
            if clearance(self.X,np.array([stop-.38,0]))<.38:
                super().send();raise Stop('brake')
        super().send(v,w)
    def step(self,yaw,distance,label):
        # Refresh after planning so queued encoders cannot outrun the scan callback.
        fresh=self.enc[-1][0];self.wait(lambda:self.ts>fresh+.1)
        if abs(yaw)>.008:self.move(turn=yaw)
        X=self.scan(label)
        gap=clearance(X,np.array([distance,0.]))
        self.checks.append([label,distance,gap])
        if gap<.43:raise Stop('path_guard')
        if distance>.02:self.move(dist=distance)

def mission(b,model,M,mode,D):
    q=.5;pred=np.zeros(3);prior_pose=np.zeros(3)
    history=[];visited=[];budget=2.85;corrupted=False
    if mode=='prolonged':
        # Unobservable localization input. Safety retains a live 360-degree scan.
        D['hold']=[]
        while b.enc[-1][0]-D['start'][1]<60:
            b.send()
            X=b.scan('hold'+str(len(D['hold'])))
            Z=X[X[:,0]>0]
            if track(Z,pred,model['width']) is not None:raise RuntimeError('unexpected fit')
            D['hold'].append([b.enc[-1][0],len(Z)])
            b.pause(2.)
        D['restored']=b.enc[-1][0]
    for j in range(6):
        obs=snap(b,f'view{j}')
        X=b.scan(f'scan{j}');e=b.events[-1]
        pred=advance(pred,prior_pose,b.pose)
        e.update(pred=pred.tolist(),odom=b.pose.tolist(),decision_time=b.enc[-1][0])
        Z,used=sensor(X,obs,mode,j,b.pose[2])
        p=track(Z,pred,model['width'])
        e['used']=used
        if p is None:raise Stop('unobservable')
        pred=p.copy();prior_pose=b.pose.copy()
        meas=measure(Z,p,model,used,M)
        if mode in ('pulse','pulse_single') and not corrupted and abs(meas['structure'])>.8:
            e['flipped_vote']=True;corrupted=True
            meas['structure']*=-1
        one=mode in ('instant','pulse_single')
        q=update(q,meas,one)
        e.update(local=p.tolist(),q=q,evidence=meas)
        if mode in ('audit','repair','missing','common'):
            history.append(votes(Z,p,M));e['votes']=history[-1]
        if max(q,1-q)>=(.88 if one else .97):
            best=p if q>=.5 else opposite(p)
            if mode in ('audit','repair','missing','common'):
                D['proposal']=best.tolist()
                branch=consistent(history)
                if branch is None:raise Stop('no_crosscheck')
                D['switched']=int(branch!=int(q<.5))
                best=opposite(p) if branch else p
            D.update(pos=best.tolist(),idx=len(b.truth)-1,at=b.enc[-1][0])
            return best
        if j==5:raise Stop('limit')
        visited.append(p[:2])
        action=select(X,p,q,model,mode,visited,budget,j)
        if action is None:raise Stop('no_gain_or_path')
        e['action']=action
        budget-=action['length']
        b.step(wrap(action['yaw']-p[2]),action['length'],f'guard{j}')
    raise Stop('limit')

def run(i,mode,root):
    out=Path(root)/str(i)/mode;out.mkdir(parents=True)
    scene=setup(out,i,mode);model=room(i%12,mode)
    M=json.loads(Path(f'maps/{i%12}.json').read_text())['landmarks']
    goal=M.pop('tall')
    rclpy.init();b=Robot(out);b.ts=0;b.create_subscription(LaserScan,'/scan17',b.laser,qos)
    b.smooth=False;b.events=[];b.checks=[]
    env=gazebo_environment(out)
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=env,stdout=open(out/'server.log','w'),stderr=subprocess.STDOUT)
    try:
        b.wait(lambda:b.ts and b.enc and b.frame and b.truth and b.pub.get_subscription_count())
        b.pause(.6);D=dict(start=[len(b.truth)-1,b.enc[-1][0]],events=b.events,checks=b.checks)
        try:
            pose=mission(b,model,M,mode,D)
            # Only after accepting the pose is the target read by the planner.
            # For the far end, pass through the clear aisle between fixed posts.
            distant=pose[0]>5
            points=[[5.25,0.],[3.65,0.],goal] if distant else [goal]
            for k,point in enumerate(points):
                v=rot(pose[2]).T@(point-pose[:2])
                old=b.pose.copy()
                offset=1.10 if k==len(points)-1 else 0.
                b.step(np.arctan2(v[1],v[0]),max(0,np.linalg.norm(v)-offset),f'route{k}')
                if offset==0:
                    pred=advance(pose,old,b.pose)
                    X=b.scan(f'aisle{k}')
                    fresh=track(X,opposite(pred),model['width'])
                    if fresh is None:raise Stop('aisle_uncertain')
                    pose=opposite(fresh)
                    D.setdefault('waypoints',[]).append(pose.tolist())
            snap(b,'arrival');D['reason']='arrived'
        except Stop as ex:
            b.send();D['reason']=str(ex);b.pause(.30)
        except RuntimeError as ex:
            if str(ex)!='motion timeout':raise
            b.send();D['reason']='timeout';b.pause(.30)
        D.update(end=[len(b.truth)-1,b.enc[-1][0]],scene=scene,seed=i,mode=mode)
        np.savetxt(out/'truth.csv',b.truth,delimiter=',',fmt='%.7f')
        (out/'run.json').write_text(json.dumps(D))
        print(out,D['reason'],D.get('pos'),flush=True)
    finally:
        b.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=4)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        b.destroy_node();rclpy.shutdown()
if __name__=='__main__':run(int(sys.argv[1]),*sys.argv[2:])
