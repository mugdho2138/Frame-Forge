"""The places of Kanabhula as film pictures: python places.py [field yard beel] [--small]"""
import sys, cast, time; from cast import _P
import numpy as np, cv2
from math import pi, sin, cos, radians
from dataclasses import replace
from stickman.cinema.rig import *; from stickman.cinema import motion as M
from stickman.cinema.world import *
from stickman.cinema import nature as N; from stickman.cinema.nature import Soup, hexc, Hills, terrain
OUT=_P(__file__).resolve().parents[1]/"images"; OUT.mkdir(exist_ok=True)
def actor(who,clip,i,at,light,face=Pose(),am=None,px=1500,glow=1.0,near=None,far=None,**kw):
    S,_=M.play(clip,**kw); s=M.reach(S[i],near,far); s=M.aim(s,am) if am is not None else s; return Sheet(draw_skel(who,s,face,px,light),at,TALL,FOOT,glow),s
def night_sky(moon=(-.5,.45,-.75),hazy=.9):
    h,w=256,512; th=(np.arange(h)+.5)/h*pi; ph=((np.arange(w)+.5)/w-.5)*2*pi; y=np.cos(th)[:,None]*np.ones(w); x=np.sin(th)[:,None]*np.sin(ph); z=-np.sin(th)[:,None]*np.cos(ph); m=np.array(moon)/np.linalg.norm(moon); d=x*m[0]+y*m[1]+z*m[2]
    k=np.clip(y,0,1)[...,None]; c=np.array([.34,.46,.62])*(1-k)**2.2*.50+np.array([.07,.11,.19])*.8; c=np.where(y[...,None]<0,np.array([.10,.12,.13])*.5,c); return (c+np.array([.75,.85,1.0])*(hazy*np.exp((d-1)*9)*.8+np.exp((d-1)*90)*1.2)[...,None]).astype("f4")
def scatter(n,seed,box,keep=None,scale=(.8,1.25),tint=.18):
    r=np.random.default_rng(seed); x=r.uniform(box[0],box[1],n); z=r.uniform(box[2],box[3],n)
    if keep is not None: k=keep(x,z,r); x,z=x[k],z[k]
    n=len(x); t=1+r.normal(0,tint*.5,n)[:,None]+r.normal(0,tint*.25,(n,3)); return x,z,np.stack([r.uniform(0,2*pi,n),r.uniform(*scale,n)],1),np.clip(t,.4,1.7),r
def rows(x,y,z,ys,t,lean=None): return np.concatenate([np.stack([x,y,z],1),ys,t,np.zeros((len(x),2)) if lean is None else lean],1)
def split(R,makers,near,eye):
    """Copies of several shapes, the detailed ones close to the camera."""
    out=[]; d=np.hypot(R[:,0]-eye[0],R[:,2]-eye[2]); i=np.arange(len(R))
    for lod,(mk,a,b) in enumerate(((makers[0],0,near),(makers[1],near,1e9))):
        for j,m in enumerate(mk):
            q=R[(d>=a)&(d<b)&(i%len(mk)==j)]
            if len(q): out.append(m.done(q))
    return out
CL=lambda:([N.clump(i) for i in range(6)],[N.clump(20+i,8,(.09,.17)) for i in range(3)])
TF=lambda **k:([N.tuft(i,**k) for i in range(5)],[N.tuft(30+i,18,**k) for i in range(3)])

def far_trees(seed,n,ring,arc,scale=(.8,1.3),kinds=None,tone=1.0):
    """A ragged line of village trees round the place."""
    r=np.random.default_rng(seed); K=kinds or [N.trunk_tree(3,8.5,17000,4.2,(.09,.17),stem=.20),N.trunk_tree(9,6.0,14000,3.8,(.09,.17),stem=.12),N.trunk_tree(14,3.6,9000,3.0,(.08,.15),stem=.05),N.bamboo(7,20,9.0),N.trunk_tree(21,10.5,17000,4.6,(.09,.17),stem=.26),N.date_palm(4,6.8,30,False,.6)]
    a=r.uniform(*arc,n); d=r.uniform(*ring,n); R=np.stack([d*np.sin(a),0*a-.1,-d*np.cos(a),r.uniform(0,6.3,n),r.uniform(*scale,n),tone+0*a,tone*.96+0*a,tone*1.04+0*a,0*a,0*a],1); return [k.done(R[i::len(K)]) for i,k in enumerate(K) if len(R[i::len(K)])]

