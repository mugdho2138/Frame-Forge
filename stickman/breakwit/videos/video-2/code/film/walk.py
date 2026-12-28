"""Walking and standing in the real place: every footprint is one fixed point on the floor, the lens only looks at it."""
import numpy as np
from math import *
from dataclasses import replace
from cast import solve
from stickman.sable.bones import THIGH,SHIN,UPPER,FORE,ANKLE,reach
import climb as CL
LEG=THIGH+SHIN-.001
def S(t,a,b): u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def trap(t,t0,t1,D,a=.0,b=.5):
    """metres walked at t: D metres between t0 and t1, a seconds to get going, b seconds to stop"""
    T=t1-t0; v=D/(T-a/2-b/2); x=min(max(t-t0,0),T)
    if a and x<a: return v*x*x/a/2
    if x<=T-b: return v*(x-a/2)
    return D-v*(T-x)**2/(2*b)
def foot(n0,w,L,N):
    """One foot (n0 even or odd prints): its place along the way, its height, and how much it stands as he stands (1) or on the line he walks (0). Prints at n*L, both feet together at 0 and at N*L."""
    h=L/2; P=[0.]+[n*L for n in range(1,N+1) if n%2==n0]+([N*L] if N%2!=n0 else []); m=lambda x:1. if x<1e-6 or x>N*L-1e-6 else 0.
    for a,b in zip(P,P[1:]):
        if b-a<1e-6: continue
        last=b==N*L and N%2!=n0; s,e=(max(0,b-3*h),b-h) if not last else (b-h,b)
        if w<s: return a,0.,m(a)
        if w<e: u=(w-s)/(e-s); q=u*u*(3-2*u); return a+(b-a)*(.35*u+.65*q),.045*sin(pi*u)*min(1,(b-a)/(2*L)+.25),m(a)*(1-q)+m(b)*q
    return P[-1],0.,1.
def arc(h0,h1,way=0):
    a0,a1=atan2(h0[1],h0[0]),atan2(h1[1],h1[0]); d=(a1-a0+pi)%(2*pi)-pi; return a0,(d if not way or d*way>0 else d+2*pi*way)
def ang(h0,h1,u,way=0): a,d=arc(h0,h1,way); return np.array((cos(a+d*u),sin(a+d*u)))
def body(P,at,h,w=None,D=None,step=.27,amp=1.,floor=None,first=0,turn=None,look=None,arm=1.,wide=.10):
    """-> joints in the place. w metres walked of D (None: he stands). amp: how much of the walk is in the arms. arm: how far they swing; wide: how far they hang out to the side. turn (h0,h1,u,way): the feet follow one after the other."""
    J=solve(replace(P,ground=True) if w is not None else P)[0]; J={k:(np.array(v,float) if k not in("face","moving") else v) for k,v in J.items()}; J.pop("moving",None); at=np.asarray(at,float); fl=floor or (lambda y:0.)
    if w is not None:
        N=max(1,round(D/(2*step))); L=D/N; F={}
        for q,n0,sx in(("l",first,-1),("r",1-first,1)): z,y,m=foot(n0,w,L,N); F[q]=np.array((sx*.080*(1-m)+J[q+"ankle"][0]*m,ANKLE+y,z-w))
        hy=min(F[q][1]+sqrt(max(.3,LEG**2-F[q][2]**2-(F[q][0]-J[q+"hip"][0])**2)) for q in"lr"); d=np.array((0,hy-J["hips"][1],0))
        for k in J:
            if k!="face" and not k.endswith("hand") and "ankle" not in k and "knee" not in k: J[k]=J[k]+d
        for q,sx in(("l",-1),("r",1)):
            J[q+"knee"],J[q+"ankle"],_=reach(J[q+"hip"],F[q],THIGH,SHIN,(sx*.12,0,1),150)
            o="r" if q=="l" else "l"; sw=max(-1,min(1,F[o][2]/(L/2))); up=radians(3+19*sw*arm); el=radians(9+8*max(0,sw)*arm); sh=J[q+"sh"]; out=sx*wide
            u=np.array((out,-cos(up),sin(up))); u/=np.linalg.norm(u); v=np.array((out*.55,-cos(up+el),sin(up+el))); v/=np.linalg.norm(v); e=sh+u*UPPER
            for k,n in((q+"el",e),(q+"wr",e+v*FORE),(q+"hand",v)): J[k]=J[k]*(1-amp)+n*amp
    W=CL.place(J,at,h if look is None else look)
    if look is not None: A_=CL.place(J,at,h); [W.__setitem__(q+"ankle",A_[q+"ankle"]) for q in"lr"]   # look: the way his trunk is drawn; his feet keep the way he goes
    for i,q in enumerate("lr"):
        if turn:
            a,da=arc(turn[0],turn[1],turn[3] if len(turn)>3 else 0); n=2 if abs(da)>1.6 else 1; uq=0; up=0   # a wide turn takes two steps of each foot
            for j in range(n): k=2*j+i; x=S(turn[2],k/(2*n),(k+1)/(2*n)); uq+=x/n; up+=sin(pi*x)
            a+=da*uq; f=CL.place({"x":J[q+"ankle"]},at,(cos(a),sin(a)))["x"]+(0,0,.035*up); W[q+"knee"]=W[q+"knee"]+(f-W[q+"ankle"])*.5; W[q+"ankle"]=f
        dz=fl(W[q+"ankle"][1])-at[2] if floor else 0.; W[q+"ankle"]=W[q+"ankle"]+(0,0,dz); W[q+"knee"]=W[q+"knee"]+(0,0,dz*.5)
    if look is not None:
        fw=np.array((look[0],look[1],0.)); r=np.array((-look[1],look[0],0.)); g=np.array((h[0],h[1],0.)); up=np.array((0,0,1.)); s0=np.sign(W["rsh"]@r-W["lsh"]@r) or 1.; r=r*s0; b=lambda v:np.array((v@r,v@up,v@fw)); pole=b(fw*.6+g*.4)
        for q,sx in(("l",-1),("r",1)): k,_,_=reach(np.zeros(3),b(W[q+"ankle"]-W[q+"hip"]),THIGH,SHIN,tuple(pole+(sx*.12,0,0)),150); W[q+"knee"]=W[q+"hip"]+r*k[0]+up*k[1]+fw*k[2]
    return W
def facing(E,at,v):
    """the direction in the place that a body has when the lens at E sees it at the angle v"""
    d=np.asarray(E[:2],float)-np.asarray(at[:2],float); d/=np.linalg.norm(d); r=np.array((-d[1],d[0])); return d*cos(radians(v))+r*sin(radians(v))
