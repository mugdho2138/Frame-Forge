"""Six thousand trees: one flowing camera from a country road to a letter written in oaks. Private film; the engine is stickman/ in FrameForge."""
import sys; from pathlib import Path as _P; _H=_P(__file__).resolve().parent; sys.path[:0]=[str(_H.parents[2]),str(_H)]
from dataclasses import replace
from functools import lru_cache
from math import pi,sin,cos,radians
import numpy as np
from scipy.interpolate import PchipInterpolator
import scenes as X, country as C, timing
from scenes import *
from stickman.lettering import caption
from stickman.stage import Stage
V=timing.load(); A=[a for a,_ in V.lines]; Z=[b for _,b in V.lines]; SECONDS=round(Z[-1]+2.5,2)
def w(word,line): return next(a for a,_,x,i in V.words if i==line and word in x)
def ease(a,b,t): u=float(np.clip((t-a)/(b-a),0,1)); return u*u*(3-2*u)
act=stick.act; FX,FZ=-86.,30.; FG=G(FX,FZ); HX,HZ_=HOME; HY=25.0
CL=(A[5]+3.05,A[6]+.10)              # the cloud covers the picture between these two moments
JAN=(FX+.62,FG+.06,FZ+.98); HAT=(FX+.75,FG+.585,FZ+.17)
# ---- the balloon drifts over the wood
def balloon_at(t):
    if t<40: k=np.clip((t-7)/7.5,0,1); k=k*k*(3-2*k); return (2+8*k+.08*(t-14),27+4*k+.10*sin(t*.9),4+56*k)
    q=t-A[19]; k=ease(A[19]+1.6,A[19]+4.6,t); return (7-.5*q+25*k,33+.35*q+12*k+.10*sin(t*.9),-6-.9*q+42*k)
# ---- camera of each part: (second, eye, aim, lens)
o=balloon_at(14.6); by=o[1]+BF
A_=[(0,(-47,11.8,47.5),(-26,3.6,50),54),(1.3,(-35.5,9.8,49),(-14,2.8,50),54),(2.45,(-24.5,7.4,50),(-6,1.6,50),54),(3.3,(-15.5,2.6,50),(4,1.75,50),54),(4.7,(-5.5,1.75,50),(12,2.1,50),54),(5.8,(3.6,1.8,50.3),(13.5,2.3,47),53),(6.8,(8.6,2.0,56),(9.5,2.7,38),52),(7.8,(9.2,3.2,77.2),(8.8,2.3,56),53),(9.4,(9.8,3.5,79.0),(9.0,3.1,55),53),
 (11.2,(10.8,11,76),(9.6,16.5,54),50),(12.7,(10.6,25,71.5),(o[0],27.5,o[2]),48),(14.1,(o[0]+1.0,by+.80,o[2]+5.4),(o[0]+.05,by+1.52,o[2]),45),(16.2,(o[0]+.35,by+1.10,o[2]+3.5),(o[0],by+1.60,o[2]),44),(18.3,(o[0]+.1,by+1.35,o[2]+3.2),(o[0]+.02,by+1.66,o[2]),44),(19.9,(o[0]+.7,by+1.75,o[2]+4.6),(o[0]+.05,by+1.72,o[2]),45),(22.4,(o[0]+1.7,by+2.5,o[2]+7.6),(o[0]+.1,by+1.9,o[2]),47)]
B_=[(20.4,(FX+16,FG+60,FZ+46),(FX+4,FG+30,FZ),52),(21.7,(FX+13,FG+30,FZ+33),(FX+1,FG+6,FZ-4),52),(23.0,(FX+6.2,FG+7.0,FZ+11.5),(FX+.2,FG+2.0,FZ-4),51),(24.3,(FX+2.6,FG+2.2,FZ+5.6),(FX+.05,FG+1.75,FZ-3),50),(26.0,(FX+.35,FG+1.75,FZ+5.1),(FX,FG+1.78,FZ-6),50),(28.4,(FX+.25,FG+1.72,FZ+4.3),(FX+.12,FG+1.72,FZ-6),48),(29.4,(FX+.50,FG+1.74,FZ+2.6),(JAN[0],FG+1.66,JAN[2]),42),(30.05,(JAN[0],FG+1.66,FZ+1.66),(JAN[0],FG+1.63,JAN[2]),34),(30.8,(JAN[0],FG+1.65,FZ+1.56),(JAN[0],FG+1.63,JAN[2]),30)]
HP3=np.array(HAT)+(0,.05,0)
CD=[(29.4,tuple(HP3+(0,.03,-.42)),tuple(HP3),32),(30.05,tuple(HP3+(-.02,.05,-.52)),tuple(HP3),34),(31.3,(FX+.50,FG+1.15,FZ-1.9),(FX+.45,FG+.85,FZ+.8),44),(32.9,(FX+.10,FG+1.62,FZ-4.3),(FX+.0,FG+1.24,FZ+1.5),49),(35.0,(FX-.05,FG+1.70,FZ-4.75),(FX-.02,FG+1.30,FZ+1.5),50),(36.1,(FX+2.6,FG+2.3,FZ-5.4),(FX+16,FG+2.2,FZ+.5),50),(36.9,(FX+13,3.2,FZ-3),(FX+40,2.6,FZ+3),52),(37.8,(-32,3.0,34.5),(-6,2.2,34),52),(38.9,(-5.2,1.6,41.2),(.6,1.7,33.5),46),(40.9,(-.2,1.25,41.4),(.05,2.0,31),42),(42.7,(.5,1.45,41.2),(.10,1.55,31),43),(43.9,(1.0,3.6,44.5),(.1,1.6,30),46),(45.0,(1.6,9.5,52),(.2,.5,26),49),(47.3,(2.4,17,62),(0,0,8),50),(48.6,(2.0,13,46),(0,0,0),50),(50.4,(1.2,5.4,20),(.1,.8,-4),50),(52.2,(.55,2.55,4.4),(.05,1.45,-9),50),(55.2,(.45,3.1,4.6),(.05,1.45,-9),52),(56.4,(.40,2.5,3.7),(.05,1.45,-9),50),(57.9,(.35,2.2,2.9),(.05,1.45,-9),49),(60.3,(.15,1.95,1.35),(.12,1.42,-9),46)]
E1=[(60.95,(.22,2.7,3.0),(.12,1.7,-9),47),(61.9,(1.0,9,12),(.2,1.5,-6),50),(63.2,(3,18,40),(.5,2,4),51),(64.7,(5,14,68),(1.5,3.2,34),51),(66.1,(6.0,3.2,RD(6)+6.6),(1.0,3.1,56),52),(68.2,(4.0,2.2,RD(4)+5.6),(.8,2.7,56),51),(69.4,(1.6,2.1,65),(1.2,2.0,44),50),(70.5,(1.2,1.65,38),(1.2,1.65,18),52),(71.5,(1.15,1.65,13),(.6,1.55,-6),52),(72.1,(1.0,2.1,5.5),(1.2,4.2,-8),52),(72.9,(2.0,7.5,5.5),(3.6,20,-7),52),(73.7,(10,25,13),(5.0,30,-7),51),(74.9,(44,70,2),(4,12,-5),49),(76.35,(8,119,-52),(0,0,-1.5),45),(78.4,(-3,121,-57),(0,0,-1.2),45),(80.3,(-64,106,2),(-3,4,-10),47),(82.2,(-4,82,64),(0,8,-78),50),(84.0,(0,74,52),(0,13,-112),50),(86.1,(-14,44,-150),(-15,33,-268),52),(87.4,(HX+1.6,HY+7.5,HZ_+38),(HX+4,HY+7.5,HZ_-6),52),(88.65,(HX+3.35,HY+.64,HZ_+16.45),(HX+3.35,HY+.565,HZ_+15.6),42),(89.4,(HX+3.35,HY+.62,HZ_+16.12),(HX+3.35,HY+.565,HZ_+15.6),40)]
cx,cz=3.2,1.2
F_=[(88.2,(cx-.27,.545,cz-.66),(cx-.27,.47,cz-1.35),40),(88.85,(cx-.27,.56,cz-.50),(cx-.27,.47,cz-1.35),42),(90.2,(cx-.02,.63,cz+.02),(cx-.10,.52,cz-1.3),50),(91.1,(2.2,1.25,2.7),(.9,1.5,-9),50),(92.2,(.72,1.62,1.75),(-.02,1.42,-12),48),(95.2,(.50,1.55,.95),(-.08,1.42,-12),47),(98.6,(4,24,33),(-.6,3,-13),50),(102.6,(10,72,82),(-4,5,-34),53),(SECONDS+.1,(11,84,91),(-5,6,-38),53)]
G9=np.exp(-.5*np.linspace(-2,2,11)**2); G9/=G9.sum(); W9=np.linspace(-.22,.22,11)
class Path:
    def __init__(s,K):
        s.K=K; t=[k[0] for k in K]; assert all(b>a for a,b in zip(t,t[1:])),t; s.t=t; s.p=[PchipInterpolator(t,np.array([k[i] for k in K],float)) for i in(1,2,3)]
    def __call__(s,t):
        q=np.clip(t+W9,s.t[0],s.t[-1]); e,a=G9@s.p[0](q),G9@s.p[1](q); f=float(G9@s.p[2](q)); b=np.array([sin(t*.9),sin(t*1.3+1)*.7,0])*.005; return tuple(e+b),tuple(a+b*.4),f