def field(q=1.0,pot=True):
    """The road's end: harvested paddy at half past twelve, fog, one torch."""
    H=Hills(3); eye=np.array([-1.05,.72,3.5])
    bund=lambda x,z:x-(-.35+.22*np.sin(z*.35)-.02*z)                       # ail: the raised path he walks on
    prof=lambda d:.24*np.exp(-(np.abs(d)/.46)**3.2)
    def height(x,z):
        d=bund(x,z); y=prof(d)*(1+.25*(H(x,z,.02)-.5))+(H(x,z,.007)-.5)*.10+(H(x,z,.05,1)-.5)*.055+(H(x,z,.22,2)-.5)*.022; d2=z+9.0+.4*np.sin(x*.3); return y+.8*prof(d2)*(np.abs(d)>.3)
    def mask(x,z,y):
        d=np.abs(bund(x,z)); e=np.exp(-(d/.62)**4); path=np.exp(-(d/.17)**4); g=e*(1-.75*path)*.75+.16*H(x,z,.03,1)+.10; low=np.clip((.012-(y))/.05,0,1)*(d>.6); return g*(1-.85*path),np.clip(.30+1.15*low*(H(x,z,.012,0)>.46)-.25*e,0,1),path
    field.ground=height
    er=terrain(height,mask,(eye[0]+.6,eye[2]-2.6),4.2,95,int(950*q))
    r=np.random.default_rng(5); gx,gz=np.meshgrid(np.arange(-16,17,.205),np.arange(-24,9.0,.185)); x=gx.ravel()+r.normal(0,.022,gx.size); z=gz.ravel()+r.normal(0,.022,gx.size); k=(np.abs(bund(x,z))>.60)&(np.abs(z+9+.4*np.sin(x*.3))>.45)&(r.random(len(x))>.06)&(np.hypot(x-eye[0],z-eye[2])>.75); x,z=x[k],z[k]; n=len(x)
    t=np.clip(1+r.normal(0,.13,(n,1))+r.normal(0,.03,(n,3)),.5,1.5); S=rows(x,height(x,z),z,np.stack([r.uniform(0,6.3,n),r.uniform(.75,1.2,n)],1),t,r.normal(0,.10,(n,2)))
    ms=[er]+split(S,CL(),6.5,eye)
    x,z,ys,t,r=scatter(int(15000),7,(-5,4,-16,3.4),lambda x,z,r:(np.abs(bund(x,z))<.66)&(np.abs(bund(x,z))>.15+.10*r.random(len(x)))&(np.hypot(x-eye[0],z-eye[2])>.7),(.5,1.25)); ms+=split(rows(x,height(x,z),z,ys,t,r.normal(0,.12,(len(x),2))),TF(green=("56612f","6f7840","858450","474f2a","9a8e58")),5,eye)
    x,z,ys,t,r=scatter(9000,17,(-2,1.4,-9,3.4),lambda x,z,r:(np.abs(bund(x,z))<.24)&(np.hypot(x-eye[0],z-eye[2])>.6),(.22,.55)); ms+=split(rows(x,height(x,z),z,ys,t,r.normal(0,.12,(len(x),2))),TF(green=("56612f","6f7840","858450","474f2a","9a8e58")),4,eye)
    x,z,ys,t,r=scatter(1500,8,(-12,12,-16,3),lambda x,z,r:(np.abs(bund(x,z))>.6)&(r.random(len(x))<.8),(.35,.8)); ms+=split(rows(x,height(x,z),z,ys,t),TF(),5,eye)
    x,z,ys,t,r=scatter(900,9,(-9,9,-12,3),lambda x,z,r:np.abs(bund(x,z))>.35,(.7,1.2)); L=[N.litter(i) for i in range(4)]; R=rows(x,height(x,z)+.004,z,ys,t); ms+=[l.done(R[i::4]) for i,l in enumerate(L)]
    P=[N.date_palm(1,5.6,54,pot,.45),N.date_palm(2,4.6,46,False,-.5)]
    put=lambda x,z,a,s=1.0:[x,height(np.array(x),np.array(z))-.05,z,a,s,1,1,1,0,0]
    ms+=[P[0].done([put(3.3,-6.2,2.4)]),P[1].done([put(-4.9,-11.5,.6,1.1),put(6.8,-15,1.9,1.05)]),N.straw_stack(1).done([put(-3.9,-6.6,.4,.95)])]
    ms+=far_trees(4,64,(32,52),(-1.0,1.0),tone=.55)
    a=(-.33,float(height(np.array(-.33),np.array(-1.5))),-1.5); a=(float(-.35+.22*np.sin(-1.5*.35)+.03),a[1],-1.5)
    act,s=actor("sajib","walk_scared",42,a,TORCH,Pose(brow=.9,lift=.4,eyes="wide",mouth="flat",prop="torch"),-13,view=30,glow=(.56,.55,.57))
    hand=(a[0]+s.hdn[0]*.17+s.wrn[0],a[1]+s.wrn[1]+s.hdn[1]*.17,a[2]+.02)
    lamps=[Lamp("sun",(-.55,.62,-.62),(0,0,-3),(.050,.075,.130),size=26,haze=.55,blur=2.2),Lamp("spot",hand,(a[0]+6.0,-.55,a[2]-1.3),(52,40,23),cone=13,soft=.9,haze=2.1,blur=1.5,reach=40),Lamp("spot",(hand[0]+.02,hand[1]+.02,hand[2]+.05),(hand[0]+.9,0,hand[2]+.75),(1.5,1.12,.64),cone=62,soft=1.0,haze=.10,blur=3,reach=9)]
    return Place(ms,lamps,[act],tuple(eye),(.42,1.02,-1.5),39,dark_sky(),.9,0,1.0,.105,2.4,0,(.42,.58,.86),.0120,None,.65,5.0,.35,2.45,dict(NIGHTFILM))

TORCH=Light(key=(.85,-.15,.45),key_c=(1.10,.88,.60),amb=(.13,.17,.26),rim=(-.85,.45),rim_c=(.42,.58,.95),rim_k=1.0)
NIGHTFILM=dict(shadow=(-.004,.003,.020),light=(.02,.008,-.02),sat=.92,contrast=1.10,bloom=.55,edge=.50,grain=.006)
def dark_sky(low=(.020,.030,.050),high=(.006,.010,.019)):
    """No moon, no star: only the little light that fog keeps."""
    y=np.clip(np.cos((np.arange(128)+.5)/128*pi),0,1)[:,None,None]; return ((np.array(low)*(1-y)**3+np.array(high)*(1-(1-y)**3))*np.ones((1,256,1))).astype("f4")

def clay(s,P,uv,c,seed,amp=.012,**k):
    """A hand-smoothed clay surface from a grid of points."""
    r=np.random.default_rng(seed); h=cv2.resize(r.normal(0,1,(9,14)).astype("f4"),P.shape[1::-1],interpolation=cv2.INTER_CUBIC); n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9); return s.grid(P+n*(h*amp)[...,None],uv,c,CLAY,**k)
def turned(s,c,prof,col,mat,sides=40,seed=0,amp=0.0,ao=1.0,tr=0.0):
    """A round thing from its outline: radius, height pairs."""
    p=np.array(prof,float); sides=max(sides,64)
    for _ in range(3): p=np.concatenate([p[:1],np.stack([p[:-1]*.75+p[1:]*.25,p[:-1]*.25+p[1:]*.75],1).reshape(-1,2),p[-1:]])  # rounds the corners
    a=np.linspace(0,2*pi,sides,endpoint=False); q=np.random.default_rng(seed); w=1+amp*np.sin(a*2+q.uniform(0,6))+amp*.6*np.sin(a*5+q.uniform(0,6)); G=np.stack(np.broadcast_arrays(p[:,:1]*np.cos(a)*w,p[:,1:],p[:,:1]*np.sin(a)*w),-1)+np.array(c); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(p,axis=0).T))]); return s.grid(G,np.stack(np.broadcast_arrays(a/6.28*p[:,0].max()*6,L[:,None]),-1),col,mat,ao,tr,wrap=True,flip=True)
