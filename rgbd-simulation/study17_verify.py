"""Reconstruct pre-correction three-source decisions separately from geometry."""
from study17_score import *
from study16_model import Filter
from study16_imu import integrate
def check(d):
    rec=load(d/'result.json')
    i=rec['i'];model=Filter(i)
    enc=np.loadtxt(d/'encoder.csv',delimiter=',')
    imu=np.loadtxt(d/'imu.csv',delimiter=',')
    for name in ['start','query']:
        rgb,z,_,h=frame(d/name);t=h['t']
        probe=load(R/'log'/d.name/name/str(i)/'result.json')
        p=probe['pose'];w=enc[np.argmin(abs(enc[:,0]-t)),3:]
        data=None
        if name=='query':
            a=rec['start']
            u=imu[(imu[:,0]>a-.35)&(imu[:,0]<t+.2)].copy()
            ids=np.arange(len(u))
            slope,offset=np.polyfit(ids,u[:,0]+.01,1)
            u[:,0]=ids*slope+offset
            data=dict(inc=integrate(u,a,t)[0].tolist())
            assert np.allclose(data['inc'],rec['imu']['inc'])
            shift=np.array(rec['shift'])
            model.x[:2]+=shift
            off=complex(*shift)/model.base.k
            p=[p[0]+off.real,p[1]+off.imag,p[2]]
        res=model.update(p,probe['inliers'],w,data,detect(rgb,z))
        saved=rec['first' if name=='start' else 'base']
        assert np.allclose(res['pose'],saved['pose']) and res['state']==saved['state']
        assert np.allclose(res['memory'],saved['memory'])
if __name__=='__main__':
    for d in sorted((R/'trials').iterdir()):check(d)