PA,PB,PCD,PE,PF=map(Path,(A_,B_,CD,E1,F_))
X_=[(0,(-38,10.2,48.2),(-20,3.0,50),54),(.9,(-28.5,8.0,49.6),(-10,2.0,50),54),(1.75,(-19.5,3.4,50),(-6,1.6,50.4),53),(2.7,(-12.4,1.75,50),(-6.2,1.55,50.5),50),(4.6,(-10.2,1.55,50),(-6.2,1.42,50.55),46),(7.0,(-9.5,1.50,50),(-6.2,1.42,50.55),45)]
Y_=[(6.0,(8.6,3.15,76.7),(8.6,2.2,56),53),(7.8,(9.2,3.2,77.2),(8.8,2.3,56),53),(9.4,(9.8,3.5,79.0),(9.0,3.1,55),53),(11.2,(10.8,11,76),(9.6,16.5,54),50)]
G_=[(66.8,(5.2,2.6,RD(5)+6.0),(.9,2.9,56),51),(68.6,(4.0,2.7,RD(4)+5.7),(.8,3.4,56),51),(71.6,(3.2,31,75),(.6,4,8),51),(74.7,(2.6,40,72),(.4,16,0),51)]
H_=[(73.2,(0,127,-63),(0,0,-1.),45),(81.5,(0,113,-55),(0,0,-1.),45)]
I_=[(80.0,(0,82,68),(0,7,-80),50),(86.6,(0,72,52),(0,12,-108),50)]
J_=[(85.4,(HX+4,HY+11.5,HZ_+52),(HX+5,HY+10,HZ_-10),53),(89.4,(HX+3,HY+6.5,HZ_+37),(HX+3.4,HY+5.6,HZ_-2),52)]
K_=[(95.0,(9,70,80),(-4,5,-33),53),(SECONDS+.1,(11,82,90),(-5,6,-37),53)]
# ---- parts of the film. Two parts overlap where one world turns into the next
PX,PY,PJ,PK=map(Path,(X_,Y_,J_,K_))
def glide(a,b,t,r=.3):
    """From 0 to 1 at an even speed, with soft ends: the slowest top speed for a turn of this length."""
    u=float(np.clip((t-a)/(b-a),0,1)); v=1/(1-r)
    return v*u*u/(2*r) if u<r else(v*(u-r/2) if u<1-r else 1-v*(1-u)**2/(2*r))
def flyer(t): return np.array((21+.5*(t-72.5),43+.45*(t-72.5)+.08*sin(t*1.1),20+.3*(t-72.5)))      # the balloon of the second flight
from stickman.camera import Orbit,Take,even
class Drone:
    """Road, up to the man in the balloon, past him to the whole heart, then round to the hill. The camera always circles what it looks at."""
    T=(66.5,68.2,69.5,71.7,72.7,73.6,74.7,76.4,78.7,81.0,83.4,87.0)
    M=PchipInterpolator(T,(0,0,0,1,1,1,.80,0,0,0,0,0))                                              # how much of the aim is the man
    Q=PchipInterpolator(T,((.8,2.7,56),(.8,2.7,56),(.7,8,52),(.5,30,44),(8,20,14),(4,8,6),(0,1,0),(0,0,-1.5),(0,0,-1.5),(0,2,-16),(0,8,-80),(0,12,-110)))
    D=PchipInterpolator(T,(22,22,25,5.6,4.7,5.4,40,125,121,110,150,176))
    P=PchipInterpolator(T,(-1,-1,-8,-2,4,9,36,64,64,58,33.2,22.8))
    F=PchipInterpolator(T,(51,51,51,47,45,46,48,47,46.5,48,50,50))
    turn=staticmethod(lambda t:radians(8)*(1-ease(68.5,70,t))+pi*(glide(69.3,76.4,t)+glide(78.5,84.2,t)))
    def one(s,t):
        m=float(s.M(t)); q=(1-m)*np.array(s.Q(t))+m*(flyer(t)+(0,BF+1.62,0)); y=s.turn(t); p=radians(float(s.P(t))); d=float(s.D(t))
        return q+d*np.array((sin(y)*cos(p),sin(p),cos(y)*cos(p))),q,float(s.F(t))
    def __call__(s,t):
        q=[s.one(x) for x in t+W9]; e=sum(g*x[0] for g,x in zip(G9,q)); a=sum(g*x[1] for g,x in zip(G9,q)); f=sum(g*x[2] for g,x in zip(G9,q)); b=np.array([sin(t*.9),sin(t*1.3+1)*.7,0])*.005; e,a=e+b,a+b*.4
        k=ease(67.55,68.9,t)
        if k<1: e0,a0,f0=PE(min(t,68.4)); e=np.array(e0)*(1-k)+e*k; a=np.array(a0)*(1-k)+a*k; f=f0*(1-k)+f*k
        return tuple(e),tuple(a),float(f)