def flame(seed=1,px=700):
    """Fire as light: a picture with soft tongues."""
    from stickman.cinema.plates import noise
    y,x=np.mgrid[1:0:px*1j,-1:1:px*1j]; a=np.zeros((px,px)); core=a.copy(); n=noise(px,px,seed,2.6); n2=noise(px,px,seed+3,2.0)
    for c,w,h,l in((-.34,.17,.50,-.10),(-.10,.22,.86,.06),(.16,.20,.70,-.05),(.40,.15,.42,.10),(.02,.34,.40,0)):
        v=np.clip(y/h,0,1); m=c+l*np.sin(v*5+c*9)*v+(n-.5)*.42*v; wd=w*np.sqrt(v+.08)*(1-v)**.75*1.7; d=np.clip(1-np.abs(x-m)/np.maximum(wd,1e-3),0,1)*(y>0); a=np.maximum(a,np.clip(d*2.2,0,1)*(1-v**3)); core=np.maximum(core,np.clip(d*1.5-.35,0,1)*(1-v)**.6)
    a=cv2.GaussianBlur(a*(.55+.8*n2).clip(0,1),(0,0),5)*np.clip(y/.05,0,1); c=np.stack([np.ones_like(a),.36+.55*core,.06+.40*core**2],-1); return cv2.resize((np.clip(np.dstack([c*a[...,None],a*.80]),0,1)*255).astype("u1"),(int(px*1.75),px))
def thatch(s,A,B,C,D,seed,n=15000,thick=.16):
    """A straw roof between the ridge A-B and the eave C-D."""
    r=np.random.default_rng(seed); A,B,C,D=(np.array(q,float) for q in(A,B,C,D)); u,v=np.meshgrid(np.linspace(0,1,30),np.linspace(0,1,20)); P=(A+(B-A)*u[...,None])*(1-v[...,None])+(C+(D-C)*u[...,None])*v[...,None]; nn=np.cross(B-A,C-A); nn/=np.linalg.norm(nn); nn*=np.sign(nn[1]); dn=(C-A)/np.linalg.norm(C-A); sd=(B-A)/np.linalg.norm(B-A)
    s.grid(P+nn*thick*.6,np.stack([u*9,v*2],-1),hexc("6d5a34"),STRAW,.8); s.grid(P-nn*.01,np.stack([u*9,v*2],-1),hexc("5a4828"),STRAW,.55,flip=True)
    for k in range(4):   # bundles in rows, the lowest hang over the edge
        m=n//4; u=r.random(m); v0=[.05,.32,.60,.86][k]+r.uniform(-.13,.10,m); q=(A+(B-A)*u[:,None])*(1-v0[:,None])+(C+(D-C)*u[:,None])*v0[:,None]+nn*(r.uniform(.0,1,m)*thick)[:,None]; L=r.uniform(.28,.55,m); d=dn+sd*r.normal(0,.10,(m,1))+nn*r.normal(0,.05,(m,1)); t=q+d*L[:,None]-np.array([0,1,0])*(np.maximum(0,v0+L/np.linalg.norm(C-A)-1)*.35)[:,None]; c=np.array([hexc(x) for x in r.choice(["a68e58","8d7646","b89f66","75623a","9a9276"],m)]); s.blades(q,t,(q+t)/2+nn*.02,r.uniform(.005,.010,m),c*.8,c,STRAW,2,.6,.2)
    return s

def mora(s,c,h,w,seed):
    """A village stool: crossed bamboo strips between rope-bound rims, a woven seat."""
    c=np.array(c,float); f=lambda t:w*(.72+.28*np.abs(2*t-1)**1.7); n=22; t=np.linspace(0,1,9)
    for sg in(-1,1):
        for i in range(n): a=2*pi*i/n+sg*t*1.25; s.tube(c+np.stack([f(t)*np.cos(a),h*(.06+.86*t),f(t)*np.sin(a)],1),.0065,hexc(("a98a52","8f7340","bb9c60")[i%3]),PLAIN,6,.9,.3)
    a=np.linspace(0,2*pi,41)
    for y,r,k,col in((.06,1.0,.013,"6e2f28"),(.13,.97,.010,"b08c4e"),(.50,.735,.010,"6e2f28"),(.84,.97,.010,"b08c4e"),(.93,1.0,.016,"6e2f28"),(.99,.97,.013,"8a3b30")): s.tube(c+np.stack([w*r*np.cos(a),0*a+h*y,w*r*np.sin(a)],1),k,hexc(col),STRAW,8)
    for i in range(9): s.tube(c+np.stack([w*(.98-i*.108)*np.cos(a),0*a+h*(1.0+.012*(i%2)),w*(.98-i*.108)*np.sin(a)],1),.0105,hexc(("c2a264","a3834a")[i%2]),STRAW,6)
    turned(s,c,[(.001,h*.985),(w*.97,h*.985),(w*.98,h*.95)],hexc("7a6236"),STRAW)

