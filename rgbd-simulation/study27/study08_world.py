"""Two physical rooms and a differential base. Units are metres."""
from xml.etree import ElementTree as ET
def shape(geom,color,mu=1):
    return f"""<visual name="v"><geometry>{geom}</geometry><material><ambient>{color} 1</ambient><diffuse>{color} 1</diffuse></material></visual>
    <collision name="c"><geometry>{geom}</geometry><surface><friction><ode><mu>{mu}</mu><mu2>{mu}</mu2></ode></friction></surface></collision>"""
def box(name,x,y,z,size,color='.5 .5 .5',mu=1):
    return f'<model name="{name}"><static>true</static><pose>{x} {y} {z} 0 0 0</pose><link name="base">{shape("<box><size>"+size+"</size></box>",color,mu)}</link></model>'
def make(folder,mu,side,gap):
    scene=ET.parse('corridor.world')
    w=scene.find('world')
    sensor=w.find('.//sensor')
    for m in w.findall('model'):w.remove(m)
    ET.SubElement(sensor,'pose').text='0 0 .80 0 0 0'
    sensor.find('update_rate').text='6'
    sensor.find('camera/clip/far').text='16'
    sensor.find('plugin/max_depth').text='16'
    def add(s):w.append(ET.fromstring(s))
    add(box('floor',5,0,-.05,'15 7 .1','.38 .4 .42',mu))
    for j in (-1,1):
        add(box('wall'+str(j),5,j*3.4,1.5,'15 .1 3','.63 .7 .72'))
        add(box('divider'+str(j),3.5,j*2.2,1.5,'.15 2.5 3','.5 .39 .3'))
        add(box('end'+str(j),5+7.4*j,0,1.5,'.1 7 3'))
    for j in (-1,0,1):
        add(box('red'+str(j),10,j*gap,.5,'.6 .6 1','.95 .01 .01'))
    add(box('landmark',10,0,1.95,'1.0 1.4 .4','.01 .95 .01'))
    panel=box('screen',7.55,side*.17,.59,'.06 .84 1.18','.01 .06 .95')
    (folder/'screen.sdf').write_text('<sdf version="1.6">'+panel+'</sdf>')
    body=shape('<box><size>.5 .34 .14</size></box>','.1 .5 .7')
    base=f"""<model name="car"><pose>0 0 .201 0 0 0</pose>
    <link name="base"><inertial><mass>6</mass><inertia><ixx>.14</ixx><iyy>.2</iyy><izz>.25</izz></inertia></inertial>{body}{ET.tostring(sensor,encoding='unicode')}"""
    for i in [-1,1]:
        base+=f"""<collision name="support{i}"><pose>{i*.205} 0 -.16 0 0 0</pose><geometry><sphere><radius>.04</radius></sphere></geometry><surface><friction><ode><mu>.001</mu><mu2>.001</mu2></ode></friction></surface></collision>"""
    base+='</link>'
    for j,name in [(1,'left'),(-1,'right')]:
        wheel=shape('<cylinder><radius>.1</radius><length>.05</length></cylinder>','.1 .1 .1')
        base+=f"""<link name="{name}"><pose>0 {j*.215} -.1 -1.570796327 0 0</pose>
        <inertial><mass>.5</mass><inertia><ixx>.0014</ixx><iyy>.0014</iyy><izz>.0025</izz></inertia></inertial>{wheel}</link>
        <joint type="revolute" name="{name}_joint"><parent>base</parent><child>{name}</child><axis><xyz>0 0 1</xyz><limit><lower>-1e16</lower><upper>1e16</upper></limit></axis></joint>"""
    base+='''<plugin name="drive" filename="libgazebo_ros_diff_drive.so">
    <ros><namespace>/rgbd_sim</namespace></ros><update_rate>100</update_rate>
    <left_joint>left_joint</left_joint><right_joint>right_joint</right_joint>
    <wheel_separation>.43</wheel_separation><wheel_diameter>.2</wheel_diameter>
    <max_wheel_torque>4</max_wheel_torque><max_wheel_acceleration>3</max_wheel_acceleration>
    <publish_odom>false</publish_odom><publish_odom_tf>false</publish_odom_tf></plugin>
    <plugin name="enc" filename="libgazebo_ros_joint_state_publisher.so">
    <update_rate>50</update_rate><joint_name>left_joint</joint_name><joint_name>right_joint</joint_name></plugin>
    <plugin name="truth" filename="libgazebo_ros_p3d.so"><body_name>base</body_name><frame_name>world</frame_name><update_rate>50</update_rate><ros><remapping>odom:=truth</remapping></ros></plugin></model>'''
    add(base)
    scene.write(folder/'scene.world')
