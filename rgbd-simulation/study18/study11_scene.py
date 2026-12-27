"""Three independently mapped layouts, paired changes at revisit."""
import xml.etree.ElementTree as ET
from study09_world import scene
from study08_world import box
import numpy as np
def build(out,index,event='learn',yaw=0,changed=False):
    truth=scene(out,10+index,event)
    tree=ET.parse(out/'scene.world');w=tree.find('world')
    def model(n):return w.find(f"model[@name='{n}']")
    def textured(name,x,y,z,size,tex):
        obj=ET.fromstring(box(name,x,y,z,size))
        v=obj.find('.//visual');v.remove(v.find('material'))
        v.append(ET.fromstring(f'<material><script><uri>file://media/materials/scripts/gazebo.material</uri><name>Gazebo/{tex}</name></script></material>'))
        w.append(obj)
    gate=[3.05,3.85,3.35][index]
    width=[1.8,2.4,1.6][index]
    for j in [-1,1]:
        w.remove(model('divider'+str(j)))
        textured('gate'+str(j),gate,j*(1.7+width/4),1.5,f'.16 {3.4-width/2} 3',['Bricks','Wood','WoodPallet'][index])
    if index==1:
        for j in [-1,1]:
            textured('rack'+str(j),5.55,j*2.4,1,'2.3 1.05 2','WoodPallet')
    if index==2:
        for j in [-1,1]:
            textured('inner'+str(j),5.65,j*2.28,1.5,'.15 2.24 3','Bricks')
        textured('alcove',2.65,-2,.85,'1.1 1.4 1.7','Wood')
    if changed:
        for k in range(0,90,2):w.remove(model('tile'+str(k)))
        textured('new_crate',4.7,-1.32,.74,'.7 .65 1.48','WoodPallet')
        textured('new_shelf',7.4,2.25,1.25,'.55 .85 2.5','Bricks')
    if event!='learn':
        model('car').find('pose').text=f'1.35 -.08 .201 0 0 {np.radians(yaw)}'
    tree.write(out/'scene.world')
    return dict(**truth,layout=index,yaw=yaw,changed=bool(changed),gate=gate,width=width)