def yard(q=1.0,day=False,lit=False):
    """Dadi's clay stove, a winter night years ago."""
    H=Hills(8); eye=np.array([.15,.80,3.75]); st=np.array([.0,0,.15]); g=np.linspace
    height=lambda x,z:(H(x,z,.02)-.5)*.05+(H(x,z,.11,1)-.5)*.018+(H(x,z,.5,2)-.5)*.007-np.clip(np.hypot(x+3,z+4)-7,0,3)*.02
    def mask(x,z,y): d=np.hypot((x-.1)*.8,z-.6); return np.clip((d-2.5)*.30,0,.62)+.12*H(x,z,.05,1)-.08,np.clip(.10+.35*(H(x,z,.03)-.45),0,.4),0*x
    ms=[terrain(height,mask,(0,.8),3.6,70,int(900*q))]; s=Soup(); W=hexc("9a7452")
    # the house: plinth and wall of clay, a plank door, bamboo posts, a straw roof
    X,Y=np.meshgrid(g(-.9,5.2,120),g(.32,2.75,60)); clay(s,np.stack([X,Y,-1.62-.02*(Y-1)+0*X],-1),np.stack([X,Y],-1),W,1)
    Y,Z=np.meshgrid(g(.32,2.75,40),g(-5,-1.62,40),indexing="ij"); clay(s,np.stack([-.9+0*Y,Y,Z],-1),np.stack([Z,Y],-1),W*.95,2,flip=True)
    X,T=np.meshgrid(g(-1.35,5.4,140),g(0,1,26)); e=np.clip(T*2-1,0,1); PY=.34*np.minimum(1,T*2)**.8; PZ=-.72+.07*(1-np.minimum(1,T*2))-.95*e; clay(s,np.stack([X,PY,PZ],-1),np.stack([X,PY+PZ],-1),hexc("a07c58"),3,.014)
    Y,Z=np.meshgrid(g(-.02,.34,8),g(-5,-.72,40),indexing="ij"); clay(s,np.stack([-1.35-.05*(.34-Y),Y,Z],-1),np.stack([Z,Y],-1),hexc("a07c58"),4,.012,flip=True)
    if day:  # the door stands open: a dark room, one leaf folded back
        s.box((2.44,1.22,-1.60),(.84,1.86,.02),(.012,.010,.009),CLAY); [s.box((2.93+.02*i,1.22,-1.52+i*.15),(.03,1.80,.142),hexc(("5d4630","66503a")[i%2]),WOOD) for i in range(3)]
    else:
     for i in range(5): s.box((2.10+i*.168,1.22,-1.575),(.160,1.86,.035),hexc(("5d4630","66503a","543f2b")[i%3]),WOOD,tr=.0)
    for y in(() if day else(.62,1.75)): s.box((2.44,y,-1.545),(.80,.09,.03),hexc("4f3b28"),WOOD)
    for x in(1.98,2.90): s.box((x,1.24,-1.56),(.075,1.84,.09),hexc("4b3725"),WOOD)
    s.box((2.44,2.15,-1.56),(1.0,.08,.09),hexc("4b3725"),WOOD)
    for x in(-1.18,1.32,3.75): t=g(0,1,30); s.tube(np.stack([x+.02*np.sin(t*5),.30+1.95*t,-.90+0*t],1),.040*(1+.12*(np.arange(30)%7==0)),hexc("8f7a48"),PLAIN,12,1,.35)
    s.tube([(-1.5,2.26,-.90),(1.2,2.24,-.90),(5.4,2.27,-.90)],.038,hexc("86703f"),PLAIN,10,1,.35)
    for i in range(13): x=-1.5+i*.55; s.tube([(x,3.3,-2.6),(x,2.32,-.95),(x,2.03,-.42)],.022,hexc("7c683c"),PLAIN,8,1,.3)
    thatch(s,(-1.75,3.75,-3.1),(5.6,3.75,-3.1),(-1.75,2.08,-.36),(5.6,2.08,-.36),1,int(20000*q))
    # the stove: a clay mound with a mouth and two holes, one pot on it
    a=g(0,2*pi,73)[:-1]; y=g(0,1,22); R=.33*(1-.20*y**2.5)[:,None]*(1+.03*np.sin(a*3+1)+.02*np.sin(a*7)); G=np.stack(np.broadcast_arrays(st[0]+R*1.25*np.cos(a),.27*y[:,None],st[2]+R*np.sin(a)),-1); s.grid(G,np.stack(np.broadcast_arrays(a*.5,y[:,None]*.4),-1),hexc("6e4a32"),CLAY,wrap=True,flip=True)
    turned(s,st,[(.40,.262),(.34,.285),(.20,.285),(.165,.27),(.15,.20)],hexc("5a3b28"),CLAY,48,1,.02)
    th=g(0,pi,20); mz=st[2]+.335; ring=lambda r0,z:np.stack([st[0]+r0*np.cos(th)*1.15,r0*np.sin(th)*1.25,np.full(20,z)],1)
    s.add(np.concatenate([[(st[0],.04,mz)],ring(.118,mz)]),(0,0,1),(0,0),(.006,.005,.005) if day else(.16,.022,.004),GLOW,1,1.3,[(0,1+i,2+i) for i in range(19)]); s.tube(ring(.135,mz),.030,hexc("4a2f20"),CLAY,10,1,0,(1,2))
    turned(s,st+[0,.300,0],[(.02,.0),(.12,.01),(.185,.06),(.20,.12),(.175,.185),(.125,.225),(.145,.25),(.150,.258),(.135,.262),(.118,.24),(.12,.20)],hexc("3a322c"),TIN,56,2,.006)
    turned(s,st+[.0,.300,0],[(.145,.262),(.09,.292),(.03,.305),(.022,.33),(.03,.345),(.001,.35)],hexc("4a413a"),TIN,40)
    # wood that burns and wood that waits
    r=np.random.default_rng(3)
    for i in range(5): x=-.09+i*.045; z=mz-.10; e=np.array([x*2.3+r.normal(0,.05),.03,mz+r.uniform(.38,.62)]); s.tube([(x,.06,z),((x+e[0])/2,.05,(z+e[2])/2),e],r.uniform(.013,.022),hexc("7a6048"),BARK,9,1,0,(1,1.5),True,.05,i)
    for i in range(26): k=i//7; x=1.42+(i%7)*.082+k*.03; s.tube([(x,.045+k*.072,-.52+r.normal(0,.03)),(x+r.normal(0,.02),.05+k*.072,-.10),(x+r.normal(0,.02),.045+k*.072,.22+r.normal(0,.05))],r.uniform(.026,.040),hexc(r.choice(["7a6450","65513e","8a745c"])),BARK,10,.9,0,(1,1.5),True,.05,i)
    # pots, a water jar, plates, a straw stool each
    turned(s,(-1.02,.34,-1.12),[(.03,0),(.14,.02),(.205,.12),(.20,.20),(.12,.285),(.085,.315),(.115,.345),(.10,.35),(.075,.32)],hexc("a05c38"),CLAY,48,3,.006); turned(s,(-.52,.34,-1.22),[(.03,0),(.11,.02),(.155,.09),(.15,.15),(.10,.20),(.125,.225),(.11,.23),(.085,.20)],hexc("8a4c2e"),CLAY,44,4,.006)
    turned(s,(-.52,.57,-1.22),[(.03,0),(.09,.015),(.125,.07),(.12,.12),(.08,.16),(.10,.18),(.088,.185),(.07,.16)],hexc("96573a"),CLAY,40,5,.006); turned(s,(-.62,.012,.72),[(.001,.012),(.07,.012),(.10,.045),(.105,.047),(.075,.0)],hexc("8f8f8a"),TIN,40); turned(s,(-.42,.012,.90),[(.001,.010),(.045,.010),(.055,.065),(.058,.066),(.050,.0)],hexc("9a9a94"),TIN,32)
    KD=(-1.03,0,.42); KK=(.98,0,.52)
    mora(s,(KD[0]-.045,0,KD[2]-.13),.232,.185,1); mora(s,(KK[0]+.045,0,KK[2]-.12),.190,.155,2)
    # the lantern on its post
    lx=np.array([1.32,1.52,-.80]); tin=hexc("6e6a62"); turned(s,lx,[(.075,0),(.078,.05),(.05,.065),(.045,.07)],tin,TIN,28); turned(s,lx,[(.040,.075),(.058,.12),(.055,.165),(.036,.205)],(.16,.17,.15) if day and not lit else(2.6,1.50,.50),GLOW,28,tr=1.0); turned(s,lx,[(.045,.205),(.055,.215),(.04,.25),(.02,.275),(.001,.28)],tin,TIN,28); s.tube([lx+[-.075,.05,0],lx+[-.082,.16,0],lx+[-.05,.26,0],lx+[0,.36,0],lx+[.05,.26,0],lx+[.082,.16,0],lx+[.075,.05,0]],.005,tin,TIN,6); s.tube([lx+[0,.36,0],lx+[0,.45,-.03]],.004,tin,TIN,5)
    ms.append(s.done())
    x,z,ys,t,r=scatter(1300,2,(-7,7,-7,2.6),lambda x,z,r:(np.hypot((x-.1)*.8,z-.6)>2.3+r.random(len(x)))&~((x>-1.5)&(z<-.6)),(.4,1.1)); ms+=split(rows(x,height(x,z),z,ys,t),TF(),6,eye)
    x,z,ys,t,r=scatter(130,3,(-2.6,2.6,-.6,2.6),None,(.4,.9)); ms.append(N.litter(3,26).done(rows(x,height(x,z)+.004,z,ys,t)))
    ms+=[N.bamboo(2,34,8.0).done([[-4.6,-.1,-5.6,0,1,.9,.9,.9,0,0],[-7.8,-.1,-7.5,2,1.05,.9,.9,.9,0,0]]),N.banana(1).done([[-2.75,-.05,-2.9,.4,1.05,1,1,1,0,0],[-3.35,-.05,-3.5,2.4,.85,1,1,1,0,0]]),N.banana(4).done([[-2.45,-.05,-3.7,1.3,.95,1,1,1,0,0]])]+far_trees(4,14,(16,26),(-1.3,.3))
    F=lambda k:Light(key=(k,-.42,.55),key_c=(1.12,.80,.50),amb=(.30,.27,.29),rim=(k*1.3,-.05),rim_c=(1.0,.62,.30),rim_k=.8)
    d,_=actor("dadi","sit",62,KD,F(.75),Pose(lids=.15,mouth="o",brow=.25),near=(.42,.68,48),far=(.30,.42,-20),view=40,upright=.5,glow=.80); k,_=actor("kid","sit",120,KK,F(-.75),Pose(eyes="wide",lift=.3,mouth="o"),near=(-.34,.44,-10),far=(-.38,.50,0),view=40,upright=.4,flip=True,glow=.80)
    fire=Sheet(flame(3),(st[0],.02,mz+.012),.155,0,(15,9.5,4.5))
    lamps=[Lamp("sun",(-.75,.55,.10),(0,0,-1),(.26,.36,.58),size=18,haze=1.1,blur=2.5),Lamp("spot",(st[0],.30,mz+.42),(st[0],.62,-1.6),(4.6,2.55,1.15),cone=74,soft=.7,haze=.10,blur=4.5,reach=14),Lamp("spot",(st[0],.10,mz+.05),(st[0],-.10,mz+1.4),(2.8,1.40,.55),cone=66,soft=.9,haze=.06,blur=3.0,reach=9),Lamp("spot",tuple(lx+[0,.10,.10]),(1.0,0,.6),(1.9,1.15,.45),cone=72,soft=.8,haze=.5,blur=3.5,reach=12)]
    return Place(ms,lamps,[d,k,fire],tuple(eye),(.10,.86,-.4),41,night_sky((-.8,.5,-.4),.7),.16,0,1.0,.050,3.0,0,(.42,.52,.70),.050,None,.10,3.6,.5,1.75,dict(shadow=(.004,-.002,.014),light=(.02,.006,-.02),sat=.90,contrast=1.08,bloom=.60,edge=.42,grain=.005))

