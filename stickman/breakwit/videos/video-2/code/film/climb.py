"""The run at the fence, the climb and going over it. Everything is placed in the real place (metres) and then seen through the lens.
Run: recording 02_03, climb: order and distances of recording 13_33 (CMU Motion Capture Database)."""
import os,numpy as np
from math import *
from scipy.interpolate import PchipInterpolator as PC
from cast import Pose,solve
S=lambda t,a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
T0,T1,T2,T3=28.05,29.25,31.20,32.15        # starts to run, jumps, hands on the rail, gone
Y0,Y1,TOP,ST=-3.25,-.55,4.22,.70           # from where to where he runs; height of the rail; one hold to the next
RUN=np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)),"run.npz")); N=len(RUN["hips"]); STRIDE=float(RUN["stride"])
JN=[k for k in RUN.files if k!="stride" and not k.endswith("hand")]
def way(t): return (Y1-Y0)*min(1,max(0,(t-T0)/(T1-T0)))**1.4
def runner(w):
    q=(w/STRIDE%1)*N; i=int(q); f=q-i; return {k:RUN[k][i%N]*(1-f)+RUN[k][(i+1)%N]*f for k in RUN.files if k!="stride"}
def place(J,at,h):
    """Joints of a body that looks along h, standing at at -> points in the place."""
    h=np.asarray(h,float); h=h/np.linalg.norm(h); X,Z=np.array((-h[1],h[0],0)),np.array((h[0],h[1],0)); at=np.asarray(at,float)
    return {k:(v if k in("face","moving") else (0 if k.endswith("hand") else at)+X*v[0]+Z*v[2]+np.array((0,0,1.))*v[1]) for k,v in J.items()}
def seen(c,at,w,view):
    """Points in the place -> joints which, drawn on his card with this view, land exactly where the lens sees those points."""
    at=np.asarray(at,float); d=c.E-at; d[2]=0; d/=np.linalg.norm(d); r=np.cross((0,0,1),d); s_,c_=sin(radians(view)),cos(radians(view)); o={}
    for k,p in w.items():
        if k in("face","moving"): o[k]=p; continue
        if k.endswith("hand"): x,y,z=p@r,p[2],p@d
        else: a=p-c.E; q=c.E+a*(((at-c.E)@d)/(a@d))-at; x,y,z=q@r,q[2],(p-at)@d
        o[k]=np.array((x*c_-z*s_,y,x*s_+z*c_))
    return o
HZ=PC((29.25,29.36,29.62,30.4,31.2,31.42,31.60,31.80,31.95,32.2),(1.02,1.00,1.62,2.74,3.84,4.27,4.40,4.33,3.95,3.0))
HY=PC((29.25,29.62,31.1,31.42,31.60,31.80,31.95,32.2),(Y1,-.27,-.25,-.10,.04,.24,.42,.46))
def hold(H,c,o):
    q=(H-1.62)/ST+o; n=floor(q); f=q-n; g=lambda n:(lambda z:TOP if z>TOP-.25 else z)(1.62+c+(n-o)*ST); u=S(f,.62,1); return g(n)*(1-u)+g(n+1)*u,sin(pi*u)
def climbing(t):
    """hips, lean, side, heading, and the four holds: l is world -x (the left of the picture), r is world +x"""
    H=float(HZ(t)); o={}
    for k,c,off,x in(("rw",.84,.0,.27),("lf",-.30,.14,-.13),("lw",.84,.5,-.19),("rf",-.30,.64,.13)):
        z,m=hold(H,c,off); o[k]=np.array((x,-.02-(.07 if k[1]=="w" else .13)*m-(.03 if k[1]=="f" else 0),z))
    ph=(H-1.62)/ST*2*pi; return np.array((.035*sin(ph),float(HY(t)),H)),6.,4*sin(ph),o
# going over: time, lean, turn (0 at the fence .. 180 back at it), left hand, right hand, left foot, right foot
OV=[(31.42,34, 0,(-.21,.0,TOP),(.24,.0,TOP),(-.13,-.05,3.56),(.42,-.16,4.02)),
    (31.58,34,30,(-.23,.0,TOP),(.22,.0,TOP),(-.16,-.06,3.60),(.44,.30,4.10)),
    (31.72,26,75,(-.24,.0,TOP),(.18,.0,TOP),(-.52,-.34,3.98),(.20,.16,3.62)),
    (31.79,21,100,(-.24,.0,TOP),(.17,.0,TOP),(-.76,-.02,4.38),(.17,.12,3.50)),
    (31.86,16,130,(-.24,.0,TOP),(.17,.0,TOP),(-.66,.30,4.02),(.15,.09,3.40)),
    (32.00,8,180,(-.20,.0,TOP),(.17,.0,TOP),(-.20,.16,3.12),(.13,.10,3.05)),
    (32.20,6,180,(-.20,.22,4.1),(.20,.22,4.1),(-.12,.3,2.2),(.12,.3,2.15))]
def body(t):
    """-> all joints as points in the place (X of the fence = 0), heading, side of the wire of each limb"""
    if t<T2: hips,lean,side,o=climbing(t); turn=0
    else:
        a=climbing(T2); K=[(T2,a[1],0)+tuple(a[3][k] for k in("lw","rw","lf","rf"))]+OV; tt=[k[0] for k in K]; g=lambda i:PC(tt,np.array([k[i] for k in K],float))(t)
        lean,turn=float(g(1)),float(g(2)); side=a[2]*(1-S(t,T2,T2+.2)); o=dict(zip(("lw","rw","lf","rf"),(g(3),g(4),g(5),g(6)))); hips=np.array((a[0][0]*(1-S(t,T2,T2+.2)),float(HY(t)),float(HZ(t))))
    if t<T1+.40:       # out of the run: each hand and foot travels from where it was to its hold
        J=place(runner(way(T1)),(0,Y1,.14),(0,1)); e=dict(rw=(.02,.26),lw=(.05,.32),rf=(.12,.37),lf=(.18,.40)); src=dict(rw="lwr",lw="rwr",rf="lankle",lf="rankle")
        for k,(a,b) in e.items(): u=S(t,T1+a,T1+b); o[k]=J[src[k]]*(1-u)+o[k]*u
        lean=lean+6*(1-S(t,T1,T1+.3))
    b=S(turn,10,60); a=radians(turn); h=np.array((-sin(a),cos(a))); X=np.array((-h[1],h[0])); loc=lambda p:(float((p[:2]-hips[:2])@X),float(p[2]-hips[2]+.912),float((p[:2]-hips[:2])@h))
    # his own left and right: at the fence his "r" side is world -x
    P=Pose(hips=(0,.912,0),lean=(lean,side),slump=4,ground=False,lw=loc(o["rw"]),rw=loc(o["lw"]),lf=loc(o["rf"]),rf=loc(o["lf"]),le=(-.8,-.7,-.1),re=(.8,-.7,-.1),lk=(-.55-1.2*b,.25,1-.75*b),rk=(.55+1.2*b,.25,1-.75*b),lh="grip",rh="grip")
    J=solve(P)[0]; return place(J,(hips[0],hips[1],hips[2]-.912),h),h,hips
