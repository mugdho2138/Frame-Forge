"""He Broke Back Into Prison: one flowing camera. film.py PLATES W FPS f0 f1 step OUT.mp4|dir"""
import sys,os; HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE); sys.path[:0]=[HERE+"/film",HERE]
import numpy as np,cv2,ctypes,subprocess,glob; from math import *; from dataclasses import replace,fields
cv2.setNumThreads(1); import path as PT; from path import cam,basis
from cast import figure,sable_svg,art,sable,Pose,solve,UNITS,INK,PAPER,POSES,limb,solid,stroke,part,hand
import climb as CL,walk as WK
L=ctypes.CDLL("./film/warp.so"); p_=lambda a:a.ctypes.data_as(ctypes.c_void_p); F=ctypes.c_float
DIR=sys.argv[1]; W=int(sys.argv[2]); H=W*16//9; FPS=int(sys.argv[3]); NT=int(os.environ.get("NT","1")); WIDE=1.22; END=54.7; CUT=53.9
def S(t,a,b): u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def lerp(a,b,u): return tuple(np.asarray(a,float)*(1-u)+np.asarray(b,float)*u)
def keyed(t,K):  # [(t,value)] smooth between
    if t<=K[0][0]: return K[0][1]
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b: u=S(t,a,b); return lerp(x,y,u) if isinstance(x,tuple) else x+(y-x)*u
    return K[-1][1]
def mix(A,B,u):
    if u<=0: return A
    if u>=1: return B
    d={}
    for f in fields(Pose):
        a,b=getattr(A,f.name),getattr(B,f.name)
        if isinstance(a,str) or isinstance(a,bool): d[f.name]=a if u<.5 else b
        elif isinstance(a,tuple): d[f.name]=(a if u<.5 else b) if len(a)!=len(b) or not len(a) else lerp(a,b,u)
        else: d[f.name]=a+(b-a)*u
    return Pose(**d)
def eff(t,k):   # the way past the car runs slower at its end; the lens brakes over one second
    if k!='B' or t<18.8: return t
    u=min(1,t-18.8); return t-.58*(u**3-u**4/2+max(0,t-19.8))
def fcam(t,k): return cam(eff(t,k),k)
HOLD=[None]
# ── plates
_pl={}
def plate(fn):
    if fn not in _pl:
        c=cv2.imread(f"{DIR}/{fn}.jpg" if os.path.exists(f"{DIR}/{fn}.jpg") else f"{DIR}/{fn}.png")[...,::-1].copy(); base=fn.rstrip("rbw") if fn[-1] in"rbw" else fn; zf=[q for q in(f"{DIR}/{base}_z.png",f"{DIR}/{base}w_z.png") if os.path.exists(q)]
        if zf: d=np.exp2(cv2.imread(zf[0],-1).astype("f4")/4095-6)
        else: d=np.load(f"{DIR}/{base}.npy" if os.path.exists(f"{DIR}/{base}.npy") else f"{DIR}/{base}w.npy")
        if len(_pl)>9: _pl.pop(next(iter(_pl)))
        _pl[fn]=(np.ascontiguousarray(c),np.ascontiguousarray(d.astype("f4")))
    return _pl[fn]
def cv(E,A,l): f,r,u=basis(E,A); ty=18/l; return np.concatenate([E,r,u,f,[ty*9/16,ty]]).astype("f4")
def fade(z,m,wide=.16):
    """How far a picture point lies from the border of the plate it came from: 0 at the border, 1 inside."""
    q=z[::2,::2]; n,c=m[14:],m[:14]; h_,w_=q.shape; sx=((np.arange(w_,dtype="f4")*2+.5)/W*2-1)*n[12]; sy=((1-(np.arange(h_,dtype="f4")*2+.5)/H*2)*n[13])[:,None]
    d=1/np.maximum(q,1e-4); o=n[:3]-c[:3]; at=lambda a:d*(n[9:12]@a+sx*(n[3:6]@a)+sy*(n[6:9]@a))+o@a
    Z=np.maximum(at(c[9:12]),1e-3); e=np.minimum(1-abs(at(c[3:6])/Z/c[12]),1-abs(at(c[6:9])/Z/c[13])); e=np.clip(e/wide,0,1); e=e*e*(3-2*e)
    return cv2.resize(np.where(q>0,e,0).astype("f4"),(W,H),interpolation=cv2.INTER_LINEAR)
def join(O,w):
    """warp.c blend, but each plate fades out towards its own border, so no border shows where the plates are lit differently."""
    (A,ZA,fa,ma),(B,ZB,fb,mb)=O; ga,gb=A[...,3],B[...,3]; va,vb=ga>.5,gb>.5
    x,y=(1-w)*(fa+1e-3),w*(fb+1e-3); q=y/(x+y); far=va&vb&(abs(ZA/np.maximum(ZB,1e-6)-1)>.06); q=np.where(far,q*q/(q*q+(1-q)*(1-q)),q)
    if far.any(): q=np.where(far&(ZB>ZA)&(fade(ZB,ma)<.2),1,np.where(far&(ZA>ZB)&(fade(ZA,mb)<.2),0,q)) # the nearer thing lies outside the other plate
    ka=(1-q)*np.where(va,1,ga*.02+1e-6); kb=q*np.where(vb,1,gb*.02+1e-6); kb=(kb/(ka+kb)).astype("f4")
    return np.ascontiguousarray(A[...,:3]+(B[...,:3]-A[...,:3])*kb[...,None]),np.where(kb<.5,ZA,ZB).astype("f4")
