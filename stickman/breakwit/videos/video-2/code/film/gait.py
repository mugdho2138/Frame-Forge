"""Sable's plain walk: both legs stay straight, the body upright, one foot always on the ground without sliding."""
import numpy as np
from math import *
from dataclasses import replace
from cast import Pose,solve
from stickman.sable.bones import THIGH,SHIN,HIPJ,UPPER,FORE,ANKLE
LEG=THIGH+SHIN-.001
def walk(P,way,step=.27,pitch=.0,arms=1.0,amp=1.0):
    """P: his look (view, face). way: metres walked so far. step: half a stride. amp 0..1 leads from standing to walking."""
    J=solve(replace(P,ground=True))[0]; J={k:(np.array(v,float) if k!="face" else v) for k,v in J.items()}; s=step*amp; ph=way/(4*step); feet={}
    for q,o in(("l",0.),("r",.5)):
        f=(ph+o)%1
        if f<.5: z=s*(1-4*f); y=0.
        else: u=(f-.5)*2; e=u*u*(3-2*u); e=.35*u+.65*e; z=-s+2*s*e; y=.045*amp*sin(pi*u)
        feet[q]=(z,y,f)
    st=[q for q in"lr" if feet[q][2]<.5][0]; hy=ANKLE+sqrt(LEG**2-feet[st][0]**2); d=np.array((.010*amp*(-1 if st=="l" else 1)*sin(pi*min(1,feet[st][2]*2)),hy-J["hips"][1],0)); 
    for k in J:
        if k!="face" and not k.endswith("hand") and "ankle" not in k and "knee" not in k: J[k]=J[k]+d
    for q,sx in(("l",-1),("r",1)):
        z,y,f=feet[q]; hip=J[q+"hip"]; a=np.array((sx*(.075+.040*abs(cos(radians(P.view)))),ANKLE+y,z)); J[q+"ankle"]=a; J[q+"knee"]=hip+(a-hip)*THIGH/LEG
        o="r" if q=="l" else "l"; sw=feet[o][0]/max(step,.01)*arms; up=radians(3+19*sw); el=radians(9+8*max(0,sw)); sh=J[q+"sh"]; out=sx*.10
        u=np.array((out,-cos(up),sin(up))); u/=np.linalg.norm(u); w=np.array((out*.55,-cos(up+el),sin(up+el))); w/=np.linalg.norm(w); J[q+"el"]=sh+u*UPPER; J[q+"wr"]=J[q+"el"]+w*FORE; J[q+"hand"]=w
    if pitch:
        v=radians(P.view)
        for k in list(J):
            if "ankle" in k or "knee" in k: z=-J[k][0]*sin(v)+J[k][2]*cos(v); J[k]=J[k]+np.array((0,-z*pitch,0))
    J.pop("moving",None); return J
