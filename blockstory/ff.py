"""Draws a block story with FrameForge: fast. Lamps give light but no shadow yet (see README, open work)."""
import numpy as np
from math import *
from frameforge.core.engine import Renderer
from frameforge.core.cinematic import Film,Mesh
from frameforge.core.modeling import *
from blockstory import kit
K=.42 # block people are 5.4 units tall here; FrameForge works in metres
MAT={0:GEN,1:WOOD,2:CLOTH,3:PAINT,5:SKIN,6:GEN,7:GLOW,8:STONE,9:SHINGLE,10:SIDING}
C_=8;ATL=np.zeros((C_*512,C_*512,3),'u1') # room for 64 drawings
_R=None;_M={};_ST={};_who=[None]
def solid(b,h,r,c,cyl,**kw):
    n=4;u=np.linspace(0,1,n)
    if cyl:
        a=u*pi/2;pf=[(1e-4,-h[1])]+[(h[0]-r+r*sin(q),-h[1]+r-r*cos(q)) for q in a]+[(h[0]-r+r*cos(q),h[1]-r+r*sin(q)) for q in a]+[(1e-4,h[1])]
        return b.lathe(pf,c,n=28,**kw)
    d=np.concatenate([u-1,u]);s=np.concatenate([-np.ones(n),np.ones(n)]);k=2*n;i,j=np.meshgrid(np.arange(k-1),np.arange(k-1),indexing='ij');i,j=i.ravel(),j.ravel();q=np.stack([i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1],1);tr=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]])
    A,B=[x.ravel() for x in np.meshgrid(d,d,indexing='ij')];SA,SB=[x.ravel() for x in np.meshgrid(s,s,indexing='ij')]
    for ax in range(3):
        for sg in(-1,1):
            D=np.zeros((k*k,3));O=np.zeros((k*k,3));D[:,ax]=sg;D[:,(ax+1)%3]=A;D[:,(ax+2)%3]=B;O[:,ax]=sg;O[:,(ax+1)%3]=SA;O[:,(ax+2)%3]=SB;D/=np.linalg.norm(D,axis=1)[:,None];b.add(O*(np.array(h)-r)+D*r,D,tr,c,**kw)
def part(b,h,r,c,ro,e,cy,mt,tx,m=None):
    h=np.array(h)*K;r=r*K;kd=GLOW if e>0 else GEN if tx>=0 else MAT[mt];ex=0.
    if e>0:c=np.array(c);ex=min(e,4.)
    solid(b,h,r,tuple(c),cy,kind=kd,rough=ro,extra=ex,m=m)
    if tx>=0:
        q=kit._stack()[1][tx];i,j=tx%C_,tx//C_;ATL[j*512:j*512+512,i*512:i*512+512]=(np.clip(q[...,:3]*q[...,3:]+np.array(c)*(1-q[...,3:]),0,1)**(1/2.2)*255).astype('u1')
        for n,rows in enumerate(b.v[-6:]): # the whole head carries the drawing: no patch, no seam
            x,y=rows[:,0].copy(),rows[:,1].copy();front=n==5
            rows[:,6]=(i+(.5+x/h[0]*.499 if front else .012))/C_;rows[:,7]=(j+(.5-y/h[1]*.499 if front else .012))/C_;rows[:,8]=1.;rows[:,10]=ATLAS;rows[:,11]=0
def scaled(w): m=w.copy();m[:3,3]*=K;return m
def render(s,W,H,spp=0,seed=0):
    global _R
    if _R is None or (_R.W,_R.H)!=(W,H):_R=Renderer(W,H)
    f=Film()
    key=s.place # still things of a place are one mesh
    if key not in _ST:
        b=Build()
        for w,h,r,c,ro,e,cy,mt,tx,st in s.P:
            if st:part(b,h,r,c,ro,e,cy,mt,tx,scaled(w))
        _ST[key]=b.mesh()
    f.draw(_ST[key])
    for w,h,r,c,ro,e,cy,mt,tx,st in s.P:
        if st:continue
        q=(tuple(np.round(h,3)),round(r,3),tuple(np.round(c,3)),ro,round(e,1),cy,mt,tx)
        if q not in _M:b=Build();part(b,h,r,c,ro,e,cy,mt,tx);_M[q]=b.mesh()
        f.draw(_M[q],scaled(w),shadow=e<=0)
    for p,v in s.flames:
        z=s.eye-p;z/=np.linalg.norm(z);x=np.cross((0,1,0),z);x/=np.linalg.norm(x);m=np.eye(4);m[:3,0],m[:3,1],m[:3,2]=x*.62*v**.5,np.cross(z,x)*.62*v**.5,z;m[:3,3]=(p+z*.95)*K
        if 'halo' not in _M:_M['halo']=Build().quad(V(-1,-1,0),V(1,-1,0),V(1,1,0),V(-1,1,0),(1.,.42,.10),nrm=V(0,0,1),kind=HALO,extra=.42).mesh()
        f.draw(_M['halo'],m,shadow=False,glass=True)
    f.atlas=ATL.copy() if _who[0]!=len(_M) else f_at[0];f_at[0]=f.atlas;_who[0]=len(_M)
    k=K*K/pi
    L=[l for l in s.L if np.linalg.norm(l[0])<60]
    f.lamps=[(tuple(p*K),tuple(c*k*(.72)),1.) for p,_,c in sorted(L,key=lambda l:-l[2].max()/np.linalg.norm(l[0]-s.at)**2)[:8]]
    top,hor,gl,gd,fog=[np.array(q) for q in s.sky]
    f.sky=(tuple(hor),tuple(top),tuple(gl*.8),tuple(hor*1.05),tuple((top*.6+hor*.4)*1.0),tuple(hor*.30));f.env=1.;f.clouds=(9e4,9.1e4,0.);f.lamp_spec=1.;f.fog=float(fog)/K
    if s.sun:
        f.sun=unit(V(*s.sun[0]));f.sun_color=tuple(np.array(s.sun[1])*2.6);f.lamps=[l for l in f.lamps]
    else:f.sun=unit(V(.3,.9,.4));f.sun_color=(0,0,0);f.ambient=1.4
    c,r=s.box;f.shadow=(V(*c)*K,r*K)
    e,a=s.eye*K,s.at*K;f.cam=(e,a,2*degrees(atan(s.fov)),s.focus*K);f.aperture=s.ap*.13;f.exp=s.exp
    return np.frombuffer(_R.frame(f),'u1').reshape(H,W,3)[::-1].copy()
f_at=[None]