def view(t,k,suf="",pre=None):
    ts=PT.KEYS[k]; pre=pre or k; have=[i for i in range(len(ts)) if (os.path.exists(f"{DIR}/{pre}_{i:02d}{suf}.png") or os.path.exists(f"{DIR}/{pre}_{i:02d}{suf}.jpg"))]; tt=[ts[i] for i in have]
    j=max(0,min(len(tt)-2,int(np.searchsorted(tt,eff(t,k),"right"))-1)); a,b=have[j],have[j+1]; w=min(1,max(0,(eff(t,k)-ts[a])/(ts[b]-ts[a]))); w=w*w*(3-2*w); w=min(1,max(0,w*4 if k=='D' and t>25.3 else (w-.5)*(3 if k in'DF' else 1.4)+.5)); w=min(.975,max(.025,w)) if suf in('','w') else w; _,E,A,l=fcam(t,k); new=cv(E,A,l); O=[]
    for i,ww in((a,1-w),(b,w)):
        if ww<.004: O.append(None); continue
        c,d=plate(f"{pre}_{i:02d}{suf}"); _,e_,a_,l_=cam(ts[i],k); o=np.empty((H,W,4),"f4"); z=np.empty((H,W),"f4"); m=np.concatenate([cv(e_,a_,l_/WIDE),new]).astype("f4"); L.warp(p_(c),p_(d),d.shape[1],d.shape[0],p_(m),W,H,p_(o),p_(z),F(.045),NT); O.append((o,z,fade(z,m) if k=='E' else None,m))
    if O[0] is None: O[0]=O[1]; w=1
    if O[1] is None: O[1]=O[0]; w=0
    if k=='E': u,z=join(O,w)
    else: u=np.empty((H,W,3),"f4"); z=np.empty((H,W),"f4"); L.blend(p_(O[0][0]),p_(O[0][1]),p_(O[1][0]),p_(O[1][1]),W*H,F(w),p_(u),p_(z))
    m=z<=0
    if m.any():
        w0=(~m).astype("f4"); a=u*w0[...,None]; 
        f=cv2.resize(a,(W//8,H//8),interpolation=cv2.INTER_AREA); g=cv2.resize(w0,(W//8,H//8),interpolation=cv2.INTER_AREA)
        for sg in(2,6,16): 
            fb,gb=cv2.GaussianBlur(f,(0,0),sg),cv2.GaussianBlur(g,(0,0),sg); q=(g<.02); f=np.where(q[...,None],fb,f); g=np.where(q,gb,g)
        f=cv2.resize(f/np.maximum(g,1e-3)[...,None],(W,H)); u[m]=f[m]; z[m]=.02
    if k in"DJ": panes(u,z,Cam(t,k))
    return u,z
def panes(u,z,c,wx=.18,wz=1.78,ww=.36,wh=.58,Y=3.3,sky=(43,57,73)):
    """The sky in the cell window (sizes: sets.cell): what looks through the opening and past the bars sees sky, not a pulled edge of the wall."""
    P=[c.pj((x,Y,q)) for x in(wx-ww,wx+ww) for q in(wz,wz+wh)]; x0,x1=max(0,int(min(p[0] for p in P))-2),min(W,int(max(p[0] for p in P))+3); y0,y1=max(0,int(min(p[1] for p in P))-2),min(H,int(max(p[1] for p in P))+3)
    if x0>=x1 or y0>=y1 or min(p[2] for p in P)<.1: return
    X,Q=np.meshgrid(np.arange(x0,x1),np.arange(y0,y1)); d=c.f+((X-W/2)/c.F)[...,None]*c.r-((Q-H/2)/c.F)[...,None]*c.u; at=lambda y:c.E+d*((y-c.E[1])/d[...,1])[...,None]; px=P[0][2]/c.F; e=lambda v:np.clip(v/px+.5,0,1)
    A=1.
    for y in(Y,Y+.3): p=at(y); A=A*e(np.minimum(ww-abs(p[...,0]-wx),wh/2-abs(p[...,2]-wz-wh/2)))
    A=A*e(at(Y-.02)[...,2]-wz); p=at(Y+.12); n=d/np.linalg.norm(d,axis=-1,keepdims=True); s=np.hypot(n[...,0],n[...,1])
    for i in range(5): o=wx-ww+2*ww*(i+.5)/5; A=A*e(abs((o-c.E[0])*n[...,1]-(Y+.12-c.E[1])*n[...,0])/s-.016)
    f,b=at(Y+.10)[...,2]-wz-wh/2,at(Y+.14)[...,2]-wz-wh/2; A=A*e(np.maximum(np.minimum(f,b)-.012,-np.maximum(f,b)-.012))
    r=z[y0:y1,x0:x1]; near=1/((Y-.05-c.E[1])/d[...,1]); A=A*(r<near); v=u[y0:y1,x0:x1]; v[:]=v*(1-A[...,None])+np.array(sky,"f4")*A[...,None]; r[A>.5]=.0025
# ── the drawn people
class Cam:
    def __init__(s,t,k): s.k,s.E,s.A,s.l=fcam(t,k); s.f,s.r,s.u=basis(s.E,s.A); s.F=H/2*s.l/18
    def pj(s,p): d=np.asarray(p,float)-s.E; z=max(d@s.f,1e-3); return W/2+d@s.r/z*s.F,H/2-d@s.u/z*s.F,z
BOX=(-250,-640,500,760)
def shading(inner):
    k=1.0; im=sable.raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{BOX[2]*k:.0f}" height="{BOX[3]*k:.0f}" viewBox="{BOX[0]} {BOX[1]} {BOX[2]} {BOX[3]}">{inner}</svg>'); m=((im[...,3]>.6)&(im[...,:3].max(-1)>.125)).astype("u1"); sil=(im[...,3]>.5).astype("u1")
    hole=((sil==1)&(m==0)).astype("u1"); n,lab,st,_=cv2.connectedComponentsWithStats(hole,connectivity=8)
    small=np.isin(lab,[c for c in range(1,n) if st[c,4]<420]); m[small]=1
    z=art.inflate(m,230).astype("f4"); gx=cv2.Sobel(z,5,1,0,ksize=5)/128; gy=cv2.Sobel(z,5,0,1,ksize=5)/128; nn=np.dstack((-gx,-gy,np.full_like(z,.85))); nn/=np.linalg.norm(nn,axis=2,keepdims=True); Lg=np.array((-.45,-.62,.64)); Lg/=np.linalg.norm(Lg); d=np.clip((nn@Lg)*.62+.40,0,1)[...,None]; d=d*d*(3-2*d); lit=np.array((.50,.53,.62))*(1-d)+np.array((1.05,1.04,1.02))*d; w=cv2.dilate(m,np.ones((3,3),"u1"))[...,None]; return (lit*w+(1-w)).astype("f4")
def draw(U,Z,c,who,P,at,J=None,tint=(1,1,1),s=1.0,shadow=True,over="",facing=None,full=False,near=.0):
    """Person on a card turned to the lens. Returns joints as world points."""
    if who=="sable": inner,Q=sable_svg(P,J)
    else: inner,Q=figure(who,P,J=J)
    inner+=over; at=np.asarray(at,float); d=(HOLD[0] if HOLD[0] is not None else c.E)-at; d[2]=0; d/=np.linalg.norm(d); r=np.cross((0,0,1),d); up=np.array((0,0,1.)); q=s/UNITS
    wp=lambda x,y:at+r*(x*q)-up*(y*q)
    if HOLD[0] is None and (at-c.E)@c.f<.002: return {k:wp(*v) for k,v in Q.items() if np.ndim(v)}
    C4=np.float32([(BOX[0],BOX[1]),(BOX[0]+BOX[2],BOX[1]),(BOX[0]+BOX[2],BOX[1]+BOX[3]),(BOX[0],BOX[1]+BOX[3])]); q4=[c.pj(wp(*v)) for v in C4]; q2=np.float32([v[:2] for v in q4]); iz=1/max(c.pj(wp(0,-330))[2],.004)+near
    if shadow and at[2]>-.05 and at[2]<.15:
        x,y,z=c.pj(at); rx=.44*c.F/z*s; ry=max(2,rx*(c.E[2]-at[2])/z*.8)
        if y-ry<H and rx<W*2:
            w_,h_=int(rx*2)+3,int(ry*2)+3; g=np.zeros((h_,w_,4),"u1"); yy,xx=np.mgrid[0:h_,0:w_]; a=np.clip(1-np.hypot((xx-w_/2)/rx,(yy-h_/2)/ry),0,1); g[...,3]=(a*a*(3-2*a)*165).astype("u1"); L.over(p_(U),p_(Z),W,H,p_(g),w_,h_,int(x-w_/2),int(y-h_/2),F(1/max(z-.62,.05)),p_(np.ones(3,"f4")))
    hold=HOLD[0] is not None
    X0,Y0=max(0,int(q2[:,0].min())),max(0,int(q2[:,1].min())); X1,Y1=min(W,int(q2[:,0].max())+2),min(H,int(q2[:,1].max())+2)
    if hold: X0,Y0,X1,Y1=0,0,W,H
    if X1<=X0 or Y1<=Y0: return {k:wp(*v) for k,v in Q.items() if np.ndim(v)}
    g_=lambda v:np.array((v@c.r,-(v@c.u),v@c.f)); M=np.array([[c.F,0,W/2],[0,c.F,H/2],[0,0,1.]])@np.stack([q*g_(r),-q*g_(up),g_(at-c.E)],1); Mi=np.linalg.inv(M); co=cv2.perspectiveTransform(np.float64([[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]]),Mi)[0]; bx0,by0=np.maximum(co.min(0)-3,(BOX[0],BOX[1])); bx1,by1=np.minimum(co.max(0)+3,(BOX[0]+BOX[2],BOX[1]+BOX[3]))
    if bx1<=bx0 or by1<=by0: return {k:wp(*v) for k,v in Q.items() if np.ndim(v)}
    k=min(q*c.F*(iz if not hold else 1/max(.004,abs((at+np.array((0,0,1.6))-c.E)@c.f)))*1.12,1700/max(bx1-bx0,1)*1.0,2600/max(by1-by0,1)); w_,h_=max(2,int((bx1-bx0)*k)),max(2,int((by1-by0)*k)); im=sable.raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_}" height="{h_}" viewBox="{bx0:.4f} {by0:.4f} {bx1-bx0:.4f} {by1-by0:.4f}">{inner}</svg>')
    sh=shading(inner); m=np.float32([[1/k,0,bx0-BOX[0]],[0,1/k,by0-BOX[1]]]); sh=cv2.warpAffine(sh,m,(w_,h_),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    a=im[...,3:]; rgb=np.clip(im[...,:3]*sh,0,1)*a; pm=np.dstack((rgb,a)).astype("f4"); T=np.array([[k,0,-bx0*k],[0,k,-by0*k],[0,0,1]]); G=np.array([[1,0,-X0],[0,1,-Y0],[0,0,1.]])@M@np.linalg.inv(T); o=cv2.warpPerspective(pm,G,(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR); al=o[...,3:]; o[...,:3]/=np.maximum(al,1e-3); o=np.ascontiguousarray((o*255+.5).clip(0,255).astype("u1")); cut=max(Y0,min(Y1,int(c.pj(at+(0,0,.20))[1]))) if shadow and -.05<at[2]<.15 and not hold else Y1; tn=np.array(tint,"f4")   # what stands lower than the point under him is nearer than he is: the ground must not cut it off
    if cut>Y0: L.over(p_(U),p_(Z),W,H,p_(np.ascontiguousarray(o[:cut-Y0])),X1-X0,cut-Y0,X0,Y0,F(iz),p_(tn))
    if cut<Y1: L.over(p_(U),p_(Z),W,H,p_(np.ascontiguousarray(o[cut-Y0:])),X1-X0,Y1-cut,X0,cut,F(1/max(1/iz-.62,.05)),p_(tn))
    return {k_:wp(*v) for k_,v in Q.items() if np.ndim(v)}
def decal(U,Z,c,pts,img,tint=(1,1,1),bias=1.01):
    """A flat picture in the place. pts: world corners tl,tr,br,bl"""
    q=[c.pj(v) for v in pts]
    if min(v[2] for v in q)<.05: return
    h,w=img.shape[:2]; q2=np.float32([v[:2] for v in q]); X0,Y0=max(0,int(q2[:,0].min())),max(0,int(q2[:,1].min())); X1,Y1=min(W,int(q2[:,0].max())+2),min(H,int(q2[:,1].max())+2)
    if X1<=X0 or Y1<=Y0: return
    M=cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),q2-np.float32((X0,Y0))); sz=max(np.linalg.norm(q2[1]-q2[0]),np.linalg.norm(q2[2]-q2[1])); kk=1
    pm=img.astype("f4").copy(); pm[...,:3]*=pm[...,3:]/255; o=cv2.warpPerspective(pm,M,(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR); o[...,:3]/=np.maximum(o[...,3:]/255,1e-3); o=np.ascontiguousarray(o.clip(0,255).astype("u1")); L.over(p_(U),p_(Z),W,H,p_(o),X1-X0,Y1-Y0,X0,Y0,F(max(1/v[2] for v in q)*bias),p_(np.array(tint,"f4")))
_im={}
def img(fn,mx=None):
    if fn not in _im:
        a=cv2.imread(fn,-1); a=a[...,[2,1,0,3]]; 
        if mx: a=cv2.resize(a,None,fx=mx/a.shape[1],fy=mx/a.shape[1],interpolation=cv2.INTER_AREA)
        _im[fn]=a
    return _im[fn]
def fence(U,Z,c):
    key="link"
    if key not in _im: a=img("tex/link.png",150); _im[key]=np.tile(a,(8,22,1))
    T=_im[key]; x0,x1=-15.,-3.4
    while (np.array((x0,0,2.))-c.E)@c.f<.55 and x0<-4: x0+=.1
    q=[c.pj(v) for v in((x0,0,4.2),(x1,0,4.2),(x1,0,0),(x0,0,0))]; q2=np.float32([v[:2] for v in q]); h=T.shape[0]*4.2/4.4; ox=(x0+15)/.55*150; w=(x1-x0)/.55*150; M=cv2.getPerspectiveTransform(np.float32([(ox,0),(ox+w,0),(ox+w,h),(ox,h)]),q2); pm=T.astype("f4").copy(); pm[...,:3]*=pm[...,3:]/255
    o=cv2.warpPerspective(pm,M,(W*2,H*2)) if 0 else cv2.warpPerspective(pm,M,(W,H)); m=cv2.warpPerspective(np.full((int(h),T.shape[1]),255,"u1"),M,(W,H)); A=np.array([[a[0],a[1],1] for a in q[:3]]); s=np.linalg.solve(A,[1/a[2] for a in q[:3]]); y,x=np.mgrid[0:H,0:W]; iz=(s[0]*x+s[1]*y+s[2]).astype("f4"); d=1/np.maximum(iz,1e-3); k=((m>0)&(iz>Z*1.0)).astype("f4")*np.clip(1.35-d/11,.12,.9); a=(o[...,3]/255*k)[...,None]; tint=np.array((.50,.56,.68)); U[:]=np.clip(U*(1-a)+o[...,:3]*k[...,None]*tint,0,255).astype("u1")
# ── acting
FI=dict(lh="fist",rh="fist")
def blink(t,face,at=()): return "blink" if any(a<t<a+.12 for a in at) else face
def breathe(P,t,a=1): b=.004*a*sin(t*2.1); return replace(P,lw=(P.lw[0],P.lw[1]+b,P.lw[2]),rw=(P.rw[0],P.rw[1]+b,P.rw[2]),lean=(P.lean[0]+.5*a*sin(t*2.1),P.lean[1]))
def vw(c,at,h): d=c.E[:2]-np.asarray(at[:2]); d/=np.linalg.norm(d); r=np.array((-d[1],d[0])); h=np.asarray(h,float); return max(-70,min(70,degrees(atan2(h@r,h@d))))
def jmix(a,b,u): return {k:(a[k]*(1-u)+b[k]*u if k not in("face","moving") else (lerp(a[k],b[k],u) if k=="face" else True)) for k in b if k in a or k=="moving"}
def kerb(y): return .14*S(y,-2.42,-2.22)*(1-S(y,-.30,-.10))   # the pavement along the fence
HH=dict(sable=1.,wife=.955,wife0=.955,inmate=1.,guard=1.03)   # how tall they are drawn
def tall(who,W,q): return {k:(v if k in("face","moving") or k.endswith("hand") else v*q) for k,v in W.items()}
def man(who,P,at,h,w=None,D=None,step=.27,floor=None,**k):
    """The body in the place, in metres. The feet stay where they stand."""
    q=HH[who]; return tall(who,WK.body(P,np.asarray(at,float)/q,h,None if w is None else w/q,None if D is None else D/q,step/q,floor=(lambda y:floor(y*q)/q) if floor else None,**k),q)
def see(c,who,P,at,W): return tall(who,CL.seen(c,at,W,P.view),1/HH[who])
def metres(who,P): q=HH[who]; return replace(P,**{f:tuple(np.asarray(getattr(P,f),float)/q) for f in("hips","lw","rw","lf","rf")})
def seated(U,Z,c,who,P,at,h,edge,top,tint,close=.30,**k):
    """Somebody behind a table: what is above the table top is drawn over it, the rest is hidden by it. edge: a point on the table as far as the hands go."""
    W_=man(who,metres(who,P),at,h,**k); J=see(c,who,P,at,W_); V=U.copy(); U0=U.copy(); draw(U,Z,c,who,P,at,J=J,tint=tint,shadow=False); f=lambda p:1/max((np.asarray(p,float)-c.E)@c.f,.05); nr=1/max(min((W_[q+"wr"]+W_[q+"hand"]*.1-c.E)@c.f for q in"lr")-close,.08)-f((*at[:2],1.))
    if nr<=0: return W_
    draw(V,Z,c,who,P,at,J=J,tint=tint,shadow=False,near=nr); m=np.zeros((H,W),"f4")
    def ink(a_,b_,rad):
        for u in np.linspace(0,1,16):
            p=a_*(1-u)+b_*u
            if p[2]>top+.01:
                x_,y_,z_=c.pj(p)
                if z_>.05: cv2.circle(m,(int(x_),int(y_)),max(2,int(rad*c.F/z_)),1,-1)
    for s in"lr": ink(W_[s+"sh"],W_[s+"el"],.085); ink(W_[s+"el"],W_[s+"wr"],.075); ink(W_[s+"wr"],W_[s+"wr"]+W_[s+"hand"]*.09,.075)
    # what belongs to the arms alone: the same picture with the arms held up differs only there
    B,V0=U0.copy(),U0.copy(); draw(V0,Z*0,c,who,P,at,J=J,tint=tint,shadow=False,near=nr); J2=dict(J)
    for s in"lr":
        for i,n in enumerate(("el","wr")): J2[s+n]=J[s+"sh"]+(0,.22*(i+1),0)
        J2[s+"hand"]=np.array((0,1.,0))
    draw(B,Z*0,c,who,P,at,J=J2,tint=tint,shadow=False,near=nr); n=max(3,int(.075*c.F/max((W_["neck"]-c.E)@c.f,.3)))|1
    d=(np.abs(V0.astype(int)-B).max(2)>14).astype("u1"); d=cv2.morphologyEx(cv2.copyMakeBorder(d,n,n,n,n,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)))[n:-n,n:-n]; m*=d
    if who!="guard" and W_["neck"][2]>top: ink(W_["mid"]*.6+W_["neck"]*.4,W_["neck"],.13)
    m=cv2.GaussianBlur(m,(0,0),1.)[...,None]; U[:]=(V*m+U*(1-m)).astype("u1"); return W_
def talk(t,a,b): return "" if not a<t<b else ("a","e","m","o","e","a","m")[int(t*9)%7]
wind=lambda t:169+6*sin(t*5.3)+3*sin(t*9.1+1)
def stroll(t,c,U,Z,who,a,v,w0,face,tint,step=.33,look=0,nod=0,h=(0,-1),mouth=None,floor=kerb,stop=None,turn=None,**k):
    """Somebody walks from a along h, v metres a second. stop (t0,t1): where the walk ends. turn (from,to,t0,t1): then he turns on the spot."""
    a,h=np.array(a,float),np.array(h,float); h/=np.linalg.norm(h); t0,t1=stop or (0,99); D=None
    if stop: D=round((w0+v*(t1-t0-.3))/(2*step))*2*step; L_=D-w0; m=w0+WK.trap(t,t0,t1,L_,0,.6)
    else: m=w0+v*t; D=40*step
    p=a+h*(m-w0); at=(*p,floor(p[1])); hd=h; tu=None; amp=1
    if stop: amp=1-S(t,t1-.55,t1)
    if turn: g=np.array(turn[0],float); g/=np.linalg.norm(g); u=min(1,max(0,(t-turn[1])/(turn[2]-turn[1]))); tu=(h,g,u); hd=WK.ang(h,g,S(u,0,1))
    v_=vw(c,p,hd); tn=look if np.ndim(look)==0 else np.clip(vw(c,p,np.array(look)-p)-v_*.8,-60,60); P=Pose(view=v_,face=face,head=(float(tn),nod,0),**({"mouth":mouth} if mouth else {}),**k)
    P=breathe(P,t,1-amp); draw(U,Z,c,who,P,at,J=see(c,who,P,at,man(who,P,at,hd,m,D,step,floor=floor,amp=amp,turn=tu)),tint=tint); return p
SHE=lambda t:np.array((1.35,-4.40))+np.array((-.498,.867))*1.22*(t-6.2)      # the way of his wife to the gate
def setA(t,c,U,Z):   # out of the gate, a free man
    stroll(t,c,U,Z,"sable",(.02,-1.05),1.30,.9,blink(t,"normal",(1.05,)),(.86,.90,1.0),h=(-.20,-.98),scarf=wind(t),look=keyed(t,[(.2,16),(1.0,-8),(2.0,0)]),nod=keyed(t,[(.2,-6),(1.2,0)]))
def setG(t,c,U,Z):   # the same way back: over the wire, down into the yard
    q=31.15+(t-2.45); X=PT.FX; O=np.array((X,0,0.)); T=(.88,.93,1.03); sc=keyed(q,[(31.3,80),(31.6,52),(32.2,60),(32.35,175),(32.6,150),(32.9,30)])+5*sin(t*9); ad=lambda W:{k:(v+O if k not in("face","moving") and not k.endswith("hand") else v) for k,v in W.items()}
    W_,h,hp=CL.body(min(q,32.2)); W_=ad(W_); face="determined"; at=(X+hp[0],hp[1],hp[2]-.912); lh="grip"
    if q>32.2:
        d=q-32.2; TL=.378; hz=3.0-3.8*d-4.9*d*d if d<TL else keyed(d,[(TL,.86),(TL+.17,.52),(TL+.26,.53),(TL+.72,.905)]); u=min(1,d/TL); cr=S(d,TL-.02,TL+.17)*(1-S(d,TL+.28,TL+.72)); up=S(d,TL+.30,TL+.75)
        tn=keyed(d,[(0,180),(TL,112),(TL+.25,92),(TL+.80,34)]); a=radians(tn); h=np.array((-sin(a),cos(a))); y=.46+.16*S(d,0,TL+.7); fz=max(.04,hz-.80-.03*sin(pi*u)); base=max(0.,hz-.912) if d<TL else 0.
        air=(-.40,hz+1.10-.80*S(d,0,TL*.55)-base,.16+.10*u); lo=(-.24,.50,.36); rel=(-.193,.852,.03); w=lerp(lerp(air,lo,S(d,TL-.04,TL+.17)),rel,up); w2=(-w[0]*(1-.0*cr),w[1]+.16*cr*(1-up),w[2]-.10*cr)
        P=Pose(view=vw(c,(X,y),h),hips=(0,hz-base,-.12*cr),lean=(6+34*cr-4*up,0),slump=4*(1-up),lw=w,rw=w2,le=(-1,-.4,-.4),re=(1,-.4,-.4),lf=(-.13-.03*cr,fz-base,.02+.10*cr),rf=(.13+.03*cr,fz-base,.02-.10*cr),lk=(-.35,.2,1),rk=(.35,.2,1),ground=False,lh="fist" if d>.12 else "grip",rh="fist" if d>.12 else "grip"); at=(X,y,base); J=solve(P)[0]; N_=CL.place(J,at,h); m=S(d,.0,.14); sh=np.array((0,0,hz-3.0)) if d<TL else np.zeros(3)
        W_={k:(N_[k] if k=="face" or k not in W_ else (W_[k]+(sh if not k.endswith("hand") else 0))*(1-m)+N_[k]*m) for k in N_ if k!="moving"}; W_["face"]=(keyed(d,[(TL,0),(TL+.3,-14),(TL+.8,0)]),-10*cr,0); lh=P.lh
    P=Pose(view=vw(c,at,h),face=face,scarf=sc,lh=lh,rh=lh); J=CL.seen(c,at,W_,P.view); dr=lambda U_,sh=False:draw(U_,Z,c,"sable",P,at,J=J,tint=T,shadow=sh)
    if q<31.42: dr(U); fence(U,Z,c); return
    if q>32.1: fence(U,Z,c); dr(U,q>32.3); return
    V=U.copy(); fence(V,Z,c); dr(V); dr(U); fence(U,Z,c); near=np.zeros((H,W),"f4")
    def ink(a_,b_,ok,rad):
        for u in np.linspace(0,1,14):
            p=a_*(1-u)+b_*u
            if ok or p[2]>4.2: x_,y_,z_=c.pj(p); cv2.circle(near,(int(x_),int(y_)),max(2,int(rad*c.F/z_)),1,-1)
    for s in"lr":
        ours=W_[s+"ankle"][1]>.03
        for a_,b_ in(("hip","knee"),("knee","ankle")): ink(W_[s+a_],W_[s+b_],ours,.11)
        if ours: ink(W_[s+"ankle"],W_[s+"ankle"]+(0,0,-.08),True,.20)
        for a_,b_ in(("sh","el"),("el","wr")): ink(W_[s+a_],W_[s+b_],q>31.7,.11)
        ink(W_[s+"wr"],W_[s+"wr"],True,.11)
    ink(W_["hips"],W_["neck"],q>31.62,.17); ink(W_["neck"],W_["head"],q>31.62,.24)
    near=cv2.GaussianBlur(near,(0,0),1.0)[...,None]; U[:]=(V*near+U*(1-near)).astype("u1")
IH=np.array((.80,-.60)); I0=None
def setI(t,c,U,Z):   # between the parked cars he sees somebody
    P1=np.array(PT.P1); D=1.0; g=SHE(6.2)-P1; g/=np.linalg.norm(g); m=1.64+D; w=1.64+WK.trap(t,4.40,5.55,1.0,0,.55)
    p=P1-IH*(m-w); at=(*p,kerb(p[1])); u=min(1,max(0,(t-5.50)/.55)); h=WK.ang(IH,g,S(u,0,1)); v=vw(c,p,h); see_=vw(c,p,SHE(6.2)-p); tn=S(t,5.22,5.55)*np.clip(see_-v*.8,-60,60)
    P=breathe(Pose(view=v,face=blink(t,"normal" if t<5.42 else "surprised" if t<5.80 else "shocked",(4.95,)),head=(float(tn),0,0),scarf=wind(t)),t,S(t,5.4,5.7)); draw(U,Z,c,"sable",P,at,J=see(c,"sable",P,at,man("sable",P,at,h,w,m,.33,floor=kerb,amp=1-S(t,5.0,5.5),arm=.45,wide=.20,turn=(IH,g,u))),tint=(.88,.91,1.0))
def setW(t,c,U,Z):   # his wife, alive, on her way in
    P1=np.array(PT.P1); w=SHE(t); g=w-P1; P=breathe(Pose(view=vw(c,P1,g),face="shocked",scarf=wind(t)),t); at=(*P1,0.); draw(U,Z,c,"sable",P,at,J=see(c,"sable",P,at,man("sable",P,at,g/np.linalg.norm(g))),tint=(.86,.90,1.0))
    stroll(t-6.2,c,U,Z,"wife",(1.35,-4.40),1.22,1.0,blink(t,"calm",(7.05,)),(.97,.95,.97),step=.30,h=(-.498,.867),mouth="flat")
STR=[((.485,1.022),(.487,1.134),8.15,8.42),((.519,1.018),(.517,1.137),8.72,8.99),((.553,1.023),(.555,1.133),9.29,9.56),((.587,1.019),(.586,1.136),9.86,10.13),((.463,1.042),(.612,1.112),10.36,10.72)]
def clipping():
    if "clip" not in _im:
        from PIL import Image,ImageDraw,ImageFont; f=lambda s:ImageFont.truetype(HERE+"/fonts/Anton-Regular.ttf",s); w,h=1040,1680; g=np.random.default_rng(8); I=Image.new("RGB",(w,h),(214,210,199)); d=ImageDraw.Draw(I)
        d.text((w/2,62),"THE BLACKRIDGE POST",font=f(64),anchor="mm",fill=(38,36,38)); d.line((40,112,w-40,112),fill=(50,48,50),width=5); d.text((w/2,176),"GUILTY OF WIFE'S MURDER",font=f(98),anchor="mm",fill=(28,26,30)); 
        for y in range(1530,1660,26): 
            x=50
            while x<w-60: q=int(g.integers(24,90)); d.line((x,y,min(x+q,w-50),y),fill=(112,108,106),width=8); x+=q+14
        a=np.asarray(I).astype("f4"); n=cv2.GaussianBlur(g.normal(0,1,(h//8,w//8)).astype("f4"),(0,0),4); a*=(1+.035*cv2.resize(n/n.std(),(w,h)))[...,None]; ph=PHOTO(); ph=cv2.resize(ph,(680,1208),interpolation=cv2.INTER_AREA); y0=262+0; x0=(w-680)//2
        a[y0:y0+1208,x0:x0+680]=ph; _im["clip"]=np.dstack((a.clip(0,255),np.full((h,w),255.))).astype("u1")
    return _im["clip"]
def PHOTO(k=1.):
    """The newspaper picture is the first moment of the memory itself."""
    if "ph" not in _im: g=frame(13.0501,plain=True).astype("f4")@np.array((.30,.59,.11)); _im["ph"]=g
    return newsprint(np.repeat(_im["ph"][...,None],3,2),0.)
def newsprint(u,col):
    """grey ink on paper; col 0..1 lets the colours of life back in"""
    g=(u.astype("f4")@np.array((.30,.59,.11)))[...,None]/255; g=np.clip((g-.02)*1.45,0,1)**.80; return (34+g*(214-34)*np.array((1.,.985,.94)))*(1-col)+u*col
JD=lambda t:.80+.24*sin((t-7.95)*2*pi/1.05-1.2)*(1-S(t,10.6,11.2))+.18*S(t,10.8,11.3)   # days and nights go by in the window
def setJ(t,c,U,Z):   # fourteen years on the wall, and what they are for
    lit=JD(t); done=None
    U[:]=np.clip(U*np.array((lit*.99,lit,lit*(1.04-.05*lit)))[None,None],0,255).astype("u1")
    nib=np.array((.60,3.297,1.10)); going=False
    for i,((x0,z0),(x1,z1),a,b) in enumerate(STR):
        A_,B_=np.array((x0,3.2965,z1)),np.array((x1,3.2965,z0))
        if i==4: A_,B_=np.array((x0,3.2965,z0)),np.array((x1,3.2965,z1))
        if t>a:
            u=S(t,a,b); E_=A_*(1-u)+B_*u; n=np.array((-(B_-A_)[2],0,(B_-A_)[0])); n=n/np.linalg.norm(n)*.0034
            if u>.02: decal(U,Z,c,(A_-n,A_+n,E_+n,E_-n),_im.setdefault("chalk",np.dstack((np.random.default_rng(2).normal(214,14,(60,8,1)).repeat(3,2).clip(0,255),np.full((60,8),245.))).astype("u1")),tint=(lit,lit,lit),bias=1.01)
    pts=[(7.9,np.array((.485,3.27,1.15)))]
    for i,((x0,z0),(x1,z1),a,b) in enumerate(STR): p,q=((x0,3.292,z1),(x1,3.292,z0)) if i<4 else ((x0,3.292,z0),(x1,3.292,z1)); pts+=[(a,p),(b,q)]
    nib=np.array(keyed(t,[(a,tuple(p)) for a,p in pts])); lift=sum(S(t,b,b+.1)*(1-S(t,a2-.12,a2)) for (_,_,_,b),(_,_,a2,_) in zip(STR,STR[1:])); rest=S(t,10.85,11.35)
    cx=(.395,.665); decal(U,Z,c,((cx[0],3.297,1.6825),(cx[1],3.297,1.6825),(cx[1],3.297,1.2625),(cx[0],3.297,1.2625)),clipping(),tint=(lit,lit,lit) if t<12.2 else (lit+(1-lit)*S(t,12.2,12.8),)*3,bias=1.012)
    if t<12.45:
        at=np.array((.06,2.86,0.)); h=WK.facing(c.E if t<0 else PT.cam(8.5,"J")[1],at,40); h=h/np.linalg.norm(h); X=np.array((-h[1],h[0],0)); F_=np.array((h[0],h[1],0)); w=nib-at-np.array((.055,.035,-.02))-np.array((0,.05,0))*lift; loc=(float(w@X),float(w[2]),float(w@F_)); rl=(.193,.85,.03)
        P=Pose(view=vw(c,at,h),face=blink(t,"sad",(8.55,10.0)),slump=6,lean=(5-3*rest,0),rw=lerp(loc,rl,rest),re=(.7,-.8,-.1),rh="grip" if rest<.5 else "relax",rd=(.55,.15,.8) if rest<.5 else (0,-1,0),head=(keyed(t,[(7.9,34),(10.7,34),(11.2,30)]),keyed(t,[(7.9,8),(10.7,8),(11.2,-8)]),0),scarf=80)
        draw(U,Z,c,"sable",breathe(P,t,1.3),at,J=see(c,"sable",P,at,man("sable",breathe(P,t,1.3),at,h)),tint=np.array((.98,.93,.82))*lit)
def setB(t,c,U,Z,pr,pb,lit):
    if t<16.3: draw(U,Z,c,"wife0",breathe(Pose(view=-14,face=blink(t,"calm",(14.6,)),mouth="flat" if t<15.2 else "smile",head=(keyed(t,[(13.5,-10),(15,4)]),0,0)),t),(.98,-.15,0),tint=np.array((1.0,.90,.74))*lit*.92)
    if t>17.25:
        T=np.array((.42,.45,.55))*lit+np.array((.75,.10,.10))*pr+np.array((.08,.16,.85))*pb
        draw(U,Z,c,"cop",Pose(view=-34,face=blink(t,"cold",(18.6,)),lw=(-.24,1.22,.24),le=(-1,-.5,-.2),lh="grip"),(1.78,1.40,0),tint=T)
        draw(U,Z,c,"sable",breathe(Pose(view=-20,face=blink(t,"sad",(18.2,19.6)),lw=(-.12,.98,-.16),rw=(.12,.98,-.16),le=(-1,0,-.4),re=(1,0,-.4),head=(6,keyed(t,[(17.5,4),(19,18)]),0),scarf=20+4*sin(t*3)),t),(1.17,.68,0),tint=T)
def torch(U,Z,c,t,k):
    s,_=None,None; n=(0,-60); a,b=solid(limb([(14,-330),(8,-200),(0,-78)],[(0,24),(.5,20),(1,15)],True,.1),"#5b7391"); h0,h1=hand("fist",(0,-74),(0,1),1,1.5); fl=3.2+.0*t
    inner=a+b+h0+h1+f'<circle cx="0" cy="-38" r="25" fill="#23252b" stroke="{INK}" stroke-width="7"/><circle cx="0" cy="-38" r="17" fill="#fffdf4"/>'
    return inner
def setC(t,c,U,Z,lit):
    global figure; at=(-.42+.03*sin(t*2.2),2.10,.115); keep=globals()["figure"]; globals()["figure"]=lambda w,P,J=None:(torch(U,Z,c,t,1),{}); draw(U,Z,c,"x",Pose(),at,tint=np.array((.92,.9,.88))*lit,s=.62,shadow=False); globals()["figure"]=keep
    x,y,z=c.pj((at[0],at[1],at[2]+38*.62/UNITS)); yy,xx=np.mgrid[0:H,0:W].astype("f4"); g=np.exp(-np.hypot(xx-x,yy-y)/(W*.085))*150*lit; U[:]=np.clip(U+g[...,None]*np.array((1,.96,.86)),0,255).astype("u1")
_bt=[None]
def bartex():
    if _bt[0] is None:
        g=np.random.default_rng(4); h,w=900,48; x=np.linspace(-1,1,w); nz=np.sqrt(1-np.clip(x*x,0,.999)); li=.10+.55*np.clip(x*-.62+nz*.55,0,1)+.50*np.clip(x*-.45+nz*.80,0,1)**18+.16*np.clip(x*.95-.25,0,1); n=cv2.GaussianBlur(g.normal(0,1,(h//6,w//6)).astype("f4"),(0,0),2.2); n=cv2.resize(n/n.std(),(w,h),interpolation=cv2.INTER_CUBIC); f=cv2.GaussianBlur(g.normal(0,1,(h,w)).astype("f4"),(0,0),.8); y=np.linspace(0,1,h)[:,None]
        L_=li[None]*(1+.10*n+.05*f)*(1.12-.45*y); rust=np.clip((n-1.25)/.7,0,1)[...,None]; c=L_[...,None]*np.array((168,176,190))*(1-rust)+L_[...,None]*np.array((150,104,78))*rust; _bt[0]=np.dstack((c.clip(0,255),np.full((h,w),255.))).astype("u1")
    return _bt[0]
_bv={}
def bv(i):
    if i not in _bv:
        T=bartex(); g=(1.12-.45*np.linspace(0,1,900))[:,None,None]; f=T[...,:3]/g; f=np.vstack((f,f[::-1])); o=(i*131)%900; f=f[o:o+900]*g; _bv[i]=np.dstack((f.clip(0,255),np.full(f.shape[:2],255.))).astype("u1")
    return _bv[i]
def bars(U,Z,c):
    T=bartex(); y=-.02
    if c.E[1]-y>-.0 and 0: return
    for i in range(23):
        x=-1.2105+i*.115; d=np.array((x,y))-c.E[:2]; n=np.linalg.norm(d); d/=n; s=np.array((-d[1],d[0],0))*.0145
        if (np.array((x,y,1.3))-c.E)@c.f<.06: continue
        s=s if s@c.r>0 else -s; a,b=np.array((x,y,2.75)),np.array((x,y,0.)); q=[c.pj(v) for v in(a-s,a+s,b+s,b-s)]
        if min(v[2] for v in q)<.05:   # keep only the stretch in front of the lens
            k=[z for z in np.linspace(0,2.75,56) if (np.array((x,y,z))-c.E)@c.f>.055]
            if len(k)<2: continue
            a,b=np.array((x,y,max(k))),np.array((x,y,min(k)))
        decal(U,Z,c,(a-s,a+s,b+s,b-s),bv(i),bias=1.0)
    R=np.rot90(T,1)
    xs=np.linspace(-1.3,1.3,260); R3=np.hstack((R,R[:,::-1],R))
    for z in(.10,.95,1.9,2.65):
        ok=[x for x in xs if min((np.array((x,y_,z_))-c.E)@c.f for y_ in(y-.013,y+.013) for z_ in(z,z+.05))>.07]
        if len(ok)<2: continue
        x0,x1=min(ok),max(ok); top=c.E[2]>z+.05; Y0=y-.013; k0,k1=[int((x+1.3)/2.6*(R3.shape[1]-1)) for x in(x0,x1)]; tx=R3[:,k0:max(k1,k0+2)]
        decal(U,Z,c,((x0,Y0,z+.05),(x1,Y0,z+.05),(x1,Y0,z),(x0,Y0,z)),tx,tint=(.9,.9,.92),bias=1.02)
        zz=z+.05 if top else z; q=((x0,y+.013,zz),(x1,y+.013,zz),(x1,Y0,zz),(x0,Y0,zz)) if top else ((x0,Y0,zz),(x1,Y0,zz),(x1,y+.013,zz),(x0,y+.013,zz)); decal(U,Z,c,q,tx,tint=(1.25,1.22,1.12) if top else (.4,.4,.45),bias=1.015)
SITC=dict(hips=(0,.50,-.05),lf=(-.13,.04,.36),rf=(.13,.04,.36),lk=(-.1,.6,1),rk=(.1,.6,1),ground=False)
def setD(t,c,U,Z,lit):
    n=keyed(t,[(23.2,9),(25.0,9),(26.0,2)]); P=Pose(view=30,lean=(9,0),slump=6,lw=(-.12,.585,.30),rw=(.12,.585,.30),le=(-.7,0,-.8),re=(.7,0,-.8),lh="flat",rh="flat",ld=(0,-.35,1),rd=(0,-.35,1),head=(keyed(t,[(24.8,-4),(26,-20)]),n,0),face=blink(t,"sad" if t<25.6 else "determined",(24.4,25.6,27.1)),scarf=80,**SITC); draw(U,Z,c,"sable",breathe(P,t,1.4),(-.46,1.62,.06),tint=np.array((.98,.93,.82))*lit,shadow=False)
def setF(t,c,U,Z):
    T=(.84,.90,1.02); X=PT.FX; O=np.array((X,0,0.)); sc=keyed(t,[(28.0,30),(28.5,8),(29.3,8),(29.75,74),(31.3,80),(31.6,52),(31.9,60),(32.15,-20)])+5*sin(t*9); face="determined" if t>27.98 else "shocked"
    if t<CL.T1:
        w=CL.way(t); y=CL.Y0+w; at=(X,y,kerb(y)); h=(0,1); r=S(t,CL.T0-.02,CL.T0+.30); P=breathe(Pose(view=vw(c,at,h),face=face,scarf=sc,lean=(4*r,0),**FI),t); J=CL.runner(w); Js=dict(solve(P)[0])
        J={k:Js[k]*(1-r)+J[k]*r for k in J}; J["face"]=(0,0,0); W_=CL.place(J,at,h)
    else:
        W_,h,hp=CL.body(t); W_={k:(v+O if k not in("face","moving") and not k.endswith("hand") else v) for k,v in W_.items()}; at=(X+hp[0],hp[1],hp[2]-.912); P=Pose(view=vw(c,at,h),face=face,scarf=sc,lh="grip",rh="grip"); W_["face"]=(0,-6*S(t,29.3,29.7)*(1-S(t,31.2,31.4)),0)
    J=CL.seen(c,at,W_,P.view); dr=lambda U_:draw(U_,Z,c,"sable",P,at,J=J,tint=T,shadow=t<CL.T1)
    if t<31.42: fence(U,Z,c); dr(U); return
    # on the rail: V = he is past the wire, U = he is on our side; near says which of the two each part is
    V=U.copy(); dr(V); fence(V,Z,c); fence(U,Z,c); dr(U); near=np.zeros((H,W),"f4")
    def ink(a_,b_,ok,rad):
        for u in np.linspace(0,1,14):
            p=a_*(1-u)+b_*u
            if ok or p[2]>4.2: x_,y_,z_=c.pj(p); cv2.circle(near,(int(x_),int(y_)),max(2,int(rad*c.F/z_)),1,-1)
    for s in"lr":
        ours=W_[s+"ankle"][1]<.03          # a leg changes side as one piece, when its foot does
        for a_,b_ in(("hip","knee"),("knee","ankle")): ink(W_[s+a_],W_[s+b_],ours,.11)
        if ours: ink(W_[s+"ankle"],W_[s+"ankle"]+(0,0,-.08),True,.20)
        for a_,b_ in(("sh","el"),("el","wr")): ink(W_[s+a_],W_[s+b_],False,.11)
        ink(W_[s+"wr"],W_[s+"wr"],True,.11)
    ink(W_["hips"],W_["neck"],False,.17); ink(W_["neck"],W_["head"],False,.24)
    near=cv2.GaussianBlur(near,(0,0),1.0)[...,None]; U[:]=(U*near+V*(1-near)).astype("u1")
SX=-.75; LIP=[None]; _inm=[None]
def INM():
    if _inm[0] is None:
        x=34.6
        while x<36.4:
            q=Cam(x,"E").pj((SX,.54,1.25)); 
            if q[2]<.08 or q[0]<-.27*(H/2*Cam(x,"E").l/18)/q[2]: break
            x+=1/60
        _inm[0]=x; print("prisoner from",round(x,2))
    return _inm[0]
KZ=1.24      # height of the kiss on the glass
def lipsat(c,P,at,J):
    """where the front of her lips lands on the picture"""
    k=UNITS*HH["wife"]; v=radians(P.view); g=lambda n:np.array((J[n][0]*cos(v)+J[n][2]*sin(v),-J[n][1]))*k; hd,nk=g("head"),g("neck"); tn,nod,ti=J["face"]; look=np.clip(tn+P.view*.8,-55,55); mir=-1 if look<0 else 1; pf=float(np.clip((abs(look)-32)/18,0,1))
    x=sin(radians(look))*38*.46*.86+(1-abs(look)/260)*(1-.10*abs(look)/55)*mir*(23*pf+5); y=sin(radians(nod))*19-3+22; a=radians(degrees(atan2((hd-nk)[0],-(hd-nk)[1]))*.7+ti*.4); q=hd+(x*cos(a)-y*sin(a),x*sin(a)+y*cos(a))
    d=c.E-at; d[2]=0; d/=np.linalg.norm(d); r=np.cross((0,0,1),d); return np.array(c.pj(at+r*(q[0]/UNITS)-np.array((0,0,1.))*(q[1]/UNITS))[:2])
def kissing(c,P,at):
    """She gets up from the stool and leans over the counter until her lips touch the glass."""
    e=np.array((.0,.80)); goal=np.array(c.pj((SX,-.006,KZ))[:2]); f=lambda e:(lambda p:lipsat(c,p,at,see(c,"wife",p,at,man("wife",metres("wife",p),at,(0,1)))))(replace(P,hips=(0,e[1],e[0])))
    for _ in range(4): b=f(e); M=np.stack([(f(e+np.eye(2)[i]*.01)-b)/.01 for i in(0,1)],1); e=e+np.clip(np.linalg.solve(M,goal-b),-.12,.12)
    return replace(P,hips=(0,float(e[1]),float(e[0])))
def wifeE(t,c,U,Z,T):
    if t>52.0: draw(U,Z,c,"wife",breathe(Pose(view=16,face="smug" if t<53.0 else "devious",mouth="smile",head=(8,4,0)),t),(-.35,-2.15,0),tint=T); return
    q=HH["wife"]; a,b=np.array((.85,-2.45)),np.array((SX,-.62)); D=np.linalg.norm(b-a); h0=(b-a)/D; feet=dict(lf=(-.15,.04,0),rf=(.15,.04,0))
    if t<34.25:
        m=WK.trap(t,31.9,34.25,D,0,.5); p=a+h0*m; at=(*p,0.); v=vw(c,p,h0); Ps=Pose(view=v,face="calm",mouth="flat",head=(float(np.clip(vw(c,p,np.array((SX-.25,.0))-p)-v*.8,-50,50)),10,0),**feet); draw(U,Z,c,"wife",Ps,at,J=see(c,"wife",Ps,at,man("wife",Ps,at,h0,m,D,.30,amp=1-S(t,33.7,34.2))),tint=T,shadow=False); return
    at=np.array((*b,0.)); h=WK.ang(h0,(0,1),S(t,34.25,34.6)); v=vw(c,b,h); seat=S(t,34.35,35.15); hand_=dict(lh="flat",rh="flat",ld=(.25,-.12,1),rd=(-.25,-.12,1),le=(-1,-.5,-.3),re=(1,-.5,-.3)); base=dict(view=v,mouth="flat",ground=False,**feet)
    stand=Pose(face="calm",**base,lean=(2,0),hips=(0,.893,0),lw=(-.193,.8515,.019),rw=(.193,.8515,.019),ld=(-.117,-.992,.04),rd=(.117,-.992,.04),le=(-1,-.1,-.6),re=(1,-.1,-.6))
    sit=Pose(face="calm",**base,**hand_,hips=(0,.60,-.08),lean=(5,0),lw=(-.15,.875,.26),rw=(.15,.875,.26))
    P=mix(stand,sit,seat); P=replace(P,lean=(2+3*seat+17*sin(pi*min(1,max(0,(t-34.35)/.8)))**2,0),face=blink(t,"calm",(34.9,36.1)))
    k=S(t,36.40,37.12)*(1-S(t,38.38,39.05)); dn=S(t,38.95,39.28); ph=S(t,39.28,39.8)
    if k>0:
        kp=kissing(c,replace(sit,face="proud",mouth="kiss",lean=(52,0),head=(0,-14,0),lw=(-.19,.885,.34),rw=(.19,.885,.34)),at); f,mo=("proud","kiss") if k>.5 else ("calm","flat") if t<38 else ("smug","smile"); P=replace(mix(sit,kp,k),face=f,mouth=mo)
    elif t>38.4: P=replace(P,face=blink(t,"smug",(41.0,)),mouth="smile")
    if dn>0:
        low=replace(P,rw=(.17,.70,.06),rd=(0,-.6,1),re=(1,.1,-.5)); show=replace(P,lean=(13,0),rw=(.14,1.18+.006*sin(t*2.6),.46),rd=(0,1,.12),re=(.9,-.9,-.1)); P=mix(mix(P,low,dn),show,ph) if ph>0 else mix(P,low,dn)
    W_=seated(U,Z,c,"wife",breathe(P,t,(1-k)*S(t,34.25,34.9)),at,h,(SX,-.05,.84),.835,T,turn=(h0,(0,1),min(1,(t-34.25)/.35)))
    if t>39.2:
        q_=W_["rwr"]+W_["rhand"]*.17*np.array((0,0,1))+(0,.035,0); r=.05*sin(t*1.7)-.06; f=lambda x,z:(q_[0]-(x*cos(r)-z*sin(r)),q_[1],q_[2]+x*sin(r)+z*cos(r)); photo[0]=(f,.076,.099)
    else: photo[0]=None
photo=[None]
def setE(t,c,U,Z):
    T=(.93,.97,.985); 
    # Sable: in through the door, then watching, then over to the desk
    g=[]
    def sable_(P,p,h,**k): at=(*p,0.); g.append((p,"sable",P,see(c,"sable",P,at,man("sable",P,at,h,**k))))
    A0,A1,WIFE,DK=np.array((-2.62,-7.5)),np.array((-1.95,-4.35)),np.array((SX,-.62)),np.array((.93,-.37)); D0,D1=np.array((.95,-3.30)),np.array((2.08,-4.28)); un=lambda v:v/np.linalg.norm(v)
    if t<37:
        D=np.linalg.norm(A1-A0); h0,h1=un(A1-A0),un(WIFE-A1); m=WK.trap(t,31.4,34.0,D,0,.6); p=A0+h0*m; h=WK.ang(h0,h1,S(t,34.0,34.45)); P=Pose(view=vw(c,p,h),face="determined" if t<33.2 else "surprised" if t<33.6 else blink(t,"shocked",(34.8,)),scarf=keyed(t,[(33.4,20),(34.4,16)])+5*sin(t*4)); sable_(breathe(P,t,S(t,34,34.5)),p,h,w=m,D=D,step=.33,amp=1-S(t,33.4,34.0),turn=(h0,h1,min(1,max(0,(t-34.0)/.45))))
    elif t<44.95:
        D=np.linalg.norm(D1-D0); h0,h1=un(WIFE-D0),un(D1-D0); m=WK.trap(t,42.72,44.45,D,.3,.35); p=D0+h1*m; u=min(1,max(0,(t-42.12)/.6)); h=WK.ang(h0,h1,S(u,0,1),1); tu=(h0,h1,u,1)
        if t>44.45: u=min(1,(t-44.45)/.45); h=WK.ang(h1,DK,S(u,0,1)); tu=(h1,DK,u)
        d_=un(c.E[:2]-p); tv=degrees(atan2(h@np.array((-d_[1],d_[0])),h@d_)); v=70. if tv>70 or tv<-90 else tv
        ge=S(t,44.7,45.2); P=Pose(view=v,face=blink(t,"shocked",(40.3,)) if t<42 else "confused" if t<44.9 else "suspicious",scarf=keyed(t,[(42.2,16),(43.1,168)])+5*sin(t*4),lean=(keyed(t,[(44.3,2),(44.9,8)]),0),head=(0,4*S(t,44.4,44.8),0),mouth=talk(t,44.95,46.75),rw=lerp((.202,.905,.02),(.20,1.08+.03*sin(t*5),.32),ge),re=lerp((1,-.1,-.6),(.8,-.8,-.3),ge),rh="flat" if ge>.5 else "relax")
        sable_(breathe(P,t,1-S(t,42.4,42.7)*(1-S(t,44.4,44.7))),p,h,look=WK.facing(c.E,p,v),w=m,D=D,step=.25,amp=S(t,42.72,43.0)*(1-S(t,44.0,44.45)),turn=tu)
    else:
        p=D1 if t<49.2 else np.array((1.88,-4.12)); hb=WK.facing(PT.cam(52.7,"E")[1],p,8); u=min(1,max(0,(t-51.9)/.8)); h=WK.ang(DK,hb,S(u,0,1)); d_=un(c.E[:2]-p); tv=degrees(atan2(h@np.array((-d_[1],d_[0])),h@d_)); v=70. if tv>70 or tv<-90 else tv
        face="suspicious" if t<51.3 else "surprised" if t<52.45 else "shocked"; lean=keyed(t,[(44.3,2),(44.9,8),(46.9,8),(47.6,4),(52,4),(52.6,0)]); ge=S(t,44.7,45.2)*(1-S(t,46.8,47.4)); P=Pose(view=v,face=blink(t,face,(45.6,48.2,50.1)),mouth=talk(t,44.95,46.75),lean=(lean,0),head=(0,4,0),rw=lerp((.202,.905,.02),(.20,1.08+.03*sin(t*5),.32),ge),re=lerp((1,-.1,-.6),(.8,-.8,-.3),ge),rh="flat" if ge>.5 else "relax",scarf=keyed(t,[(51.9,168),(52.7,14)])+5*sin(t*4)); sable_(breathe(P,t),p,h,look=WK.facing(c.E,p,v),turn=(DK,hb,u))
    if t<52.75:   # he sits there from the start: his desk is seen long before he is needed
        p=np.array((3.36,-4.56)); look=S(t,47.4,47.85)*(1-S(t,50.3,50.75)); ty=lambda f,o:.605+.014*max(0,sin(t*f+o))*look
        P=Pose(view=vw(c,p,(-1,.05)),hips=(0,.50,-.05),lf=(-.2,.04,.34),rf=(.2,.04,.34),lk=(-.3,.6,1),rk=(.3,.6,1),ground=False,lean=(13,0),lw=(-.12,ty(17,0),.37),rw=(.12,ty(19,2),.37),le=(-1,-.5,-.2),re=(1,-.5,-.2),ld=(.1,-.25,1),rd=(-.1,-.25,1),face=blink(t,"cold" if look<.5 else "serious",(45.2,49.2)),mouth=talk(t,51.02,52.0),head=(-6*look,4+16*look,0),lh="flat",rh="flat"); g.append((p,"guard",P,None))
    wy=-.62; items=[(np.linalg.norm(np.array((p[0],p[1]))-c.E[:2]),"g",(p,who,P,J)) for p,who,P,J in g]
    if 34.3<t<44:   # their soft shadow on the steel counter
        if "sh" not in _im: g=np.hypot(*np.meshgrid(np.linspace(-1,1,96),np.linspace(-1,1,96))); g=np.clip(1-g,0,1); _im["sh"]=np.dstack((np.zeros((96,96,3)),g*g*(3-2*g)*115)).astype("u1")
        kk=S(t,36.40,37.12)*(1-S(t,38.38,39.05)); y0,y1=-.419,-.24+.20*kk; e=.23
        for a_,b_ in((-.60,.20-0+y1+.24-.2),(.60,.24)): 
            lo,hi=(a_,y1+.06) if a_<0 else (.16,a_); lo=max(lo,-.60); decal(U,Z,c,((SX-e,hi,.838),(SX+e,hi,.838),(SX+e,lo,.838),(SX-e,lo,.838)),_im["sh"],bias=1.02) if min(c.pj((SX-e,lo,.838))[2],c.pj((SX-e,hi,.838))[2])>.1 else None
    items.append((hypot(SX-c.E[0],-.45-c.E[1]) if t<52 else 9,"wife",None))
    if t>INM() and t<44.6: items.append((hypot(SX-c.E[0],.54-c.E[1]),"inmate",None))
    if t>37.15: items.append((hypot(SX-c.E[0],0-c.E[1]),"kiss",None))
    for _,n,a in sorted(items,key=lambda q:-q[0]):
        if n=="g" and a[1]=="guard": seated(U,Z,c,"guard",a[2],np.array((*a[0],.20)),(-1,.05),(2.84,-4.56,.78),.755,T,close=-.04)
        elif n=="g": p,who,P,J=a; draw(U,Z,c,who,P,(p[0],p[1],0),J=J,tint=T)
        elif n=="wife": wifeE(t,c,U,Z,T)
        elif n=="inmate":
            f="tired" if t<35.9 else "surprised" if t<36.7 else "shocked" if t<37.3 else "terrified" if t<40.0 else "crying"; tr=.006*sin(t*31)*S(t,37.3,38); P=breathe(Pose(view=vw(c,(SX,.54),(0,-1)),face=f,lean=(keyed(t,[(35.6,5),(36.6,0),(37.2,-6),(39.6,-6),(40.4,6)]),0),head=(0,keyed(t,[(35.5,16),(36.2,0),(39.9,0),(40.8,14)]),0),lf=(-.15,.04,0),rf=(.15,.04,0),hips=(0,.60,-.08),ground=False,lw=(-.15,.875,keyed(t,[(36.7,.27),(37.3,.20)])),rw=(.15,.875,keyed(t,[(36.7,.27),(37.3,.20)])),lh="flat",rh="flat",ld=(.25,-.12,1),rd=(-.25,-.12,1),le=(-1,-.5,-.3),re=(1,-.5,-.3)),t); seated(U,Z,c,"inmate",P,np.array((SX+tr,.54,0.)),(0,-1),(SX,.05,.84),.835,(.92,.97,.985))
        elif n=="kiss":
            a=S(t,38.40,38.65); z=KZ
            if a>0:
                for fn,w in(("tex/fog.png",.17*(1)),("tex/kiss.png",.068)): i=img(fn).copy(); i[...,3]=(i[...,3]*a*(1-S(t,39.2,40.6)*(fn=="tex/fog.png"))).astype("u1"); decal(U,Z,c,((SX+w,-.004,z+w),(SX-w,-.004,z+w),(SX-w,-.004,z-w),(SX+w,-.004,z-w)) if c.E[1]>0 else ((SX-w,-.004,z+w),(SX+w,-.004,z+w),(SX+w,-.004,z-w),(SX-w,-.004,z-w)),i,bias=1.0)
    if photo[0] and t<44:
        f,w,hh=photo[0]; P4=(f(-w,hh),f(w,hh),f(w,-hh),f(-w,-hh)); i=img("tex/photo.png",520); decal(U,Z,c,P4,i,tint=(.97,.98,.97),bias=1.02)
# ── words on the picture
VO=[(0,2.30,"Just eleven minutes after leaving prison,"),(2.70,4.27,"this man broke back in."),(4.89,6.0,"Because in the parking lot,"),(6.37,7.47,"he saw his wife."),(8.07,10.88,"And he'd just spent fourteen years in prison"),(11.47,12.32,"for killing her."),(13.06,13.58,"You see,"),(13.89,15.04,"fourteen years ago,"),(15.36,17.19,"his wife suddenly disappeared."),(17.86,20.45,"The police found her blood all over his car,"),(20.72,22.53,"and a knife hidden under his bed."),(23.18,24.54,"They never found her body."),(25.16,27.37,"But they had enough to put him behind bars."),(27.93,29.83,"Now, the moment he saw her,"),(30.05,31.77,"he climbed back over the fence,"),(31.99,33.66,"and followed her into the visiting room."),(34.35,36.41,"She sat down across from another prisoner."),(36.99,37.92,"Kissed the glass."),(38.40,40.43,"And showed him a picture of their little girl."),(41.24,42.06,"Confused,"),(42.28,43.60,"he walked over to a guard,"),(43.84,45.92,"and asked what that man was in prison for."),(46.62,48.97,"The guard looked down at his computer, and replied..."),(49.62,50.66,"“He killed his wife.”")]
late=lambda t:t+(.9 if t>38.2 else 0)+(.5 if t>49.3 else 0)
CAP=[]
for a,b,s in VO:
    a,b=late(a),late(b); w=s.split(); g=[]; 
    while w: n=3 if len(w)!=4 else 2; g.append(" ".join(w[:n])); w=w[n:]
    tot=sum(len(x)+2 for x in g); x0=a
    for x in g: d=(b-a)*(len(x)+2)/tot; CAP.append((x0,x0+d,x)); x0+=d
CAP=[(a,min(b+.22,CAP[i+1][0]) if i+1<len(CAP) else b+.3,s) for i,(a,b,s) in enumerate(CAP)]
from PIL import Image,ImageDraw,ImageFont; _cp={}
def caption(U,t):
    for a,b,s in CAP:
        if a<=t<b:
            if s not in _cp:
                f=ImageFont.truetype(HERE+"/fonts/ArchivoBlack-Regular.ttf",int(W*.064)); I=Image.new("RGBA",(W,int(W*.15))); d=ImageDraw.Draw(I); d.text((W/2,W*.075),s,font=f,anchor="mm",fill=(255,255,255,255),stroke_width=int(W*.0085),stroke_fill=(12,12,16,255)); _cp[s]=np.asarray(I).copy()
            i=_cp[s]; k=min(1,(t-a)/.07); y=int(H*.775); A=(i[...,3:]/255.*k).astype("f4"); r=U[y:y+i.shape[0]]; r[:]=(r*(1-A)+i[...,:3]*A).astype("u1"); return
def pillar(U,u):
    """Something dark close to the lens slides past: right to left, and hides the change of place."""
    x1=W*(1.12-2.62*u)+W*1.5; x0=x1-W*1.5; x=np.arange(W,dtype="f4"); e=W*.10; m=np.clip((x-x0)/e+.5,0,1)*np.clip((x1-x)/e+.5,0,1); m=m*m*(3-2*m); v=np.clip((x-x0)/(W*1.5),0,1); col=(10+20*np.exp(-((v-.10)/.07)**2)+10*np.exp(-((v-.93)/.05)**2))[None,:,None]*np.array((.86,.94,1.1)); U[:]=(U*(1-m[None,:,None])+col*m[None,:,None]).astype("u1")
yy_,xx_=np.mgrid[0:H,0:W].astype("f4"); VIG=(1-.30*np.clip((np.hypot((xx_/W-.5)*1.05,(yy_/H-.5)*1.0)-.32)/.45,0,1)**1.6)[...,None]; GR=[np.random.default_rng(i).normal(0,1.9,(H,W,1)).astype("f4") for i in range(4)]
def pulse(t,o): q=(t*1.55+o)%1; return exp(-((q-.12)/.07)**2)+.85*exp(-((q-.32)/.07)**2)
def frame(t,plain=False):
    if t>=CUT: return np.zeros((H,W,3),"u1")
    for k,(a,b,_) in PT.C.items():
        if t<b: break
    c=Cam(t,k); gain=1
    if k=="B":
        pr,pb=0,0
        if t<17.2:
            l=1
            if t>15.9: l=1 if t<16.0 else .25 if t<16.06 else 1 if t<16.24 else .03 if t<16.5 else .9 if t<16.62 else .15 if t<16.7 else .8 if t<16.95 else .8*(1-S(t,16.95,17.05))
            u,Z=view(t,k,"","B0"); u*=l; lit=l
        else:
            on=S(t,17.35,17.8); pr,pb=pulse(t,0)*on,pulse(t,.5)*on; lit=(.72+.22*S(t,18.6,19.3))*on; u,Z=view(t,k,"w"); R_,_=view(t,k,"r"); B_,_=view(t,k,"b"); u=255*(1-(1-u/255*lit)*(1-np.minimum(R_/255*1.15*pr,.98))*(1-np.minimum(B_/255*1.35*pb,.98)))
        gain=1-S(t,20.5,20.72)
    elif k=="C": gain=S(t,20.78,21.2)*(1-S(t,22.72,23.0)); u,Z=view(t,k)
    elif k=="D": gain=S(t,23.08,23.6); u,Z=view(t,k)
    else:
        if k=="W": gain=1-S(t,7.78,7.94)
        if k=="J": gain=S(t,7.96,8.16)
        u,Z=view(t,k)
    U=np.ascontiguousarray(u.clip(0,255).astype("u1"))
    if k in"AGIWJ": dict(A=setA,G=setG,I=setI,W=setW,J=setJ)[k](t,c,U,Z)
    if k=="B": setB(t,c,U,Z,pr,pb,lit)
    if k=="C": setC(t,c,U,Z,1)
    if k=="D":
        setD(t,c,U,Z,1)
        if os.environ.get("DBG"): print("E",t,c.E,c.f)
        if c.E[1]<-.06: bars(U,Z,c)
    if k=="F": setF(t,c,U,Z)
    if k=="E": setE(t,c,U,Z)
    if plain: return U
    if k=="B" and t<13.60: U=newsprint(U,S(t,13.08,13.58)).clip(0,255).astype("u1")
    if gain<1: U=(U*gain).astype("u1")
    for tw,w_ in((2.45,1),(4.65,-1),(27.75,1),(32.15,1)):
        if abs(t-tw)<.24: pillar(U[:,::w_],(t-tw)/.48+.5)
    U=np.ascontiguousarray((U*VIG+GR[int(t*FPS)%4]).clip(0,255).astype("u1")); caption(U,t); return U
if __name__=="__main__":
    f0,f1,st=[int(x) for x in sys.argv[4:7]]; out=sys.argv[7]; import time; T0=time.time()
    if out.endswith(".mp4"):
        p=subprocess.Popen(f"ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS/st} -i - -c:v libx264 -preset {os.environ.get('PRE','veryfast')} -crf {os.environ.get('CRF','16')} -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {out}".split(),stdin=subprocess.PIPE)
        for f in range(f0,f1,st): p.stdin.write(frame(f/FPS).tobytes())
        p.stdin.close(); p.wait()
    else:
        os.makedirs(out,exist_ok=True)
        for f in range(f0,f1,st): cv2.imwrite(f"{out}/{f:05d}.jpg",frame(f/FPS)[...,::-1])
    print("done",f0,f1,"%.2f s/frame"%((time.time()-T0)/max(1,len(range(f0,f1,st)))))
