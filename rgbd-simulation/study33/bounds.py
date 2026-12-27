import numpy as np
def safety_distance(truth,scene):
    # Conservative bounding circle around the complete base including wheels.
    x,y=truth[:,1:3].T
    margin=np.minimum.reduce([x+2.35,12.35-x,scene['width']-abs(y)])
    for cx,cy,dx,dy in scene['blocks']:
        d=np.hypot(np.maximum(abs(x-cx)-dx/2,0),np.maximum(abs(y-cy)-dy/2,0))
        margin=np.minimum(margin,d)
    for name,(cx,cy) in scene['centers'].items():
        margin=np.minimum(margin,np.hypot(x-cx,y-cy)-(.22 if name=='crate' else .17))
    return margin-.31
