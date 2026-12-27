import numpy as np
from scipy.spatial.transform import Rotation
def mount(tree):
    import xml.etree.ElementTree as ET
    link=tree.find(".//model[@name='car']/link[@name='base']")
    link.append(ET.fromstring("""<sensor name="imu16" type="imu">
    <always_on>true</always_on><update_rate>200</update_rate>
    <plugin name="imu16_ros" filename="libgazebo_ros_imu_sensor.so">
    <ros><remapping>~/out:=/imu16</remapping></ros>
    <initial_orientation_as_reference>false</initial_orientation_as_reference>
    </plugin></sensor>"""))
def listen(node):
    from sensor_msgs.msg import Imu
    from rclpy.qos import QoSProfile,ReliabilityPolicy
    node.imu=[]
    def cb(msg):
        t=msg.header.stamp;a=msg.linear_acceleration;g=msg.angular_velocity;q=msg.orientation
        node.imu.append([node.enc[-1][0] if node.enc else 0.,a.x,a.y,a.z,g.x,g.y,g.z,q.x,q.y,q.z,q.w])
    node.create_subscription(Imu,'/imu16',cb,QoSProfile(depth=2000,reliability=ReliabilityPolicy.BEST_EFFORT))
def integrate(data,start,end,zupt=True):
    u=np.asarray(data)
    u=u[(u[:,0]>=start-.1)&(u[:,0]<=end)]
    assert len(u)>30
    dt=np.diff(u[:,0],prepend=u[0,0])
    yaw=np.cumsum(u[:,6]*dt)
    angles=Rotation.from_quat(u[:,7:11]).as_euler('xyz')
    angles[:,2]=yaw
    accel=Rotation.from_euler('xyz',angles).apply(u[:,1:4])[:,:2]
    vel=np.cumsum(accel*dt[:,None],axis=0)
    drift=vel[-1].copy()
    if zupt:vel-=np.outer((u[:,0]-u[0,0])/(u[-1,0]-u[0,0]),drift)
    return np.r_[np.sum(vel*dt[:,None],axis=0),yaw[-1]],len(u),float(dt.max()),float(np.linalg.norm(drift))
def sample(imu,start,t):
    u=np.asarray(imu)
    # Local sample clock anchored to the latest available ROS joint timestamps.
    idx=np.arange(len(u))*.005
    section=(u[:,0]>=start-.15)&(u[:,0]<=t)
    offset=np.median((u[:,0]+.01-idx)[section])
    sync=float(np.percentile(abs((u[:,0]+.01-idx-offset)[section]),95))
    data=u.copy();data[:,0]=idx+offset
    m,n,dt,drift=integrate(data,start,t)
    plain=integrate(data,start,t,False)[0]
    return dict(inc=m.tolist(),plain=plain.tolist(),n=n,drift=drift,sync=sync,offset=float(offset))