PG0=Drone()
HA_=np.array((HX+2.6,HY+3.2,HZ_+4.))
def PG(t):
    """After the arrow the camera follows it to the house on the hill, in one even approach."""
    if t<83.4: return PG0(t)
    q=[]
    for x in t+W9:
        e0,a0,f0=PG0(min(x,86.9)); e1=np.array(PG0(84.2)[0]); d0=e1-HA_; r0=np.linalg.norm(d0); k=even(x,84.0,88.3,.35); g=ease(84.0,88.4,x)
        dr=d0/r0*(1-g)+np.array((.02,.10,1.))*g; dr/=np.linalg.norm(dr); e=HA_+dr*r0**(1-k)*25.**k; b=ease(83.6,84.8,x); a=np.array(a0)*(1-ease(83.8,86.2,x))+HA_*ease(83.8,86.2,x)
        q.append((np.array(e0)*(1-b)+e*b,a,f0*(1-g)+51*g))
    return tuple(sum(g*x[0] for g,x in zip(G9,q))),tuple(sum(g*x[1] for g,x in zip(G9,q))),float(sum(g*x[2] for g,x in zip(G9,q)))
PG1=PG
PF_=Path([(q,*PG1(q)) for q in(85.6,86.0,86.4)]+[(87.55,(HX+2.3,HY+5.2,HZ_+33),(HX+3.2,HY+3.4,HZ_+2),51),(88.65,(HX+3.35,HY+.64,HZ_+16.45),(HX+3.35,HY+.565,HZ_+15.6),42),(89.4,(HX+3.35,HY+.62,HZ_+16.12),(HX+3.35,HY+.565,HZ_+15.6),40)])
def PG(t):
    if t<85.9: return PG1(t)
    k=ease(85.9,86.4,t); p,q=PG1(min(t,87.)),PF_(t); return tuple(np.array(p[0])*(1-k)+np.array(q[0])*k),tuple(np.array(p[1])*(1-k)+np.array(q[1])*k),p[2]*(1-k)+q[2]*k
PJ=PG
W0=(-6.2,1.42,50.35)
class Out:
    """To the old man, round him, straight back out of the wood to the road, and along it."""
    A=Path([k for k in X_ if k[0]<=2.7]+[(4.6,(-10.4,1.55,50),(-6.2,1.42,50.45),46)])
    B=Orbit((2.0,W0,6.6,-91,2,50),(4.4,W0,4.3,None,2,46),(6.9,W0,4.8,-1,4,47))
    C=Path([(5.6,(-6.28,1.76,55.1),W0,47),(6.35,(-6.2,1.80,56.4),W0,48),(7.4,(-5.4,3.0,68.),(-5.0,1.7,52),51),(8.4,(2.4,3.2,76.2),(3.6,2.5,55.5),53),(9.3,PA(9.3)[0],PA(9.3)[1],53),(9.8,PA(9.8)[0],PA(9.8)[1],53)])
    def __call__(s,t):
        def mix(p,q,k): return tuple(np.array(p[0])*(1-k)+np.array(q[0])*k),tuple(np.array(p[1])*(1-k)+np.array(q[1])*k),p[2]*(1-k)+q[2]*k
        o=mix(s.A(t),s.B(t),ease(2.3,3.7,t)) if t<3.7 else s.B(t); return o if t<5.7 else mix(o,s.C(t),ease(5.7,6.8,t)) if t<6.8 else s.C(t)
PX=Out()
PC=Path([k for k in CD if k[0]<=32.9]+[(35.0,(FX-.30,FG+1.63,FZ-3.55),(FX-.30,FG+1.40,FZ+1.6),48),(37.2,(FX-.27,FG+1.60,FZ-3.15),(FX-.30,FG+1.40,FZ+1.6),48)])
def twin(t):
    """The view of the yard, turned to the man in his field: he stands in the same spot of the picture."""
    e,a,f=PC(t); W=np.array((FX-.62,FG+.06,FZ+1.0)); g=lambda p:np.array((-.42,0,36.))+(np.array(p)-W)*(-1,1,-1); return g(e),g(a),f
PD=Path([(34.6,*twin(34.6)),(35.6,*twin(35.6)),(36.1,*twin(36.1)),(38.4,(-3.5,1.6,40.6),(-.35,1.45,34.8),46)]+[k for k in CD if k[0]>=40.9])
class End:
    """From the old man up and slowly round, until the whole heart stands upright in the middle."""
    B=PchipInterpolator((94.6,96.0,98.2,101.2,105.0,107.5),np.log((4.6,6.2,19,62,121,129))); U=PchipInterpolator((94.6,96.0,98.2,101.2,105.0,107.5),(6,9,30,52,64,65))
    def one(s,t):
        y=radians(5+175*even(t,96.4,105.4,.35)); u=radians(float(s.U(t))); k=ease(95.5,101,t); a=np.array((-.04,1.45,-4.))*(1-k)+np.array((0,0,-1.5))*k; d=float(np.exp(s.B(t)))
        return a+d*np.array((sin(y)*cos(u),sin(u),cos(y)*cos(u))),a,46.5
    def __call__(s,t):
        q=[s.one(x) for x in t+W9]; e,a=(sum(g*x[i] for g,x in zip(G9,q)) for i in(0,1)); k=ease(94.6,95.9,t)
        if k<1: e0,a0,f0=PF0(min(t,95.6)); return tuple(np.array(e0)*(1-k)+e*k),tuple(np.array(a0)*(1-k)+a*k),f0*(1-k)+46.5*k
        return tuple(e),tuple(a),46.5
