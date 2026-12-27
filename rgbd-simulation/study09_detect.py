"""Suppress thin brick-texture bridges before Study08 face geometry checks."""
from study08_vision import detect as faces
import numpy as np
import cv2
def detect(rgb,depth):
    mask=((rgb[:,:,2]>90)&(rgb[:,:,1]<35)&(rgb[:,:,0]<35)).astype('uint8')
    keep=cv2.morphologyEx(mask,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
    return faces(np.where(keep[:,:,None]>0,rgb,0).astype('uint8'),depth)
