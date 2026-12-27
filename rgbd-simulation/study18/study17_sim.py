from study08_live import *
from study11_scene import build
from study08_world import box
from study16_imu import mount,listen,sample
from study09_detect import detect
from study08_vision import rot,FX
from sensor_msgs.msg import LaserScan
from gazebo_msgs.srv import SetEntityState
import xml.etree.ElementTree as ET
from contextlib import contextmanager
R=Path('runs/study17')
def scene(out,i,x,y,blocked):
    info=build(out,i,'same',0,0)
    tree=ET.parse(out/'scene.world');mount(tree)
    world=tree.find('world')
    tree.find(".//model[@name='car']/pose").text=f'{x} {y} .201 0 0 0'
    world.append(ET.fromstring('<plugin name="state" filename="libgazebo_ros_state.so"><ros><namespace>/gazebo</namespace></ros><update_rate>50</update_rate></plugin>'))
    for sign,color in [(1,'.01 .96 .01'),(-1,'.01 .01 .96')]:
        world.append(ET.fromstring(box('post'+str(sign),7.9,sign*2.45,1,'.05 .50 2',color)))
    if blocked:
        world.append(ET.fromstring(box('barrier',7.2,1.91,1,'.12 .94 2','.35 .32 .33')))
    tree.find(".//model[@name='car']/link[@name='base']").append(ET.fromstring("""
    <sensor name="laser17" type="ray"><pose>0 0 .48 0 0 0</pose>
    <always_on>true</always_on><update_rate>10</update_rate>
    <ray><scan><horizontal><samples>720</samples><resolution>1</resolution>
    <min_angle>-3.14159265</min_angle><max_angle>3.14159265</max_angle>
    </horizontal></scan><range><min>.12</min><max>15</max><resolution>.005</resolution></range>
    <noise><type>gaussian</type><mean>0</mean><stddev>.005</stddev></noise></ray>
    <plugin name="laser17_ros" filename="libgazebo_ros_ray_sensor.so">
    <ros><remapping>~/out:=/scan17</remapping></ros>
    <output_type>sensor_msgs/LaserScan</output_type><frame_name>base</frame_name>
    </plugin></sensor>"""))
    tree.write(out/'scene.world');return info
class Bot(Car):
    def laser(self,m):
        a=m.angle_min+m.angle_increment*np.arange(len(m.ranges))
        r=np.asarray(m.ranges);ok=np.isfinite(r)
        self.scan=np.c_[r*np.cos(a),r*np.sin(a)][ok]
        self.seq+=1
    def heading(self):
        return self.pose[2]
    def spin(self,goal):
        start=self.enc[-1][0]
        while self.enc[-1][0]-start<9:
            e=goal-self.heading()
            if abs(e)<.012:break
            self.send(0,float(np.clip(3*e,-1.,1.)));self.pause(.04)
        self.send();self.pause(.7)
    def move_box(self,info):
        cl=self.create_client(SetEntityState,'/gazebo/set_entity_state')
        assert cl.wait_for_service(timeout_sec=6)
        req=SetEntityState.Request();e=req.state;e.name='red0';e.reference_frame='world'
        e.pose.position.x=info['x'];e.pose.position.y=info['y']-np.sign(info['y'])*.38
        e.pose.position.z=.5;e.pose.orientation.w=1.
        future=cl.call_async(req);self.wait(future.done)
        assert future.result().success
        info['y']=e.pose.position.y
        self.pause(.65)
    def snap17(self,key):
        now=self.enc[-1][0];k=self.seq
        self.wait(lambda:self.frame[0]>now+.25 and self.seq>k+1)
        t,rgb,z=self.frame
        self.wait(lambda:self.enc[-1][0]>=t+.06)
        f=self.out/key;f.mkdir()
        cv2.imwrite(str(f/'final.png'),rgb);np.save(f/'depth.npy',z)
        np.save(f/'scan.npy',self.scan)
        h=self.heading()
        (f/'frame.json').write_text(json.dumps(dict(t=t,heading=h)))
        return rgb,z,self.scan,h,t
@contextmanager
def launch(out,i,x,y,blocked):
    out.mkdir(parents=True)
    info=scene(out,i,x,y,blocked)
    rclpy.init();b=Bot(out);listen(b);b.seq=0
    b.create_subscription(LaserScan,'/scan17',b.laser,qos)
    fp=(out/'server.log').open('w')
    sim=subprocess.Popen(['gzserver','--lockstep','-s','libgazebo_ros_init.so',str(out/'scene.world')],env=gazebo_environment(out),stdout=fp,stderr=fp)
    try:
        b.wait(lambda:b.enc and b.seq and len(b.imu)>50 and b.frame and b.pub.get_subscription_count(),limit=25)
        b.pause(.6);b.origin=len(b.imu)
        yield b,info
    finally:
        b.send();sim.send_signal(signal.SIGINT)
        try:sim.wait(timeout=5)
        except subprocess.TimeoutExpired:sim.kill();sim.wait()
        for name,data in [('truth',b.truth),('encoder',b.enc),('imu',b.imu)]:
            np.savetxt(out/(name+'.csv'),data,delimiter=',')
        fp.close();b.destroy_node();rclpy.shutdown()
def landmark(rgb,z,sign):
    c=1 if sign==1 else 0
    good=(rgb[:,:,c]>100)&(rgb[:,:,2]<35)&(rgb[:,:,1-c]<35)&np.isfinite(z)
    v,u=np.where(good)
    if len(u)<400 or u.min()<2 or u.max()>637:return None
    depth=z[v,u]
    return np.median(np.c_[depth,depth*(319.5-u)/FX],axis=0)
