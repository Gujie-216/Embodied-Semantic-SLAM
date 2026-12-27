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
