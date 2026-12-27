"""Instrumented repeat only. Log velocity commands and wheel odometry during hold."""
import execute,sys
from pathlib import Path
import numpy as np
i=int(sys.argv[1]);root=sys.argv[2]
cmd=[];original=execute.Robot.send
def traced(self,v=0.,w=0.):
    if self.enc:cmd.append([self.enc[-1][0],v,w,*self.pose])
    original(self,v,w)
execute.Robot.send=traced
execute.run(i,'prolonged',root)
np.savetxt(Path(root)/str(i)/'prolonged'/'cmd.csv',cmd,delimiter=',')