def turn(v,yaw=0,pitch=0,roll=0):
    """Tips a made thing over: roll about its length, pitch end to end."""
    v=v.copy(); R=lambda a,i,j:[(v.__setitem__((slice(None),[k+i,k+j]),np.stack([v[:,k+i]*cos(a)-v[:,k+j]*sin(a),v[:,k+i]*sin(a)+v[:,k+j]*cos(a)],1))) for k in(0,3)]; R(pitch,0,1); R(roll,1,2); return v
def beel(q=1.0,boat=(-1.75,-.30,-3.3,.42),tip=(-.17,.16),clear=()):
    far_=lambda x,z:np.all([np.hypot(x-c[0],(z-c[1])*1.3)>c[2] for c in clear],0) if clear else np.ones(np.shape(x),bool)
    """Morning at the edge of the water."""
    H=Hills(5); eye=np.array([1.55,1.25,5.0])
    shore=lambda x:.05+.55*np.sin(x*.42+.6)+.25*np.sin(x*1.1)-.10*x
    height=lambda x,z:np.clip((z-shore(x))*.115,-1.2,.42)+(H(x,z,.010)-.5)*.10+(H(x,z,.06,1)-.5)*.022+(H(x,z,.25,2)-.5)*.008+np.where(z<-34,np.clip((-34-z)*.12,0,1.5),0)
    def mask(x,z,y): return np.clip((y-.015)*5.0,-.1,.70)+.18*H(x,z,.04,1),np.clip(.95-(y-.0)*5.2,.18,.80),0*x
    beel.ground=height
    ms=[terrain(height,mask,(.6,1.8),4.4,95,int(950*q)),N.water()]
    r=np.random.default_rng(5); gx,gz=np.meshgrid(np.arange(-11,12,.21),np.arange(-1,6.0,.19)); x=gx.ravel()+r.normal(0,.025,gx.size); z=gz.ravel()+r.normal(0,.025,gx.size); y=height(x,z); k=(y>.15+.05*r.random(len(x)))&(r.random(len(x))>.10)&(np.hypot(x-eye[0],z-eye[2])>.8)&(np.hypot(x-2.15,(z-1.75)*.7)>.45)&far_(x,z); x,z,y=x[k],z[k],y[k]; n=len(x); ms+=split(rows(x,y,z,np.stack([r.uniform(0,6.3,n),r.uniform(.75,1.2,n)],1),np.clip(1+r.normal(0,.13,(n,1))+r.normal(0,.03,(n,3)),.5,1.5),r.normal(0,.12,(n,2))),CL(),6,eye)
    x,z,ys,t,r=scatter(26000,7,(-9,9,-1.2,4.9),lambda x,z,r:(height(x,z)>.004)&(r.random(len(x))<np.clip(H(x,z,.035,1)*2.2-.30,.12,1))&(np.hypot(x-eye[0],z-eye[2])>.9)&far_(x,z),(.5,1.35)); ms+=split(rows(x,height(x,z),z,ys,t,r.normal(0,.12,(len(x),2))),TF(green=("4a5c2a","5f7238","74803f","3f4e24","8d8650")),5,eye)
    reed=[N.tuft(60+i,26,(.55,1.25),.10,("6d7a3c","8a8848","a89656","5c6a34")) for i in range(3)]; x,z,ys,t,r=scatter(420,8,(-12,-1.6,-3.2,1.6),lambda x,z,r:(np.abs(height(x,z)+.04)<.10)&(r.random(len(x))<np.clip(H(x,z,.05,0)*3-1.0,0,1)),(.7,1.1)); R=rows(x,height(x,z),z,ys,t,r.normal(0,.08,(len(x),2))); ms+=[m.done(R[i::3]) for i,m in enumerate(reed) if len(R[i::3])]
    hy=[N.hyacinth(i) for i in range(5)]; x,z,ys,t,r=scatter(5200,9,(-15,16,-20,1.2),lambda x,z,r:(height(x,z)<-.03)&(H(x,z,.017,0)*.7+H(x,z,.07,1)*.3>.515+.03*r.random(len(x)))&(np.hypot((x-boat[0])*.55,z-boat[2])>1.75),(.8,1.35)); R=rows(x,0*x-.005,z,ys,t); ms+=[m.done(R[i::5]) for i,m in enumerate(hy)]
    b,i_,_=N.boat().done(); ms.append((turn(b,0,*tip),i_,inst([[*boat,1,.95,.93,.92,0,0]]))); p=Soup()
    for x,z,h in((-4.4,-4.4,1.15),(-4.75,-4.9,.8),(1.7,-7.5,1.3),(2.3,-7.7,1.0),(2.9,-7.4,1.25)): p.tube([(x,-.5,z),(x+.02,h*.5,z),(x+.06,h,z+.03)],.032,hexc("5f5236"),PLAIN,9,1,.1,cap=True)
    p.tube([(1.75,1.15,-7.48),(2.32,.86,-7.68),(2.95,1.12,-7.38)],.006,hexc("4a4436"),PLAIN,5); ms.append(p.done())
    ms+=far_trees(6,80,(38,58),(-1.0,1.0),(.75,1.2),tone=.42)
    f=(2.15,float(height(np.array(2.15),np.array(1.75))),1.75); L=Light(key=(-.45,.45,.25),key_c=(1.0,.74,.52),amb=(.42,.45,.55),rim=(-.85,.45),rim_c=(1.0,.72,.46),rim_k=1.3)
    a,_=actor("sajib_dawn","walk",30,f,L,Pose(),view=150,back=True,glow=(.72,.78,.88))
    lamps=[Lamp("sun",(-.36,.155,-.92),(0,0,0),(3.0,1.75,.90),size=26,haze=.30,blur=2.4)]
    e=cv2.imread(str(TEX/'sky_dawn.hdr'),-1)[...,::-1].copy(); return Place(ms,lamps,[a],tuple(eye),(.05,.86,-2.0),42,e,.36,.178,1.7,.052,1.7,0,(.62,.68,.80),.30,0.0,.45,4.4,.5,1.0,dict(shadow=(-.004,.0,.016),light=(.02,.004,-.02),sat=1.08,contrast=1.14,bloom=.45,edge=.30,grain=.004))

