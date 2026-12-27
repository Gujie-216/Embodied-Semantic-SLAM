"""Generate the benchmark; the controller receives no goal truth or variant."""
import numpy as np
import xml.etree.ElementTree as ET
from study08_world import make,box

def scene(out,case,variant):
    rng=np.random.default_rng(900+case)
    gap=rng.uniform(1.06,1.23)
    make(out,.85,1,gap)
    tree=ET.parse(out/'scene.world')
    w=tree.find('world')
    def model(name):return w.find(f"model[@name='{name}']")
    w.remove(model('landmark'))
    sensor=w.find('.//sensor')
    sensor.find('update_rate').text='8'
    for name,texture in [('floor','WoodFloor'),('wall1','Bricks'),('wall-1','Wood'),('end1','Bricks'),('divider1','WoodPallet'),('divider-1','Bricks')]:
        v=model(name).find('.//visual')
        v.remove(v.find('material'))
        v.append(ET.fromstring(f'<material><script><uri>file://media/materials/scripts/gazebo.material</uri><name>Gazebo/{texture}</name></script></material>'))
    # Irregular wall pattern. No marker coordinates are sent to the robot.
    for i in range(90):
        y=rng.uniform(-3,3);z=rng.uniform(.25,2.8)
        color=' '.join(str(n) for n in rng.uniform(.15,.85,3))
        w.append(ET.fromstring(box('tile'+str(i),12.32,y,z,'.035 .16 .18',color)))
    x=9.8+.12*(case%4)
    y=.12*(-1)**case
    if variant=='move':y+=.38*(-1)**(case+1)
    model('red0').find('pose').text=f'{x} {y} .5 0 0 0'
    if variant=='absent':w.remove(model('red0'))
    if variant=='hidden':
        w.append(ET.fromstring(box('panel',8.4,y*.55,.57,'.05 .65 1.14','.01 .06 .95')))
    tree.write(out/'scene.world')
    return dict(x=x,y=y,gap=gap,variant=variant)
