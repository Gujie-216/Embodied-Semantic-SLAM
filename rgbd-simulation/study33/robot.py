from base import *
from sensor_msgs.msg import LaserScan
from world import setup
from belief import room,track,measure,update,choose,clearance,opposite,wrap
from crosscheck import votes,consistent
from task import advance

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

from contextlib import contextmanager
@contextmanager
def simulator(out,i,fault,survey=None):
    out.mkdir(parents=True)
    scene=setup(out,i,fault,survey)
    rclpy.init();b=Robot(out);b.ts=0;b.create_subscription(LaserScan,'/scan17',b.laser,qos)
    b.smooth=False;b.events=[];b.checks=[]
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],
         env=gazebo_environment(out),stdout=open(out/'server.log','w'),stderr=subprocess.STDOUT)
    try:
        b.wait(lambda:b.ts and b.enc and b.frame and b.truth and b.pub.get_subscription_count())
        b.pause(.6)
        yield b,scene
    finally:
        b.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=4)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        b.destroy_node();rclpy.shutdown()

def capture(b,label):
    t=b.enc[-1][0];b.wait(lambda:b.frame[0]>t+.25)
    ts,img,z=b.frame
    mm=np.rint(np.where(np.isfinite(z),z,0)*1000).astype(np.uint16)
    assert cv2.imwrite(str(b.out/(label+'.png')),img)
    assert cv2.imwrite(str(b.out/(label+'_mm.png')),mm)
    b.events.append(dict(label=label,time=ts))
    return mm