PF0=PF; PE_=End(); PF=lambda t: PF0(t) if t<94.6 else PE_(t)
PARTS=dict(x=(0,9.6,PX),y=(6.1,9.5,PY),a=(0,21.8,PA),b=(20.9,30.55,PB),c=(29.85,36.6,PC),d=(35.0,61.8,PD),e=(60.8,89.3,PE),g=(66.7,87.2,PG),j=(86.0,89.4,PJ),f=(88.35,SECONDS,PF),k=(95.15,SECONDS,PK))
ORDER="xabcdegjf"
JOIN=dict(a=("mix",8.95,9.4),b=("mix",21.0,21.78),c=("mix",29.95,30.45),d=("mix",35.35,35.85),e=("mix",60.98,61.65),g=("mix",67.0,67.5),j=("mix",86.45,86.95),f=("mix",88.55,89.2))
# ---- small helpers
def who_(S,n,q,at,h,big=1.0,seed=0,**k):
    q=stick.alive(q,h,seed or len(n)); c=stick.CAST[n]; at=tuple(float(x) for x in at)
    if not X.seen_(S.cam,at): return
    d=max(1.,float(np.linalg.norm(np.subtract(at,S.cam[0])))); px=int(np.clip(2.7/d*1920/(2*np.tan(np.radians(S.cam[2])/2))*.72,160,1400))//100*100+60
    S.cards.append(Card(stick.draw(c,q,px),at,(stick.WIDE*big*c.size,stick.TALL*big*c.size),stick.FOOT*big*c.size,name=n,**k))
from stickman.render import seen
X.seen_=lambda cam,at: seen(cam,np.add(at,(0,1,0)),2.0)
def pop(t,t0,d=.28): u=float(np.clip((t-t0)/d,0,1)); return u*u*(3-2*u)*(1+.22*sin(pi*u)*(1-u)*2)
def sm(m,**k): return replace(m,**k)
def between(a,b,q):
    n=("sun_color","sky_color","bounce","fog","sky_horizon","sky_zenith","sky_glow","cloud_lit","cloud_shade","card_sun","card_shade"); f={x:tuple(float(v) for v in np.array(getattr(a,x))*(1-q)+np.array(getattr(b,x))*q) for x in n}
    return replace(a,exposure=a.exposure*(1-q)+b.exposure*q,fog_density=a.fog_density*(1-q)+b.fog_density*q,saturation=a.saturation*(1-q)+b.saturation*q,**f)
LIME=lambda u:(1,1,1)
def leaves_of(t):
    """The colour of the year on the crowns while the years run."""
    K=((60.9,(1.15,1.1,1.0)),(61.9,(1,1,1)),(62.55,(11,1.3,.5)),(63.1,(7.5,3.6,17.)),(63.7,(1.25,1.15,1.0)),(64.3,(11,1.3,.5)),(64.85,(7.5,3.6,17.)),(65.5,(1.2,1.12,1.0)),(66.2,(1,1,1)))
    T=[k[0] for k in K]; return tuple(float(np.interp(t,T,[k[1][i] for k in K])) for i in range(3))
# ---- worlds
def now(near,face=0.,gold=False,close=None,away=None,line=False,n=20000,grow=None,turf=None,skip=None,k=1.5,gap=None,air=False,hide=None):
    s=Shape(); X.road(s); land(s,gold=gold,turf=turf) if turf else land(s,gold=gold); forest(s,1.0,near,"summer",skip=skip,grow=grow,hide=hide); rim(s,gap=gap)
    flowers(s,n,(-32,32,-36,25),9,k,face=face,close=close,away=away,air=air); ring_of_stones(s)
    for q in range(-58,70,6): wall(s,(q,RD(q)-6.6),(q+6,RD(q+6)-6.6),.80,q+90)
    signpost(s,-19.0,RD(-19)-3.9); r=np.random.default_rng(3); x=r.uniform(-58,60,70); z=road_z(x)+r.uniform(5.5,17,70)
    for q in range(4): i=np.arange(70)%4==q; tile(s,boulder(q),np.c_[x,ground(x,z)+.1,z][i],(.25+.75*r.random(70)**2)[i][:,None],x[i],np.ones((i.sum(),3)))
    if line: path_line(s,-37,-248,9,33)
    return s
