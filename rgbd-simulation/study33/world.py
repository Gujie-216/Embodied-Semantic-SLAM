"""Scenario generator only. No fault labels or true geometry in the policy."""
from base import build,ET
from study08_world import box
from belief import room,opposite
import numpy as np

def layout(i):
    return i%12 if i<24 else 12+i%4

def setup(out,i,fault,survey=None):
    m=layout(i);k=m%12
    build(out,k,'restart')
    tree=ET.parse(out/'scene.world');w=tree.find('world')
    w.find('physics/real_time_update_rate').text='3500'
    model=room(k,'active')
    for s in (-1,1):
        w.find(f"model[@name='wall{s}']/pose").text=f"5 {s*(model['width']+.05)} 1.5 0 0 0"
    rng=np.random.default_rng(33000+i)
    pose=rng.uniform([-.24,-.25,-.31],[.23,.25,.31])
    flip=bool((i%4 in [1,2]) != (i//12%2==1))
    if survey is not None:
        flip=bool(survey)
        pose=np.zeros(3)
    if flip:pose=opposite(pose)
    w.find("model[@name='car']/pose").text=f'{pose[0]} {pose[1]} .201 0 0 {pose[2]}'
    low=fault in ('common','split','occluded','outage','noisy','all','partial','skew')
    centers={}
    for name in ['short','tall','green','blue']:
        node=w.find(f"model[@name='{name}']/pose")
        v=list(map(float,node.text.split()))
        if (low or fault=='posts') and name!='tall':v[:2]=[10-v[0],-v[1]]
        node.text=' '.join(map(str,v));centers[name]=v[:2]
    blocks=model['blocks'].copy()
    if low or fault=='door':
        x,y,dx,dy=blocks[-1];blocks[-1]=[10-x,-y,dx,dy]
    for j,(x,y,dx,dy) in enumerate(blocks):
        w.append(ET.fromstring(box('return'+str(j),x,y,1.1,f'{dx} {dy} 2.2','.68 .61 .52')))
    # All added features lie well above the laser and the camera mounting height.
    rng=np.random.default_rng(33900+m)
    beam=5+rng.choice([-1,1])*rng.uniform(.55,1.05)
    rear=[rng.uniform(.12,.24),rng.uniform(.71,.95)]
    if rng.random()>.5:rear=rear[::-1]
    if fault in ('beam','pair','all'):beam=10-beam
    if fault in ('split','pair','all'):rear=rear[::-1]
    w.append(ET.fromstring(box('soffit',beam,0,2.24,'.40 2.05 1.52','.59 .62 .67')))
    for j,d in enumerate(rear):
        x=(-2.35+d/2) if j==0 else (12.35-d/2)
        w.append(ET.fromstring(box('duct'+str(j),x,0,2.20,f'{d} 2.20 1.60','.57 .60 .65')))
    tree.find(".//model[@name='car']/link[@name='base']").append(ET.fromstring("""
    <sensor name="laser17" type="ray"><pose>0 0 .105 0 0 0</pose>
    <always_on>true</always_on><update_rate>10</update_rate>
    <ray><scan><horizontal><samples>720</samples><resolution>1</resolution>
    <min_angle>-3.14159265</min_angle><max_angle>3.14159265</max_angle>
    </horizontal></scan><range><min>.12</min><max>15</max><resolution>.005</resolution></range>
    <noise><type>gaussian</type><mean>0</mean><stddev>.005</stddev></noise></ray>
    <plugin name="laser17_ros" filename="libgazebo_ros_ray_sensor.so">
    <ros><remapping>~/out:=/scan17</remapping></ros>
    <output_type>sensor_msgs/LaserScan</output_type><frame_name>base</frame_name>
    </plugin></sensor>"""))
    tree.write(out/'scene.world')
    return dict(centers=centers,blocks=blocks,flipped=flip,width=model['width'],beam=beam,rear=rear)