def bus(s):
    """The back of a long-distance bus of the nineties; it looks towards -z, the back is at z=0."""
    w,B,h=2.36,.62,2.72; body,band,cream=hexc("2f6f63"),hexc("a83a2a"),hexc("d8c79c")
    def slab(y0,y1,col,ins=0.0): x=w/2-ins; s.box((0,(y0+y1)/2,-4.6),(2*x,y1-y0,9.2),col,PLAIN,tr=.45)
    slab(B-.22,1.18,body); slab(1.18,1.36,band,-.004); slab(1.36,2.36,cream); slab(2.36,h,body); s.box((0,h+.03,-4.6),(w-.16,.08,9.0),cream*.8,PLAIN,tr=.3)
    s.box((0,1.86,.006),(1.72,.74,.03),(.34,.20,.085),GLOW,tr=1.0); s.box((0,1.86,.012),(.05,.76,.04),cream*.7,PLAIN,tr=.3)
    for x in(-.90,.90): s.box((x,1.86,.012),(.06,.86,.05),cream*.55,PLAIN,tr=.3)
    for y in(1.46,2.26): s.box((0,y,.012),(1.86,.06,.05),cream*.55,PLAIN,tr=.3)
    s.box((0,B-.12,.06),(w+.06,.17,.14),hexc("9a978c"),TIN); s.box((0,.92,.012),(.62,.17,.02),hexc("d8b23a"),PLAIN,tr=.2); s.box((-.62,.90,.010),(.40,.36,.02),body*.7,PLAIN,tr=.4)
    for sg in(-1,1):
        s.box((sg*.96,.92,.02),(.17,.27,.05),(5.2,.16,.06),GLOW,tr=1.0); s.box((sg*.96,.70,.02),(.17,.11,.05),hexc("b5651d"),PLAIN,tr=.6); s.box((sg*(w/2+.002),1.86,-4.6),(.02,.62,8.6),(.20,.12,.052),GLOW,tr=1.0); [s.box((sg*(w/2+.008),1.86,-.35-k*1.06),(.02,.66,.085),cream*.6,PLAIN,tr=.3) for k in range(9)]
        for z in(-1.9,-7.4): turned_x(s,(sg*(w/2-.16),.46,z),.46,.26)
        s.tube([(sg*.45-.55,.62,.09),(sg*.45-.55+0*sg,2.9,.09)],.018,hexc("9a978c"),TIN,8)
    for i in range(8): s.tube([(-1.0,.74+i*.28,.09),(-.10,.74+i*.28,.09)],.014,hexc("9a978c"),TIN,7)
    r=np.random.default_rng(4)
    for z in np.arange(-8.6,-.1,1.2): s.tube([(-w/2+.1,h+.02,z),(-w/2+.1,h+.34,z),(w/2-.1,h+.34,z),(w/2-.1,h+.02,z)],.016,hexc("8a877c"),TIN,7)
    for x in(-w/2+.1,0,w/2-.1): s.tube([(x,h+.34,-8.8),(x,h+.34,-.1)],.016,hexc("8a877c"),TIN,7)
    for i in range(13): x,z=r.uniform(-.75,.75),r.uniform(-6,-.6); a,b=r.uniform(.26,.42),r.uniform(.18,.30); turned(s,(x,h+.05+.22*(i>8),z),[(.02,0),(a,.03),(a*1.08,b),(a*.8,b*1.8),(.10,b*2.1),(.13,b*2.35),(.02,b*2.4)],hexc(r.choice(["8d7a52","6e5f42","9a8a68","4f5a5e"])),CLAY,28,i,.05)
