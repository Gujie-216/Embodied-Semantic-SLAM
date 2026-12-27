"""Two-pose filter in an axis-aligned corridor. No simulator or truth imports."""
import numpy as np
from scipy.optimize import least_squares
from scipy.special import expit
from math import pi

def rot(a):
    return np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])

def wrap(a):return np.arctan2(np.sin(a),np.cos(a))
def opposite(p):return np.array([10-p[0],-p[1],wrap(p[2]+pi)])

def room(i,style):
    # Width and jamb geometry are shared priors. The occupied end is not.
    w=[3.35,3.08,3.45][i%3]
    s=(-1)**i
    door=1.27+.09*(i%3)
    side=-s*(w-1.16)
    arch=[[(door-1.65)/2,side,door+1.65,.12],[door+1.74,side,1.96,.12]]
    wall=[door+.12,side-.68*s,.48,.13]
    def flip(z):return [10-z[0],-z[1],z[2],z[3]]
    blocks=arch+[flip(z) for z in arch]
    if style!='symmetric':blocks.append(wall)
    return dict(width=w,blocks=blocks)

def track(X,pred,w):
    # A local chart around end A and its exact 180-degree counterpart.
    if len(X)<45:return None
    v=X[6:]-X[:-6]
    e=np.linalg.norm(X[3:-3]-(X[6:]+X[:-6])/2,axis=1)
    v=v[(e<.065)&(np.linalg.norm(v,axis=1)>.105)]
    if len(v)<10:return None
    a=-np.angle(np.mean(np.exp(4j*np.arctan2(v[:,1],v[:,0]))))/4
    a+=np.rint((pred[2]-a)/(pi/2))*(pi/2)
    z=np.array([pred[0],pred[1],a])
    for band in (.52,.10):
        x,y=(X@rot(z[2]).T+z[:2]).T
        left=abs(x+2.35)<band
        side=abs(abs(y)-w)<band
        if min(left.sum(),side.sum())<6:return None
        sign=np.sign(y[side])
        def f(p):
            xx,yy=(X@rot(p[2]).T+p[:2]).T
            return np.r_[xx[left]+2.35,yy[side]-sign*w]
        z=least_squares(f,z,loss='soft_l1',f_scale=.02).x
    if np.median(abs(f(z)))>.04:return None
    return z

def cast(z,ang,model):
    """Predict first wall return, ignoring movable objects."""
    x,y,a=z;w=model['width']
    u=np.cos(ang+a);v=np.sin(ang+a)
    u=np.where(abs(u)<1e-8,1e-8,u);v=np.where(abs(v)<1e-8,1e-8,v)
    r=np.minimum(np.where(u>0,(12.35-x)/u,(-2.35-x)/u),
                 np.where(v>0,(w-y)/v,(-w-y)/v))
    for cx,cy,dx,dy in model['blocks']:
        ax=(cx-x)/u;ay=(cy-y)/v
        near=np.maximum(ax-dx/2/abs(u),ay-dy/2/abs(v))
        far=np.minimum(ax+dx/2/abs(u),ay+dy/2/abs(v))
        r=np.minimum(r,np.where((near>0)&(near<far),near,np.inf))
    return r

def rays(p,angles,model):
    a,b=[cast(z,angles,model) for z in [p,opposite(p)]]
    valid=(abs(a-b)>.24)&(np.minimum(a,b)<4.5)
    return a,b,valid

def measure(X,p,model,obs,M):
    a,b,mask=rays(p,np.arctan2(X[:,1],X[:,0]),model)
    r=np.linalg.norm(X,axis=1)
    support=[int(np.sum(mask&(abs(r-h)<.085))) for h in (a,b)]
    A,B=support
    # Angular support in degrees, accounting for sampling density.
    angle_step=float(np.median(abs(np.diff(np.unwrap(np.arctan2(X[:,1],X[:,0]))))))
    span=np.degrees(angle_step)*abs(A-B)
    strength=min(1.,span/5.) if max(A,B)>=3 and span>=1.4 else 0.
    structure=float(np.sign(A-B)*strength)
    vision=0.
    if len(obs)>=2:
        errors=[max(np.linalg.norm(z[:2]+rot(z[2])@v-M[k]) for k,v in obs.items())
                for z in (p,opposite(p))]
        if min(errors)<.17:vision=1. if errors[0]<errors[1] else -1.
    return dict(support=support,span=float(span),structure=structure,vision=vision)

def update(prior,evidence,instant=False):
    # Conservative log likelihood cap for correlated returns.
    ll=2.2*evidence['structure']+2.2*evidence['vision']
    logit=0 if instant else .94*np.log(prior/(1-prior))
    return float(expit(np.clip(logit+ll,-8,8)))

def entropy(q):
    q=np.clip(q,1e-10,1-1e-10)
    return -q*np.log2(q)-(1-q)*np.log2(1-q)

def gain(q,acc):
    # Symmetric binary sensor model: mutual information in bits.
    return float(entropy(q*acc+(1-q)*(1-acc))-entropy(acc))

def clearance(X,endpoint):
    d=endpoint@endpoint
    t=np.clip(X@endpoint/max(d,1e-9),0,1)
    return float(np.min(np.linalg.norm(X-t[:,None]*endpoint,axis=1)))

def choose(X,p,q,model,mode,visited,budget):
    actions=[];angles=np.deg2rad(np.arange(-179,181))
    for yaw in (0.,-.5,.5,-.94,.94,-1.36,1.36):
        for length in (.40,.78,1.12,1.47):
            if length>budget+.001:continue
            move=length*np.array([np.cos(yaw),np.sin(yaw)])
            dest=p[:2]+move
            free=clearance(X,rot(-p[2])@move)
            if free<.52 or min(np.linalg.norm(dest-v) for v in visited)<.28:continue
            candidate=np.r_[dest,yaw]
            _,_,mask=rays(candidate,angles,model)
            coverage=int(sum(mask))
            acc=.5+.4*min(coverage/9,1)
            info=gain(q,acc)
            merit=info-.075*length-.025*abs(wrap(yaw-p[2]))+.004*min(free,1)
            if mode in ('fixed','stride'):
                step=1.47 if mode=='stride' and len(visited)==1 else .40
                merit=-abs(length-step)-abs(yaw)
            actions.append(dict(yaw=yaw,length=length,free=free,bits=info,
                                span=coverage,merit=float(merit)))
    if not actions:return None
    best=max(actions,key=lambda x:x['merit'])
    if mode not in ('fixed','stride') and best['bits']<.008:return None
    return best
