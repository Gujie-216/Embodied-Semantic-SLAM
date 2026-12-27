from base import build,ET
from study08_world import box,shape
from belief import room,opposite
import numpy as np

def setup(out,i,mode):
    # Paired trials reuse the same map and physical start across policies.
    seed=i%12
    goal=build(out,seed,'restart')
    tree=ET.parse(out/'scene.world');w=tree.find('world')
    w.find("physics/real_time_update_rate").text="3500"
    model=room(seed,mode)
    for s in (-1,1):
        w.find(f"model[@name='wall{s}']/pose").text=f"5 {s*(model['width']+.05)} 1.5 0 0 0"
    rng=np.random.default_rng(3200+i)
    pose=rng.uniform([-.24,-.25,-.31],[.23,.25,.31])
    flip=(i%4 in [1,2])
    if flip:pose=opposite(pose)
    w.find("model[@name='car']/pose").text=f'{pose[0]} {pose[1]} .201 0 0 {pose[2]}'
    centers={}
    for name in ['short','tall','green','blue']:
        node=w.find(f"model[@name='{name}']/pose")
        if mode=='missing' and name!='tall':
            w.remove(w.find(f"model[@name='{name}']"))
            continue
        v=list(map(float,node.text.split()))
        if mode=='common' and name!='tall':v[:2]=[10-v[0],-v[1]]
        node.text=' '.join(map(str,v));centers[name]=v[:2]
    blocks=model['blocks'].copy()
    if mode in ('alias','repair','missing','common'): # Physical return installed at the opposite jamb.
        x,y,dx,dy=blocks[-1];blocks[-1]=[10-x,-y,dx,dy]
    for j,(x,y,dx,dy) in enumerate(blocks):
        w.append(ET.fromstring(box('return'+str(j),x,y,1.1,f'{dx} {dy} 2.2','.68 .61 .52')))
    if mode=='blocked':
        p=[.96,0.,0.]
        if flip:p=opposite(p)
        centers['crate']=list(p[:2])
        geom='<cylinder><radius>.22</radius><length>.50</length></cylinder>'
        w.append(ET.fromstring(f'<model name="crate"><static>true</static><pose>{p[0]} {p[1]} .25 0 0 0</pose><link name="base">{shape(geom,".32 .29 .25")}</link></model>'))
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
    return dict(centers=centers,blocks=blocks,flipped=flip,width=model['width'])

