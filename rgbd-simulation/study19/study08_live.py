"""Online action selection and wheel feedback, no truth in controller."""
import os,sys,json,time,signal,subprocess
from pathlib import Path
import numpy as np
import cv2,rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState,Image
from nav_msgs.msg import Odometry
from geometry_msgs.msg import Twist
from message_filters import Subscriber,TimeSynchronizer
from rclpy.qos import qos_profile_sensor_data as qos
from cv_bridge import CvBridge
from record_rgbd import gazebo_environment,stamp_ns
from study08_world import make
from study08_vision import identify,estimate,rot,detect,landmark,select,choose
cv2.setNumThreads(1)
class Car(Node):
    def __init__(self,out):
        super().__init__('study08')
        self.out=out
        self.pub=self.create_publisher(Twist,'/rgbd_sim/cmd_vel',10)
        self.create_subscription(JointState,'/joint_states',self.encoder,qos)
        self.create_subscription(Odometry,'/truth',self.score,qos)
        self.enc=[];self.truth=[];self.frame=None
        self.pose=np.zeros(3)
        self.bridge=CvBridge()
        self.subs=[Subscriber(self,Image,'/rgbd_sim/camera/'+s,qos_profile=qos) for s in ['image_raw','depth/image_raw']]
        self.sync=TimeSynchronizer(self.subs,10)
        self.sync.registerCallback(self.rgbd)
    def rgbd(self,a,b):
        self.frame=(stamp_ns(a.header)*1e-9,self.bridge.imgmsg_to_cv2(a,'bgr8'),self.bridge.imgmsg_to_cv2(b,'32FC1'))
    def score(self,msg):
        p=msg.pose.pose
        self.truth.append([stamp_ns(msg.header)*1e-9,p.position.x,p.position.y,2*np.arctan2(p.orientation.z,p.orientation.w)])
    def encoder(self,msg):
        left,right=[msg.position[msg.name.index(k+'_joint')]*.1 for k in ('left','right')]
        if self.enc:
            l=left-self.enc[-1][1];r=right-self.enc[-1][2]
            angle=(r-l)/.43
            yaw=self.pose[2]+angle/2
            self.pose+=np.array([np.cos(yaw)*(l+r)/2,np.sin(yaw)*(l+r)/2,angle])
        self.enc.append([stamp_ns(msg.header)*1e-9,left,right,*self.pose])
    def wait(self,check,limit=50):
        end=time.monotonic()+limit
        while not check():
            if time.monotonic()>end:raise RuntimeError((len(self.enc),len(self.truth),self.frame is not None,self.pose))
            rclpy.spin_once(self,timeout_sec=.1)
    def send(self,v=0.,w=0.):
        m=Twist();m.linear.x=float(v);m.angular.z=float(w);self.pub.publish(m)
    def pause(self,dt):
        stop=self.enc[-1][0]+dt
        self.wait(lambda:self.enc[-1][0]>=stop)
    def move(self,dist=0.,turn=0.):
        old=self.enc[-1]
        target=turn if turn else dist
        for _ in range(1200):
            now=self.enc[-1]
            covered=now[-1]-old[-1] if turn else sum(now[1:3])-sum(old[1:3])
            err=target-(covered if turn else covered/2)
            if abs(err)<.006:break
            speed=np.clip(2.8*err,-1.,1.)
            if self.smooth:
                # Limit tangential wheel acceleration while starting and braking.
                scale=.215 if turn else 1.
                ramp=.18*(now[0]-old[0]+.04)/scale
                brake=np.sqrt(.32*abs(err)/scale)
                speed=np.sign(err)*min(abs(speed),ramp,brake)
            self.send(0,speed) if turn else self.send(np.clip(speed,-.77,.77),0)
            self.pause(.034)
        else:raise RuntimeError('motion timeout')
        self.send();self.pause(.55)
    def snap(self,label):
        t=self.enc[-1][0]
        self.wait(lambda:self.frame[0]>t+.25)
        ts,rgb,z=self.frame
        cv2.imwrite(str(self.out/(label+'.png')),rgb)
        np.save(self.out/(label+'.npy'),z)
        rec=dict(time=ts,wheel=self.pose.tolist(),visual=landmark(rgb,z),boxes=detect(rgb,z))
        print(label,rec,flush=True)
        return rec
    def trial(self,env,policy):
        self.wait(lambda:self.enc and self.frame and self.pub.get_subscription_count())
        self.pause(.5)
        self.smooth=policy in ('smooth','robust')
        mode='robust' if policy=='robust' else 'fused'
        self.move(6.4)
        if policy=='robust':
            self.pause(1.)
            probe=self.snap('approach')
            if probe['visual'] is not None:
                x,y,yaw=probe['visual']
                if abs(yaw)>.02:self.move(turn=-yaw)
                if .10<6.4-x<1.6:self.move(6.4-x)
                self.pause(.7)
        start=self.snap('initial')
        origin=estimate(start,mode)
        if not start['boxes']:raise RuntimeError('No initial target')
        first=identify(start['boxes'],policy)
        memory=origin[:2]+rot(origin[2])@first
        subprocess.run(['gz','model','-w','rgbd_corridor','-m','screen','-f',str(self.out/'screen.sdf'),'-x','7.55','-y',str(self.side*.17),'-z','.59'],env=env,timeout=10,check=True)
        self.pause(.9)
        block=self.snap('blocked')
        direction=choose(cv2.imread(str(self.out/'blocked.png')))
        early=select(block,memory,mode)
        if early is not None:direction=0
        if policy=='fixed':direction=1
        if policy=='stay':direction=0
        if direction:
            self.move(turn=direction*np.pi/2)
            self.move(.94)
            self.move(turn=-direction*np.pi/2)
        last=self.snap('final')
        answer=select(last,memory,mode)
        attempt=last
        if direction and answer is None and last['visual'] is not None and abs(last['visual'][2])>.015:
            self.move(turn=-last['visual'][2])
            last=self.snap('retry')
            answer=select(last,memory,mode)
        return dict(initial=start,blocked=block,first_attempt=attempt,final=last,direction=direction,
                    memory=memory.tolist(),early=early,answer=answer)
def run(root,i,policy):
    out=(root/f'{policy}{i}').resolve()
    out.mkdir(parents=True)
    side=1 if i%2 else -1
    mu=.85 if (i-1)%4<2 else .105
    gap=np.random.default_rng(800+i).uniform(1.04,1.26)
    make(out,mu,side,gap)
    env=gazebo_environment(out)
    node=Car(out);node.side=side
    with (out/'log').open('w') as log:
        proc=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=env,stdout=log,stderr=log)
        try:
            result=node.trial(env,policy)
            result.update(mu=mu,side=side,gap=gap,policy=policy,index=i)
            (out/'result.json').write_text(json.dumps(result,indent=2))
        finally:
            node.send()
            np.savetxt(out/'encoder.csv',node.enc,delimiter=',')
            np.savetxt(out/'truth.csv',node.truth,delimiter=',')
            proc.send_signal(signal.SIGINT)
            try:proc.wait(timeout=4)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            node.destroy_node()
if __name__=='__main__':
    os.environ.update(ROS_DOMAIN_ID=sys.argv[2],ROS_LOCALHOST_ONLY='1')
    rclpy.init()
    for i in sys.argv[4:]:run(Path(sys.argv[1]),int(i),sys.argv[3])
    rclpy.shutdown()
