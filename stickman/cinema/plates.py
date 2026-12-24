"""Painted plates for the sheets: wet field, bare prints, fog. Heights are lit, then laid into perspective."""
import numpy as np, cv2
def noise(h,w,seed,beta=2.0,stretch=1.0):
    r=np.random.default_rng(seed); f=np.hypot(np.fft.fftfreq(h)[:,None]*stretch,np.fft.rfftfreq(w)[None]); f[0,0]=1
    z=np.fft.irfft2((r.normal(size=f.shape)+1j*r.normal(size=f.shape))/f**(beta/2+.5),(h,w)); z=(z-z.mean())/z.std(); return z.astype(np.float32)
def bare(sz,left):
    """Depth of one bare foot, toes up."""
    m=np.zeros((sz*2,sz),np.float32); c=lambda x,y,a,b,t=0:cv2.ellipse(m,(int(x*sz),int(y*sz)),(int(a*sz),int(b*sz)),t,0,360,1,-1,cv2.LINE_AA)
    c(.52,1.60,.165,.215); cv2.fillPoly(m,[np.int32([(.37*sz,1.55*sz),(.31*sz,1.2*sz),(.26*sz,.90*sz),(.74*sz,.80*sz),(.66*sz,1.02*sz),(.56*sz,1.25*sz),(.66*sz,1.55*sz)])],1,cv2.LINE_AA); c(.50,.88,.245,.195,-10)
    for x,y,a in((.70,.47,.092),(.545,.42,.056),(.43,.45,.050),(.325,.515,.046),(.235,.60,.042)): c(x,y,a,a*1.2)
    m=cv2.GaussianBlur(m,(0,0),max(.8,sz*.014)); return m if left else m[:,::-1].copy()
