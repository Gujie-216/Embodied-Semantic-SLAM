import numpy as np
from belief import rot,wrap,choose

def advance(pred,old,new):
    delta=rot(old[2]).T@(new[:2]-old[:2])
    return np.r_[pred[:2]+rot(pred[2])@delta,wrap(pred[2]+new[2]-old[2])]