def turned_x(s,c,r,w):
    a=np.linspace(0,2*pi,41)[:-1]; P=np.array([(r*.45,-w/2),(r*.9,-w/2),(r,-w*.36),(r,w*.36),(r*.9,w/2),(r*.45,w/2)]); s.grid(np.stack(np.broadcast_arrays(c[0]+P[:,1:],c[1]+P[:,:1]*np.sin(a),c[2]+P[:,:1]*np.cos(a)),-1),np.zeros((6,40,2)),(.018,.017,.016),PLAIN,wrap=True)

def road(q=1.0):
    """Half past twelve: the bus goes, the red light sinks into the fog."""
    H=Hills(12); eye=np.array([.95,1.12,4.3]); rw=1.95
    side=lambda x:np.clip((np.abs(x)-rw-.55)/2.6,0,1); height=lambda x,z:-.95*side(x)**1.4-.05*np.clip((np.abs(x)-rw)/.3,0,1)+((H(x,z,.02)-.5)*.10+(H(x,z,.12,1)-.5)*.05)*np.clip((np.abs(x)-rw+.1)/.4,0,1)+(H(x,z,.5,2)-.5)*.012
    mask=lambda x,z,y:(np.clip((np.abs(x)-rw-.10)*1.6,0,.7)+.15*H(x,z,.05,1),np.clip(.42+.5*(H(x,z,.03)-.4),0,.85),0*x)
    ms=[terrain(height,mask,(.5,.8),4.2,95,int(900*q))]; s=Soup()
    # the tar: worn at the edges, patched, wet with fog
    X,Z=np.meshgrid(np.linspace(-1,1,110),np.concatenate([np.linspace(5,-14,420),np.linspace(-14.3,-80,120)])); ed=rw+.14*(H(X*0+np.sign(X)*7,Z,.09,1)-.5)*2+.09*(H(np.sign(X)*3,Z,.5,2)-.5)*2; P=np.stack([X*ed,.040*(1-X**2)+.012-.06*np.abs(X)**24-.012*(np.exp(-((np.abs(X)-.45)/.13)**2)),Z],-1)
    damp=np.exp(-((np.abs(X)-.45)/.16)**2)*.75+.18; dust=np.clip((np.abs(X)-.80)*5.2+(H(X*2,Z,.12,1)-.5)*1.3,0,1); s.grid(P,np.stack([P[...,0],Z],-1),np.stack([0*X,damp,dust],-1),TAR)
    mi=Soup(); r=np.random.default_rng(3)
    for z in np.arange(3.0,-40,-9.0): s.box((2.42,.24,z),(.16,.62,.12),hexc("d9d4c4"),CLAY); s.box((2.42,.50,z),(.17,.12,.13),(.02,.02,.02),PLAIN)
    ms.append(s.done()); b=Soup(); bus(b); bz=-8.2; ms.append(b.done([[-.62,.05,bz,.0,1,1,1,1,0,0]]))
    x,z,ys,t,r=scatter(21000,5,(-7,7.5,-22,4.2),lambda x,z,r:(np.abs(x)>rw+.06+.35*r.random(len(x))**2)&(r.random(len(x))<np.clip((np.abs(x)-rw)*1.6,.2,1))&(np.hypot(x-eye[0],z-eye[2])>.7),(.45,1.35)); ms+=split(rows(x,height(x,z),z,ys,t,r.normal(0,.12,(len(x),2))),TF(green=("56612f","6f7840","858450","474f2a","9a8e58")),5,eye)
    x,z,ys,t,r=scatter(260,9,(-1.9,1.9,-9,4),lambda x,z,r:np.abs(x)>1.2,(.4,.8)); ms.append(N.litter(5,14).done(rows(x,0*x+.035,z,ys,t)))
    T=[N.trunk_tree(5,8.8,15000,3.6,(.07,.13),stem=.34),N.trunk_tree(8,7.8,14000,3.4,(.07,.13),stem=.36)]; R=np.array([[sg*(3.5+.5*np.sin(k*2.3)),-.45,1.2-6.2*k-2.6*(sg>0),k*1.9+sg,1+.15*np.sin(k*3.1),.75,.75,.75,0,0] for k in range(7) for sg in(-1,1) if not(k==0 and sg>0) and not(k in(1,2) and sg<0)]); ms+=[T[0].done(R[::2]),T[1].done(R[1::2])]
    ms+=far_trees(14,30,(34,52),(-1.0,1.0),tone=.5)
    f=(1.18,.05,.55); L=Light(key=(-.35,-.05,.35),key_c=(.70,.26,.20),amb=(.20,.25,.36),rim=(-.9,.15),rim_c=(1.0,.34,.24),rim_k=1.25)
    a,_=actor("sajib","stumble",0,f,L,Pose(),view=150,back=True,glow=(.40,.42,.50)); K=Light(key=(.3,.2,.6),key_c=(.8,.6,.45),amb=(.35,.35,.42),rim=(-.8,.4),rim_c=(1,.8,.6),rim_k=.8)
    h,_=actor("helper","walk",12,(-1.98,.42,bz-.35),K,Pose(mouth="e",brow=.3),near=(.40,1.10,60),px=700,glow=.62,view=40)
    lamps=[Lamp("sun",(-.5,.7,.3),(0,0,-3),(.13,.18,.28),size=26,haze=.6,blur=2.5),Lamp("spot",(-.62,1.0,bz+.10),(-.35,.25,2.5),(6.0,.50,.26),cone=70,soft=.8,haze=.42,blur=3,reach=26),Lamp("spot",(-.62,1.0,bz-9.6),(-.62,.45,-40),(420,340,225),cone=34,soft=.9,haze=2.2,blur=3,reach=60),Lamp("spot",(-.62,2.35,bz+.6),(-.62,1.2,bz-.5),(.55,.42,.26),cone=70,soft=1,haze=0,blur=4,reach=9)]
    return Place(ms,lamps,[a,h],tuple(eye),(.02,1.22,-2.0),40,dark_sky((.040,.058,.092)),.9,0,1.0,.060,3.2,0,(.44,.56,.80),.026,None,.70,4.2,.35,2.1,dict(NIGHTFILM))