def shoe(sz,left):
    m=np.zeros((sz*2,sz),np.float32); cv2.ellipse(m,(sz//2,int(.62*sz)),(int(.27*sz),int(.45*sz)),0,0,360,1,-1); cv2.ellipse(m,(sz//2,int(1.52*sz)),(int(.20*sz),int(.28*sz)),0,0,360,1,-1)
    for y in range(int(.2*sz),int(1.8*sz),max(4,sz//9)): m[y:y+max(1,sz//26)]*=.45
    return cv2.GaussianBlur(m,(0,0),sz*.02)
def soil(n=2400,seed=3,prints=(),water=.35,stubble=0):
    """Top view. prints: (x, y, size, angle, kind, left, wet). Returns colour 0..1."""
    h=noise(n,n,seed,2.1)*7+noise(n,n,seed+1,1.0)*1.3; h=h.astype(np.float32); mask=np.zeros((n,n),np.float32)
    for x,y,sz,an,kind,left,wet in prints:
        m=(bare if kind=="bare" else shoe)(sz,left); q=np.zeros((n,n),np.float32); M=cv2.getRotationMatrix2D((sz/2,sz),an,1); M[:,2]+=(x-sz/2,y-sz); cv2.warpAffine(m,M,(n,n),q,cv2.INTER_LINEAR)
        ring=np.clip(cv2.GaussianBlur(q,(0,0),sz*.09)-q,0,1); h+=-sz*.085*q+sz*.075*ring; mask=np.maximum(mask,q*wet)
    gx=cv2.Sobel(h,cv2.CV_32F,1,0)/8; gy=cv2.Sobel(h,cv2.CV_32F,0,1)/8; nz=1/np.sqrt(1+gx**2+gy**2)
    d=np.clip((-gx*.45+gy*.35*-1+.62)*nz/.85,0,1.6); t=np.clip(.5+noise(n,n,seed+5,2.4)*.18,0,1)[...,None]
    c=np.array((.27,.20,.145))*t*1.25+np.array((.36,.29,.21))*(1-t); c=c*d[...,None]
    sp=np.clip((-gx*.30-gy*.55+.80)*nz,0,1)**22; pud=np.clip((np.percentile(h,water*18)-h)/3,0,1); w=np.maximum(mask*np.clip((q_:=-(h-cv2.GaussianBlur(h,(0,0),n*.012)))/6,0,1),pud)[...,None]
    c=c+sp[...,None]*np.array((.42,.47,.55))*.5; sky=np.array((.36,.43,.53)); return (c*(1-.8*w)+sky*.8*w).astype(np.float32)
def field(tex,W,H,horizon,near=1.0,fog=(.30,.36,.44),dens=1.5,span=(-.9,1.9)):
    n=tex.shape[0]; S=np.float32([(0,n),(n,n),(n*.0,0),(n,0)]); D=np.float32([(span[0]*W,H*1.02),(span[1]*W,H*1.02),(W*.10,horizon+H*.012),(W*.90,horizon+H*.012)])
    g=cv2.warpPerspective(cv2.resize(tex,(n,n)),cv2.getPerspectiveTransform(S,D),(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
    y=np.arange(H,dtype=np.float32)[:,None]; dist=np.where(y>horizon,(H-horizon)/np.maximum(y-horizon,1),1e3); a=np.exp(-(dist-1)*.10*dens)[...,None]*(y>horizon)[...,None]; return g*a+np.array(fog,np.float32)*(1-a)
def mist(img,seed,k=.35,c=(.62,.69,.78),stretch=.22,lo=0):
    H,W=img.shape[:2]; z=cv2.resize(noise(270,480,seed,2.6,stretch),(W,H),interpolation=cv2.INTER_CUBIC); a=np.clip(.5+z*.28,0,1)*k
    if lo: a*=np.clip(np.arange(H)[:,None]/H*1.6-lo,0,1)
    return img*(1-a[...,None])+np.array(c,np.float32)*a[...,None]
def grade(im,seed=1,vig=.35):
    H,W=im.shape[:2]; y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j]; im=im*(1-vig*np.clip((x**2+y**2)/2,0,1)**1.2)[...,None]; return im+np.random.default_rng(seed).normal(0,.008,(H,W,1))

class Ground:
    """The wet field as a real plane: the camera slides along it, near earth passes faster than far earth.
    ppm: pixels for a metre where the people stand, foot: the picture row of their feet."""
    def __init__(s,W,H,ppm,foot,horizon,tex,span=9.0,fog=(.33,.40,.49),dens=.13,z0=5.0):
        s.W,s.H,s.tex,s.span,s.hor=W,H,tex,span,horizon; s.f=ppm*z0; s.h=(foot-horizon)*z0/s.f; y,x=np.mgrid[0:H,0:W].astype(np.float32); s.z=np.where(y>horizon+1,s.f*s.h/np.maximum(y-horizon,1e-3),1e4).astype(np.float32); s.x=(x-W/2)*s.z/s.f; s.a=(np.exp(-np.maximum(s.z-z0*.6,0)*dens)*(y>horizon+1))[...,None].astype(np.float32); g=np.clip(y/horizon,0,1)[...,None]; s.sky=np.array(fog,np.float32)*(.55+.45*g**1.3); s.n=tex.shape[0]; s.mips=[tex]
        while s.mips[-1].shape[0]>150: s.mips.append(cv2.resize(s.mips[-1],None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
        s.lv=np.clip(np.log2(np.maximum(s.z/s.f*s.n/span,1e-3)*(1+s.z/12)),0,len(s.mips)-1.01)
    def frame(s,cam):
        u=((s.x+cam)/s.span)%1; v=(-s.z/s.span)%1; out=np.zeros((s.H,s.W,3),np.float32)
        for i,m in enumerate(s.mips):
            w=np.clip(1-np.abs(s.lv-i),0,1)
            if w.max()>0: n=m.shape[0]; out+=cv2.remap(m,(u*n).astype(np.float32),(v*n).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)*w[...,None].astype(np.float32)
        return out*s.a+s.sky*(1-s.a)