def verge(s,n,x0,x1): grass(s,n,(x0,x1,58,86),3,where=lambda x,z:np.abs(z-road_z(x))>3.0,k=.62)
CORR=lambda x,z:(np.abs(x-1.2)<np.where(z>54,1.05,1.45))&(z>4)
def world(part):
    """The Set of a part and the moving things that belong to it."""
    kit={}
    if part in "xya":
        At=Atlas(256); kit["red"]=vehicles.car(At,"c8322f"); kit["blue"]=vehicles.car(At,"2f6fb8")
        cut_=lambda x,z:((np.abs(z-50)<1.35)&(x>-21)&(x<9))|((np.abs(z-50)<3.0)&(x>-30)&(x<-11))|((np.abs(x-8.8)<1.35)&(z>49))
        s=now(lambda x,z:np.where((np.abs(z-50)<7)&(x>-46)&(x<20),2,np.where((z>28)&(x>-60)&(x<44),1,0)),n=12,skip=cut_,hide=(lambda x,z:((np.abs(x+6.2)<1.9)&(z>50))|((np.hypot(x+6.2,z-50.35)<5.6)&(x<-4.4)&(z>49))) if part=="x" else None); verge(s,17000,-30,44); grass(s,9000,(-24,16,42,58),12,k=.55)
        return Set(finish(s),MA,At.array(),(0,0,45),66,(-10,9,60),True),kit
    if part=="b":
        s=base(trees=False); farm(s,mugs=0); return Set(finish(s),SUNSET,None,(FX,0,FZ-2),15,(FX,FG+2,FZ+4),True),kit
    if part=="c":
        s=base("grey",trees=False); farm(s,True,1); return Set(finish(s),GREY,None,(FX,0,FZ),15,(FX,FG+2,FZ-4),True),kit
    if part=="d":
        s=Shape(); X.road(s); land(s,"summer",canopy=0); farm(s,True,1); P0=(.55,37.2)
        def ph(x,z):
            d=np.hypot(x-P0[0],z-P0[1])+C._n(x,z,.35,5)*.8; r=np.empty(len(d)); r[np.argsort(d)]=np.arange(len(d)); return np.sqrt(r)
        forest(s,.05,lambda x,z:np.zeros(len(x),int),"spring",k=1.0,grow=ph,skip=lambda x,z:(np.abs(x-1)<1.5)&(z>38.2)|(np.hypot(x+.42,z-36)<.8)|(np.hypot(x+.2,z-38.2)<1.1))
        flowers(s,19000,(-32,32,-36,25),4,1.15,close=lambda x,z:np.hypot(x,z)<5.5,away=lambda x,z:(np.hypot(x-.3,z-3.3)<2.0)|(np.hypot(x-.1,z+.7)<1.5)|((np.abs(x-.3)<.5)&(z>3)&(z<7)),grow=lambda x,z:np.hypot(x,z+4)+C._n(x,z,.6,8)*.9)
        grass(s,14000,(-16,16,16,47),5,k=.62,tint=(1.05,1.,.9)); grass(s,8000,(-9,9,-12,10),6,k=.42); ring_of_stones(s)
        o_=Shape(); chair(o_,(0,0,0),0,"c4823f",1.15); kit["chair"]=Solid(np.concatenate(o_.v),np.concatenate(o_.f))
        x_=Shape(); x_.box((0,.20,0),(.80,.36,.50),"a5713c","wood",step=.2); x_.box((0,.37,0),(.72,.04,.42),"5a3f28","dirt")
        for i in range(10): tile(x_,daffodil(2),np.array([[-.27+.135*(i%5),.2,-.10+.2*(i//5)]]),np.array([[1.15]]),np.array([.3*i-1.2]),np.ones((1,3)))
        kit["crate"]=Solid(np.concatenate(x_.v),np.concatenate(x_.f)); m_=Shape(); blob(m_,(0,.02,0),(.30,.13,.26),"5a3d26",3,3,.16,"dirt",.6); kit["mound"]=Solid(np.concatenate(m_.v),np.concatenate(m_.f))
        x_=Shape(); tile(x_,C.sapling(1),np.zeros((1,3)),np.ones((1,1)),np.zeros(1),np.array([(1.3,1.2,1.)])); kit["sap"]=Solid(np.concatenate(x_.v),np.concatenate(x_.f))
        st=Set(finish(s),MD,None,(0,0,6),92,(0,6,10),True); kit["m0"],kit["m1"]=MD,ME; return st,kit
    if part=="e":
        At=Atlas(256); kit["red"]=vehicles.car(At,"e0b02c"); r=np.random.default_rng(5)
        s=now(lambda x,z:np.where((np.abs(x-1.5)<9)&(z>49),2,np.where((z>42)&(np.abs(x-4)<34),1,np.where((z>28)&(np.abs(x-4)<20),0,-1))),n=21000,gold=True,turf=(0,-4,2.5),line=True,grow=lambda x,z:r.uniform(0,1,len(x)),skip=lambda x,z:CORR(x,z)&(z>40),close=lambda x,z:(z>4)&(np.abs(x-.8)<2.2),away=lambda x,z:np.zeros(len(x),bool),k=1.35)
        verge(s,12000,-22,34); grass(s,3500,(-1.5,4,8,60),8,k=.5); grass(s,9000,(HX-14,HX+18,HZ_+13.6,HZ_+34),3,k=.55)
        L=[(3.35,15.6,1.45,0.)]+[(3.35+a,15.6+b,k_,y) for a,b,k_,y in((-.30,-.12,1.3,.3),(.30,-.16,1.35,-.3),(.10,-.34,1.55,.1),(-.16,-.40,1.5,.2),(-.52,-.34,1.35,.4),(.55,-.40,1.4,-.4),(-.75,-.1,1.2,.3),(.80,-.15,1.2,-.2),(-.40,.12,1.0,.2),(.42,.10,1.0,-.2))]
        for a,b,k_,y in L: tile(s,daffodil(2),np.array([[HX+a,HY,HZ_+b]]),np.array([[k_]]),np.array([y]),np.ones((1,3)))
        o_=Shape(); chair(o_,(0,0,0),0,"c4823f",1.0); kit["chair"]=Solid(np.concatenate(o_.v),np.concatenate(o_.f)); return Set(finish(s),ME,At.array(),(0,0,0),92,(0,8,40),True),kit
    if part=="g":
        At=Atlas(256); kit["red"]=vehicles.car(At,"e0b02c")
        s=now(lambda x,z:np.where((np.abs(x-1.5)<9)&(z>49),2,np.where((z>42)&(np.abs(x-4)<34),1,np.where((z>28)&(np.abs(x-4)<20),0,-1))),n=24000,gold=True,turf=(0,-4,2.5),line=True,skip=lambda x,z:CORR(x,z)&(z>40),k=1.6,air=True); verge(s,12000,-22,34); grass(s,3500,(-1.5,4,8,60),8,k=.5)
        o_=Shape(); chair(o_,(0,0,0),0,"c4823f",1.0); kit["chair"]=Solid(np.concatenate(o_.v),np.concatenate(o_.f)); return Set(finish(s),ME,At.array(),(0,0,0),92,(0,8,40),True),kit
    if part=="j":
        s=Shape(); land(s,canopy=0); grass(s,16000,(HX-16,HX+20,HZ_+13.6,HZ_+40),3,k=.6)
        r=np.random.default_rng(2); x,z=HX+3.4+r.normal(0,5,240),HZ_+18+np.abs(r.normal(0,4.5,240)); tile(s,daffodil(1),np.c_[x,ground(x,z),z],(1.1+.5*r.random(240))[:,None],r.normal(0,.5,240),np.ones((240,3)))
        L=[(3.35,15.6,1.45,0.)]+[(3.35+a,15.6+b,k_,y) for a,b,k_,y in((-.30,-.12,1.3,.3),(.30,-.16,1.35,-.3),(.10,-.34,1.55,.1),(-.16,-.40,1.5,.2),(-.52,-.34,1.35,.4),(.55,-.40,1.4,-.4),(-.75,-.1,1.2,.3),(.80,-.15,1.2,-.2),(-.40,.12,1.0,.2),(.42,.10,1.0,-.2))]
        for a,b,k_,y in L: tile(s,daffodil(2),np.array([[HX+a,HY,HZ_+b]]),np.array([[k_]]),np.array([y]),np.ones((1,3)))
        return Set(finish(s),ME,None,(HX,HY,HZ_),45,(HX,HY+3,HZ_+30),True),kit
    if part=="k":
        s=now(lambda x,z:np.full(len(x),-1),n=24000,gold=True,turf=(0,-4,2.5),k=1.7,air=True); chair(s,(-.06,.0,-4),pi/2+.10,"b9783c",1.6); return Set(finish(s),MF,None,(0,0,0),92,(0,3,3),True),kit
    if part=="f":
        s=now(lambda x,z:np.where((z<-8)&(np.abs(x)<34),np.where((np.abs(x)<12)&(z<-24)&(z>-38),2,np.where((np.abs(x)<22)&(z>-46),1,0)),0),gold=True,turf=(.8,-1,4.2),close=lambda x,z:(np.hypot(x,z-1)<5.0)|(np.hypot(x-cx,z-cz+1.2)<3.2),away=lambda x,z:(np.hypot(x-.35,z-2.7)<1.15)|(np.hypot(x-cx,z-cz+.3)<.95)|((np.abs(x-1.6-(z-1.6)*.5)<.35)&(z>.8)&(z<3.4)),k=1.15,n=21000)
        X.posy(s,((cx+.24,cz-1.30,1.45,-.10),(cx-.27,cz-1.32,1.42,.10),(cx+.36,cz-1.42,1.32,-.35),(cx-.05,cz-1.65,1.62,.05),(cx-.56,cz-1.60,1.52,.3),(cx+.20,cz-1.02,1.02,.15),(cx-.62,cz-1.12,1.05,.2)))
        chair(s,(-.06,.0,-4),pi/2+.10,"b9783c",.98); straw(s,(.62,.05,-4.75),1.2,.12); grass(s,8000,(-6,6,-9,5),6,k=.42)
        return Set(finish(s),MF,None,(0,0,0),92,(0,3,3),True),kit
MA=replace(MORN,sun=(-.50,.52,.60),exposure=.86)
MD=replace(AUTUMN,sun=(-.50,.55,.50),sun_color=(4.2,2.9,1.6))
ME=replace(DAY,sun=(-.50,.55,.50),sun_color=(4.1,3.1,1.9),fog_density=.0004)
MF=replace(SUNSET,sun=(-.45,.42,.40),fog_density=.0005,sky_zenith=(.95,.66,.55),sky_horizon=(1.25,.88,.50),exposure=.97)
# ---- frames
def growth(part,t):
    W_=np.zeros((4,4)); W_[1]=(9,1,0,1); W_[2]=(99,1,0,1); W_[3]=(-9,1,0,1)
    if part=="d":
        n=float(np.interp(t,[42.35,42.6,43.3,A[12]+.35,w("হাজার",12)+.25,45.6,w("গাছ",12)+.35],[0,1,9,100,1000,1300,6300])); W_[1]=(np.sqrt(n)+(1.5 if n>0 else -9),6,0,1)
        W_[2]=(-9 if t<52.6 else 1.2+36*((t-52.6)/3.1)**1.35,3.2,0,1)
    if part=="g":
        a,b=w("তীরের",22)+.35,w("দিকে",22)+.10; W_[3]=(-3+45*float(np.clip((t-a)/(b-a),0,1)),2.5,0,1)
    if part=="e":
        g=ease(61.1,66.2,t); W_[1]=(-.5+2.6*g,1.1,.20,1); sn=max(np.exp(-((t-63.1)/.33)**2),np.exp(-((t-64.85)/.33)**2)); W_[2][3]=1-.75*sn; a,b=w("তীরের",22)-.15,w("পাহাড়ের",22)+.25; W_[3]=(-3+45*float(np.clip((t-a)/(b-a),0,1)),2.5,0,1)
    return W_
def frame(part,st,kit,t):
    S=Stage(PARTS[part][2](t),t,hold=15.0); h=S.h; e=S.cam[0]
    leaf=(1,1,1)
    if part in "xya":
        for c,x0,t0,v,side in(("red",-7,6.6,10,-1.15),("blue",32,7.0,-10,1.15)):
            x=x0+v*(t-t0)
            if -110<x<110: S.drive(kit[c],(x,G(x,RD(x))+.14,RD(x)+side),pi/2-.02+(pi if v<0 else 0),travel=abs(v)*(t-t0))
        m=mat((-19,G(-19,RD(-19)-3.9),RD(-19)-3.9),-.95)
        for q,o_,k in(("উইকওয়ার ২ মাইল",(-.10,2.12,.15),.27),("উটন হিল",(.35,1.66,.15),.24)): ytext(S,q,tuple((m@np.array((*o_,1)))[:3]),k,-.95)
        b=balloon_at(t); S.items.append(bal(b,pi/8)); f=(b[0],b[1]+BF+.10,b[2]+.02)
        if part=="x":
            m0=P(turn=-.75,mouth="flat",prop="cane",hr=(.34,-.32),hl=(-.30,-.42),gaze=(-.5,.2),nod=.1); m1=P(turn=-.15,mouth="smile",prop="cane",hr=(.34,-.32),hl=(-.05,-.10),el=1.,lids=.1)
            who_(S,"winston70",act(h,(0,m0),(w("একজন",1)-.05,m1),(w("গোপন",1)-.05,replace(m1,turn=.0,eyes="happy",roll=.03))),(-6.2,0,50.35),h); pup(S,(-6.35,0,51.25),"sit",1,True)
        if t<7.6:
            r=np.random.default_rng(6)
            for i in range(90): S.puffs.append(((-20+29*r.random()+.2*sin(t*.7+i),.4+3.2*r.random()+.1*sin(t+i*2),48.3+3.4*r.random()),.016,(1.,.95,.65),.75))
        look=P(turn=-.15,mouth="smile",hl=(-.44,.10),hr=(.36,-.10),prop="camera",gaze=(-.2,-.2)); down=replace(look,mouth="flat",nod=-.45,gaze=(-.1,-.9),lift=.3); wow=P(turn=-.05,mouth="o",eyes="wide",lift=.9,prop="camera",hr=(.37,-.02),hl=(-.30,.30),nod=-.35,gaze=(-.05,-.7)); rub=replace(wow,eyes="shut",mouth="flat",hl=(-.12,.24),hr=(.30,-.10)); up=replace(wow,nod=.1,gaze=(.0,.0),hl=(-.40,.34),mouth="grin")
        who_(S,"andy",act(h,(0,look),(w("নিচে",3)-.1,down),(A[4]+.05,replace(down,mouth="o",open=.6)),(w("চোখকেই",4)-.05,rub),(w("বিশ্বাস",4)+.15,wow),(w("কী",5),replace(wow,turn=.1)),(19.4,up)),f,h,.98)
        S.puffs+=[((b[0],b[1]+BF+2.75+.14*i,b[2]),.20-.025*i,(1.0,.62-.05*i,.20),.32*(.7+.3*sin(t*17+i))) for i in range(5)]
    if part=="b":
        x,z,g=FX,FZ,FG; tea=P(turn=.45,mouth="smile",eyes="happy",prop="tea",hr=(.20,-.16),hl=(-.32,-.30))
        who_(S,"winston",act(h,(0,tea),(A[6],replace(tea,turn=.05,eyes="dot",hl=(-.46,.20))),(A[7]-.1,tea),(w("তেত্রিশ",7)-.05,replace(tea,turn=.6,eyes="dot",gaze=(.6,0),mouth="grin")),(Z[7],replace(tea,turn=.55))),(x-.62,g+.06,z+.95),h)
        jt=P(turn=-.40,mouth="grin",eyes="happy",hr=(.36,-.10),hl=(-.30,-.25),prop="tea",roll=.05)
        who_(S,"janet",act(h,(0,jt),(w("জ্যানেটের",7)-.05,replace(jt,turn=.0,hl=(-.46,.24),mouth="smile",roll=0)),(w("তার",7),jt),(A[8]-.1,replace(jt,turn=0,roll=0,eyes="dot",mouth="smile",hl=(-.30,-.30)))),JAN,h)
        pup(S,(x+1.45,g+.06,z+1.35),"sit",-1); sunball(S,(x-125,300,z-800),24)
    if part=="c":
        x,z,g=FX,FZ,FG; sad=P(turn=-.55,mouth="sad",brow=.9,lids=.35,gaze=(-.7,-.6),hl=(-.22,-.50),hr=(.24,-.50),nod=-.5)
        who_(S,"winston",act(h,(0,sad),(w("বসার",9)-.05,replace(sad,lids=.6)),(A[10]-.1,replace(sad,turn=.2,brow=.3,lids=.15,nod=0,gaze=(.4,.2),mouth="flat"))),(x-.62,g+.06,z+1.0),h); pup(S,(x+.02,g+.06,z-1.25),"sit",1,False)
        if part=="c":
            r=np.random.default_rng(1)
            for i in range(26): S.puffs.append(((x+r.uniform(-3,3)+.1*sin(t*.5+i),g+(r.uniform(.05,3.4)-.05*t)%3.4,z+r.uniform(-2.4,1)),r.uniform(.012,.02),(.86,.90,1.0),.6))
    if part=="d":
        st.mood=between(kit["m0"],kit["m1"],round(ease(48.5,55.0,t)*20)/20)
        if 34.9<t<48.5:
            u=ease(42.0,42.5,t)-ease(42.9,43.4,t); th=P(turn=.30,mouth="flat",brow=.2,lift=.3,gaze=(.5,.4),hr=(.10,-.04),hl=(-.10,-.26),nod=.1); id_=P(turn=.30,mouth="smile",brow=.2,lift=.7,gaze=(.3,.6),hr=(.34,.20),hl=(-.30,-.25),nod=.3); sp=P(turn=.45,mouth="smile",prop="sapling",hr=(.36,-.10),hl=(-.32,-.2)); dn=P(turn=.55,mouth="smile",nod=-.35,gaze=(.5,-.8),hr=(.42,-.44),hl=(.26,-.46),y=-.02,lean=.26); joy=P(turn=.05,mouth="grin",eyes="happy",hl=(-.46,.32),hr=(.46,.32))
            who_(S,"winston",act(h,(0,th),(w("কিছু",10)-.05,id_),(A[11]-.15,sp),(w("গাছ",11)-.02,dn),(43.1,replace(joy,hl=(-.30,-.40),hr=(.30,-.42),eyes="dot",mouth="smile",nod=-.1,gaze=(.6,-.5))),(A[12]+.25,joy)),(-.42,0,36),h); pup(S,(-1.45,0,36.3),"sit",1)
            q=pop(t,42.32); 
            if q>0: M=mat((.18,0,36.35))@np.diag([q,q,q,1]); S.items+=[(kit["mound"],M,(1,1,1)),(kit["sap"],M,(1,1,1))]
        if t>48.5:
            c0=w("রাখল",14)-.05; q=float(np.clip((t-c0)/.34,0,1)); y=1.5*(1-q*q)+(.10*abs(sin((t-c0-.34)*13))*np.exp(-(t-c0-.34)*7) if t>c0+.34 else 0)
            if t>c0: S.items.append((kit["chair"],mat((0,.02+y,-4),pi-.5),(1,1,1)))
            if 0<t-c0-.33<.5:
                v=(t-c0-.33)/.5
                for i in range(12): S.puffs.append(((.75*(.5+v)*cos(i*.52),.08+.12*v,-4+.75*(.5+v)*sin(i*.52)),.07+.12*v,(.93,.88,.74),.45*(1-v)))
            S.items.append((kit["crate"],mat((.95,0,-1.95),-.25),(1,1,1)))
            idle=P(turn=.45,mouth="smile",lids=.15,hr=(.30,-.42),hl=(-.28,-.42)); lookc=replace(idle,gaze=(.4,-.5),nod=-.2); shh=P(turn=.0,mouth="smile",hr=(-.05,-.08),hl=(-.30,-.42),er=-1.,brow=-.15,lids=.12); set_=P(turn=.55,mouth="smile",hr=(.42,-.10),hl=(.30,-.12),nod=-.2,gaze=(.6,-.4))
            who_(S,"winston",act(h,(0,replace(idle,turn=-.2)),(A[13]+.3,replace(idle,turn=.1,hr=(.44,-.02),lift=.3)),(w("একটাও",13) if any("একটাও" in q[2] for q in V.words) else 50.7,replace(idle,turn=0)),(A[14]+.15,replace(lookc,hr=(.44,-.02),mouth="grin")),(c0-.25,set_),(Z[14]+.1,replace(idle,turn=.2,hr=(.38,-.16))),(w("জানত",15)-.05,shh)),(-.80,0,-3.65),h)
            tm=P(turn=-.4,mouth="grin",eyes="happy",prop="spade",hr=(.36,-.25)); who_(S,"tom",act(h,(0,replace(tm,eyes="dot")),(A[14]+.6,tm),(Z[14],replace(tm,eyes="dot",mouth="smile")),(w("পরিবার",15)-.05,replace(tm,turn=0))),(1.35,0,-4.6),h)
            mg=P(turn=.1,mouth="smile",eyes="happy",hr=(.30,-.42),hl=(-.30,-.42)); who_(S,"meg",act(h,(0,mg),(A[14]+.3,replace(mg,turn=-.2,mouth="grin",hl=(-.40,.24))),(Z[14],mg),(w("পরিবার",15)-.05,replace(mg,turn=0,mouth="grin"))),(-.02,0,-5.35) if t<c0-.4 else (.40,0,-5.55),h,.95) if t>49 else None
            pup(S,(-1.15,0,-2.35),"sit",1)
    if part=="e":
        leaf=leaves_of(t); x=-46+15.5*(t-63.9)
        if -75<x<90 and t<72: S.drive(kit["red"],(x,G(x,RD(x))+.14,RD(x)-1.15),pi/2-.02,travel=15.5*(t-60))
        k=1.15+2.45*ease(73.2,76.2,t)-1.6*ease(79,82,t); S.items.append((kit["chair"],mat((0,.02,-4),pi-.5*(1-ease(73,76,t)),s=k),(1,1,1)))
        if 69.5<t<76: who_(S,"winston70",P(turn=.2,mouth="smile",prop="cane",hr=(.34,-.32),lift=.4*ease(72,72.6,t),nod=.3*ease(72,72.6,t)),(-1.55,0,-3.4),h); pup(S,(1.7,0,-3.4),"sit",-1,True)
        if t>70.8:
            b=balloon_at(t); S.items.append(bal(b,.3+.02*t)); 
            if t<78: who_(S,"andy",P(turn=-.1,mouth="o",eyes="wide",lift=.8,prop="camera",hr=(.37,-.02),hl=(-.40,.30),nod=-.3,gaze=(0,-.7)),(b[0],b[1]+BF+.10,b[2]+.02),h,.98)
        if t>78: S.puffs+=[(p,r_,c_,a_) for p,r_,c_,a_ in spray(t)]+smoke_home(t)
        if 62.3<t<65.6:
            r=np.random.default_rng(2); snow=max(0,sin((t-62.3)/3.3*4*pi)); E=np.array(e)
            for i in range(120):
                fall=(i%2==0); q=E+np.array((r.uniform(-9,9),(r.uniform(-6,6)-(1.6 if fall else 2.6)*t+60)%12-6,-r.uniform(3,16))); S.puffs.append((tuple(q),.05 if fall else .06,((1,1,1),(.95,.50,.14))[0 if fall else 1],.8*(snow if fall else 1-snow)))
        k=ease(88.0,88.3,t)
    if part=="g":
        x=-46+15.5*(t-63.9)
        if x<90: S.drive(kit["red"],(x,G(x,RD(x))+.14,RD(x)-1.15),pi/2-.02,travel=15.5*(t-60))
        if 68.5<t<79:
            b=tuple(float(v) for v in flyer(t)); S.items.append(bal(b,.3+.02*t)); wave=P(turn=.15,mouth="grin",eyes="happy",prop="camera",hr=(.37,-.02),hl=(-.46,.20))
            who_(S,"andy",act(h,(0,wave),(73.0,P(turn=.2,mouth="o",eyes="wide",lift=.8,prop="camera",hr=(.37,-.02),hl=(-.40,.30),nod=-.3,gaze=(0,-.7)))),(b[0],b[1]+BF+.10,b[2]+.02),h,.98)
        S.items.append((kit["chair"],mat((0,.02,-4),pi,s=1.2+2.4*ease(72,75.5,t)-1.6*ease(79,82,t)),(1,1,1)))
        if t>78: S.puffs+=spray(t)+smoke_home(t)
    if part=="j": S.puffs+=spray(t)+smoke_home(t)
    if part=="k": S.puffs+=spray(t)+smoke_home(t); S.items.append(bal((-22+.5*(t-97),56,-24),.3+.03*t)); who_(S,"winston70",P(turn=.7,mouth="smile",y=-.15,fl=(.32,0.),fr=(.39,0.),kl=-1.,kr=-1.),(-.04,0,-4.0),h,1.6,yaw=0.)
    if part=="f":
        sit=P(turn=.70,mouth="smile",y=-.150,lean=-.04,fl=(.32,0.),fr=(.39,0.),kl=-1.,kr=-1.,hl=(.18,-.26),hr=(.22,-.25),el=-1.,er=-1.,lids=.10,gaze=(.3,.25))
        who_(S,"winston70",act(h,(0,sit),(w("চুপচাপ",24)-.1,replace(sit,nod=.14,lift=.35)),(93.9,replace(sit,nod=.14,lift=.2,eyes="happy")),(94.7,replace(sit,nod=.1))),(-.04,0,-4.0),h,yaw=0.); pup(S,(1.12,0,-3.35),"sit",-1,True); S.puffs+=spray(t)+smoke_home(t)
        r=np.random.default_rng(9)
        if t>90:
            for i in range(26):  # petals on the evening air
                v=(t*.10+r.random())%1; q=(r.uniform(-7,7)+1.2*sin(t*.6+i),.3+4.2*v,r.uniform(-9,1)); S.puffs.append((q,.026,(1.0,.86,.22),.85*sin(pi*v)*ease(90,91.5,t)))
    foc=float(np.linalg.norm(np.subtract(S.cam[1],S.cam[0]))); lens=0.
    if part=="f": lens=.55*(1-ease(89.4,91.0,t))
    if part in "ej": lens=.45*ease(88.0,88.7,t)
    F=S.frame(WORDS,SECONDS,lens=lens,low=.795+(.10*(ease(90.9,91.2,t)-ease(95.3,95.6,t)) if part=="f" else 0)); F.wave=growth(part,t); F.leaf=leaf; F.ink=0.
    if part=="f": F.focus=.62 if t<89.6 else foc
    if part in "ej" and t>87.9: F.focus=max(.8,float(np.linalg.norm(np.subtract((HX+3.35,HY+.565,HZ_+15.6),S.cam[0]))))
    if part=="x" and t>.9:
        q=ease(1.0,2.2,t)*(1-ease(5.6,7.6,t)); d=np.subtract(S.cam[1],S.cam[0]); d=d/np.linalg.norm(d); E_=np.array(S.cam[0]); sd=np.array((-d[2],0,d[0])); F.lamps=[(tuple(E_+d*4+sd*1.5+(0,2.2,0)),tuple(np.array((5.4,4.3,2.2))*q),9.),(tuple(E_+d*10-sd*2+(0,2.5,0)),tuple(np.array((6.6,5.2,2.6))*q),11.),(tuple(E_+d*17+sd*1+(0,2.5,0)),tuple(np.array((6.6,5.2,2.4))*q),12.)]
    if t>SECONDS-.45: F.fade=float(np.clip((t-SECONDS+.45)/.45,0,1))
    return F
def captions():
    out,run=[],[]
    def flush():
        if run: out.append((run[0][0]," ".join(x[2] for x in run),run[-1][1])); run.clear()
    for x in V.words:
        if run and (run[-1][3]!=x[3] or len(run)>=2 or len(" ".join(q[2] for q in run)+x[2])>13 or run[-1][2][-1] in ",।!?…\""): flush()
        run.append(x)
    flush(); rows=[]
    for i,(a,x,b) in enumerate(out):
        rows.append((a,x))
        if i+1<len(out) and out[i+1][0]-b>.35: rows.append((b+.22,""))
    return rows
WORDS=captions()