def scare(q=1.0):
    """He ran into a man in the dark; the torch shows what it was."""
    H=Hills(21); eye=np.array([-.75,.52,3.0]); height=lambda x,z:(H(x,z,.010)-.5)*.10+(H(x,z,.05,1)-.5)*.05+(H(x,z,.22,2)-.5)*.018; scare.ground=height
    mask=lambda x,z,y:(.25+.35*H(x,z,.03,1),np.clip(.45+.8*(H(x,z,.015)-.45),0,.8),0*x); ms=[terrain(height,mask,(-.2,.6),4.2,95,int(900*q))]
    r=np.random.default_rng(5); gx,gz=np.meshgrid(np.arange(-13,13,.205),np.arange(-20,3.2,.185)); x=gx.ravel()+r.normal(0,.024,gx.size); z=gz.ravel()+r.normal(0,.024,gx.size); k=(r.random(len(x))>.06)&(np.hypot(x-eye[0],z-eye[2])>.7); x,z=x[k],z[k]; n=len(x); ms+=split(rows(x,height(x,z),z,np.stack([r.uniform(0,6.3,n),r.uniform(.8,1.3,n)],1),np.clip(1+r.normal(0,.13,(n,1))+r.normal(0,.03,(n,3)),.5,1.5),r.normal(0,.11,(n,2))),CL(),6,eye)
    x,z,ys,t,r=scatter(9000,8,(-9,9,-13,2.8),lambda x,z,r:(r.random(len(x))<np.clip(H(x,z,.04,1)*2.2-.55,.1,1))&(np.hypot(x-eye[0],z-eye[2])>.7),(.4,1.1)); ms+=split(rows(x,height(x,z),z,ys,t,r.normal(0,.12,(len(x),2))),TF(green=("56612f","6f7840","858450","474f2a","9a8e58")),5,eye)
    x,z,ys,t,r=scatter(700,9,(-7,7,-9,2.8),None,(.7,1.2)); ms.append(N.litter(2).done(rows(x,height(x,z)+.004,z,ys,t)))
    P=N.date_palm(6,5.2,48,False,.5); ms.append(P.done([[3.9,0,-8.5,1.0,1,1,1,1,0,0],[-4.6,0,-10.5,3.0,1.1,1,1,1,0,0]])); ms+=far_trees(24,40,(30,48),(-1.0,1.0),tone=.5)
    y=lambda x,z:float(height(np.array(x),np.array(z))); a=(-1.18,y(-1.18,0.),0.0); b=(.72,y(.72,-.25),-.25)
    act,sk=actor("sajib","stumble",ST,a,TORCH,Pose(brow=1.0,lift=.6,eyes="wide",mouth="teeth",prop="torch"),24,view=30,glow=(.66,.63,.62)); hand=(a[0]+sk.hdn[0]*.17+sk.wrn[0],a[1]+sk.wrn[1]+sk.hdn[1]*.17,.03)
    lit=Light(key=(-.80,-.30,.50),key_c=(1.35,1.12,.76),amb=(.07,.08,.12),rim=(.85,.35),rim_c=(.35,.45,.75),rim_k=.7); sc=Sheet(scarecrow(1700,lit,-.10),b,TALL,FOOT,(.78,.74,.66))
    lamps=[Lamp("sun",(-.55,.62,-.62),(0,0,-3),(.050,.075,.130),size=24,haze=.55,blur=2.2),Lamp("spot",hand,(b[0],b[1]+1.25,b[2]-.05),(38,29,17.5),cone=25,soft=.8,haze=.85,blur=2.0,reach=40),Lamp("spot",(hand[0]+.02,hand[1]+.02,hand[2]+.06),(hand[0]+.8,0,hand[2]+.5),(1.9,1.42,.80),cone=64,soft=1.0,haze=.10,blur=3,reach=9)]
    return Place(ms,lamps,[act,sc],tuple(eye),(-.18,1.02,-.6),44,dark_sky(),.9,0,1.0,.115,2.6,0,(.42,.58,.86),.0105,None,.65,3.2,.35,2.0,dict(NIGHTFILM))
ST=30

PLACES=dict(road=road,scare=scare,field=field,yard=yard,beel=beel)
if __name__=="__main__":
    small="--small" in sys.argv; names=[a for a in sys.argv[1:] if a in PLACES] or list(PLACES); f=Film(960,540,1.35) if small else Film(1920,1080,2.0)
    for n in names:
        t=time.time(); p=PLACES[n](.8 if small else 1.4); t1=time.time(); im=f.shot(p); print(n,"build",round(t1-t,1),"shot",round(time.time()-t1,1)); cv2.imwrite(f"/tmp/{n}.png" if small else str(OUT/f"place-{n}.jpg"),im[...,::-1],[] if small else [cv2.IMWRITE_JPEG_QUALITY,95])
