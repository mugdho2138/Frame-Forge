"""He Broke Back Into Prison: one flowing camera. film.py PLATES W FPS f0 f1 step OUT.mp4|dir"""
import sys,os; HERE=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(HERE); sys.path[:0]=[HERE+"/film",HERE]
import numpy as np,cv2,ctypes,subprocess,glob; from math import *; from dataclasses import replace,fields
cv2.setNumThreads(1); import path as PT; from path import cam,basis
from cast import figure,sable_svg,art,sable,Pose,solve,UNITS,INK,PAPER,POSES,limb,solid,stroke,part,hand
import gait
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
eff=lambda t,k:19.3+(t-19.3)*.42 if k=='B' and t>19.3 else t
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
def view(t,k,suf="",pre=None):
    ts=PT.KEYS[k]; pre=pre or k; have=[i for i in range(len(ts)) if (os.path.exists(f"{DIR}/{pre}_{i:02d}{suf}.png") or os.path.exists(f"{DIR}/{pre}_{i:02d}{suf}.jpg"))]; tt=[ts[i] for i in have]
    j=max(0,min(len(tt)-2,int(np.searchsorted(tt,eff(t,k),"right"))-1)); a,b=have[j],have[j+1]; w=min(1,max(0,(eff(t,k)-ts[a])/(ts[b]-ts[a]))); w=w*w*(3-2*w); w=min(1,max(0,w*4 if k=='D' and t>25.3 else (w-.5)*(3 if k in'DF' else 1.4)+.5)); w=min(.975,max(.025,w)) if suf in('','w') else w; _,E,A,l=fcam(t,k); new=cv(E,A,l); O=[]
    for i,ww in((a,1-w),(b,w)):
        if ww<.004: O.append(None); continue
        c,d=plate(f"{pre}_{i:02d}{suf}"); _,e_,a_,l_=cam(ts[i],k); o=np.empty((H,W,4),"f4"); z=np.empty((H,W),"f4"); m=np.concatenate([cv(e_,a_,l_/WIDE),new]).astype("f4"); L.warp(p_(c),p_(d),d.shape[1],d.shape[0],p_(m),W,H,p_(o),p_(z),F(.045),NT); O.append((o,z))
    if O[0] is None: O[0]=O[1]; w=1
    if O[1] is None: O[1]=O[0]; w=0
    u=np.empty((H,W,3),"f4"); z=np.empty((H,W),"f4"); L.blend(p_(O[0][0]),p_(O[0][1]),p_(O[1][0]),p_(O[1][1]),W*H,F(w),p_(u),p_(z)); m=z<=0
    if m.any():
        w0=(~m).astype("f4"); a=u*w0[...,None]; 
        f=cv2.resize(a,(W//8,H//8),interpolation=cv2.INTER_AREA); g=cv2.resize(w0,(W//8,H//8),interpolation=cv2.INTER_AREA)
        for sg in(2,6,16): 
            fb,gb=cv2.GaussianBlur(f,(0,0),sg),cv2.GaussianBlur(g,(0,0),sg); q=(g<.02); f=np.where(q[...,None],fb,f); g=np.where(q,gb,g)
        f=cv2.resize(f/np.maximum(g,1e-3)[...,None],(W,H)); u[m]=f[m]; z[m]=.02
    return u,z
# ── the drawn people
class Cam:
    def __init__(s,t,k): s.k,s.E,s.A,s.l=fcam(t,k); s.f,s.r,s.u=basis(s.E,s.A); s.F=H/2*s.l/18
    def pj(s,p): d=np.asarray(p,float)-s.E; z=max(d@s.f,1e-3); return W/2+d@s.r/z*s.F,H/2-d@s.u/z*s.F,z
BOX=(-250,-640,500,670)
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
            w_,h_=int(rx*2)+3,int(ry*2)+3; g=np.zeros((h_,w_,4),"u1"); yy,xx=np.mgrid[0:h_,0:w_]; a=np.clip(1-np.hypot((xx-w_/2)/rx,(yy-h_/2)/ry),0,1); g[...,3]=(a*a*(3-2*a)*165).astype("u1"); L.over(p_(U),p_(Z),W,H,p_(g),w_,h_,int(x-w_/2),int(y-h_/2),F(1/z*1.03),p_(np.ones(3,"f4")))
    hold=HOLD[0] is not None
    X0,Y0=max(0,int(q2[:,0].min())),max(0,int(q2[:,1].min())); X1,Y1=min(W,int(q2[:,0].max())+2),min(H,int(q2[:,1].max())+2)
    if hold: X0,Y0,X1,Y1=0,0,W,H
    if X1<=X0 or Y1<=Y0: return {k:wp(*v) for k,v in Q.items() if np.ndim(v)}
    g_=lambda v:np.array((v@c.r,-(v@c.u),v@c.f)); M=np.array([[c.F,0,W/2],[0,c.F,H/2],[0,0,1.]])@np.stack([q*g_(r),-q*g_(up),g_(at-c.E)],1); Mi=np.linalg.inv(M); co=cv2.perspectiveTransform(np.float64([[(X0,Y0),(X1,Y0),(X1,Y1),(X0,Y1)]]),Mi)[0]; bx0,by0=np.maximum(co.min(0)-3,(BOX[0],BOX[1])); bx1,by1=np.minimum(co.max(0)+3,(BOX[0]+BOX[2],BOX[1]+BOX[3]))
    if bx1<=bx0 or by1<=by0: return {k:wp(*v) for k,v in Q.items() if np.ndim(v)}
    k=min(q*c.F*(iz if not hold else 1/max(.004,abs((at+np.array((0,0,1.6))-c.E)@c.f)))*1.12,1700/max(bx1-bx0,1)*1.0,2600/max(by1-by0,1)); w_,h_=max(2,int((bx1-bx0)*k)),max(2,int((by1-by0)*k)); im=sable.raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w_}" height="{h_}" viewBox="{bx0:.4f} {by0:.4f} {bx1-bx0:.4f} {by1-by0:.4f}">{inner}</svg>')
    sh=shading(inner); m=np.float32([[1/k,0,bx0-BOX[0]],[0,1/k,by0-BOX[1]]]); sh=cv2.warpAffine(sh,m,(w_,h_),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    a=im[...,3:]; rgb=np.clip(im[...,:3]*sh,0,1)*a; pm=np.dstack((rgb,a)).astype("f4"); T=np.array([[k,0,-bx0*k],[0,k,-by0*k],[0,0,1]]); G=np.array([[1,0,-X0],[0,1,-Y0],[0,0,1.]])@M@np.linalg.inv(T); o=cv2.warpPerspective(pm,G,(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR); al=o[...,3:]; o[...,:3]/=np.maximum(al,1e-3); o=np.ascontiguousarray((o*255+.5).clip(0,255).astype("u1")); L.over(p_(U),p_(Z),W,H,p_(o),X1-X0,Y1-Y0,X0,Y0,F(iz),p_(np.array(tint,"f4"))); return {k_:wp(*v) for k_,v in Q.items() if np.ndim(v)}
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
def going(P,c,at,way,step=.27,amp=1.0): return gait.walk(P,way,step,pitch=min(.45,c.E[2]/max(.5,np.linalg.norm(c.E[:2]-np.asarray(at[:2],float)))),amp=amp)
def talk(t,a,b): return "" if not a<t<b else ("a","e","m","o","e","a","m")[int(t*9)%7]
wind=lambda t:169+6*sin(t*5.3)+3*sin(t*9.1+1)
def setA(t,c,U,Z):
    t=min(t,12.3)
    T=(.86,.90,1.0); P1=np.array(PT.P1); d=np.array((-.35,-.936)); v0=1.02; T1=4.55   # he comes straight at us and stops
    left=v0*(T1-t) if t<T1-.45 else v0*.45*.5*(1-min(1,(t-T1+.45)/.9))**2*2 if t<T1+.45 else 0.; pos=P1-d*left; amp=1-S(t,T1-.35,T1+.40)
    a,b=np.array((.95,-4.3)),np.array((-1.25,.1)); h=(b-a)/np.linalg.norm(b-a); m=1.32*(t-6.15); w=a+h*m
    if 5.0<t:
        Pw=Pose(view=vw(c,w,h),face="calm",mouth="flat",head=(keyed(t,[(6.4,48),(7.7,44),(8.5,0)]),0,0)); J=going(Pw,c,w,m+9,.25); draw(U,Z,c,"wife",Pw,(*w,kerb(w[1])),J=J,tint=(.95,.93,.95))
    vd=vw(c,pos,d); v=vd if t<T1 else keyed(t,[(T1,vd),(5.4,8),(6.15,46),(8.3,46),(9.4,10),(13,6)]); face="calm" if t<6.6 else "surprised" if t<6.75 else "shocked"
    face=blink(t,face,(1.9,5.1)); head=(keyed(t,[(5.3,0),(6.1,8),(8.4,6),(9.4,0)]),0,0)
    Ps=breathe(Pose(view=v,face=face,scarf=wind(t),head=head),t); J=going(Ps,c,pos,8-left,.27,amp) if amp>0 else dict(solve(Ps)[0]); J["face"]=head
    draw(U,Z,c,"sable",Ps,(*pos,kerb(pos[1])),J=J,tint=T)
def setB(t,c,U,Z,pr,pb,lit):
    if t<16.3: draw(U,Z,c,"wife",breathe(Pose(view=-14,face=blink(t,"calm",(14.6,)),mouth="flat" if t<15.2 else "smile",head=(keyed(t,[(13.5,-10),(15,4)]),0,0)),t),(.98,-.15,0),tint=np.array((1.0,.90,.74))*lit*.92)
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
    for z in(.10,.95,1.9,2.65):
        for i in range(10):
            x0,x1=-1.3+i*.26,-1.3+(i+1)*.26
            if min((np.array((x_,y,z))-c.E)@c.f for x_ in(x0,x1))<.06: continue
            top=c.E[2]>z+.05; Y0=y-.013
            decal(U,Z,c,((x0,Y0,z+.05),(x1,Y0,z+.05),(x1,Y0,z),(x0,Y0,z)),R[:, (i*83)%600:(i*83)%600+300],tint=(.9,.9,.92),bias=1.02)
            zz=z+.05 if top else z; q=((x0,y+.013,zz),(x1,y+.013,zz),(x1,Y0,zz),(x0,Y0,zz)) if top else ((x0,Y0,zz),(x1,Y0,zz),(x1,y+.013,zz),(x0,y+.013,zz)); decal(U,Z,c,q,R[:, (i*57)%600:(i*57)%600+300],tint=(1.25,1.22,1.12) if top else (.4,.4,.45),bias=1.015)
SITC=dict(hips=(0,.50,-.05),lf=(-.13,.04,.36),rf=(.13,.04,.36),lk=(-.1,.6,1),rk=(.1,.6,1),ground=False)
def setD(t,c,U,Z,lit):
    n=keyed(t,[(23.2,20),(25.0,20),(26.0,4)]); P=Pose(view=30,lean=(9,0),slump=6,lw=(-.12,.585,.30),rw=(.12,.585,.30),le=(-.7,0,-.8),re=(.7,0,-.8),lh="flat",rh="flat",ld=(0,-.35,1),rd=(0,-.35,1),head=(keyed(t,[(24.8,-4),(26,-20)]),n,0),face=blink(t,"tired" if t<25.6 else "cold",(24.4,25.6,27.1)),scarf=80,**SITC); draw(U,Z,c,"sable",breathe(P,t,1.4),(-.46,1.62,.06),tint=np.array((.98,.93,.82))*lit,shadow=False)
def stair(h,s,ph): q=h/s+ph; n=floor(q); f=q-n; return (n+S(f,.45,1.0)-ph)*s
def setF(t,c,U,Z):
    T=(.84,.90,1.02); X=PT.FX; y0=-3.25; t0,t1=28.05,29.72; L_=abs(y0)-.40
    if t<t1:
        q=min(1,max(0,(t-t0)/(t1-t0))); u=(q*q/.5 if q<.25 else (q-.125)) if 0 else q+.16*sin(2*pi*q)*-.5; y=y0+L_*u; amp=S(t,t0,t0+.35)*(1-S(t,t1-.30,t1)); v=vw(c,(X,y),(0,1))
        P=breathe(Pose(view=v,face="determined" if t>27.98 else "shocked",scarf=8+6*sin(t*9),lean=(3*amp,0),**FI),t); J=going(P,c,(X,y),y-y0,.33,amp) if amp>0 else dict(solve(P)[0]); r=S(t,t1-.22,t1)
        if r>0: J=jmix(J,climbJ(.14)[1],r); J.pop("moving",None)
        fence(U,Z,c); draw(U,Z,c,"sable",P,(X,y,kerb(y)),J=J,tint=T); return
    if t<31.3:
        h=.14+2.88*((t-t1)/(31.3-t1))**1.05; P,J=climbJ(h); fence(U,Z,c); draw(U,Z,c,"sable",P,(X,-.40,h),J=J,tint=T,shadow=False); return
    u=(t-31.3); a=min(1,u/.42); over=S(a,0,1); z=3.02+.62*sin(pi*min(1,a)*.62)-(max(0,u-.34)**2)*5.2; y=-.40+.96*over
    P=Pose(view=-60,hips=(0,.98,0),lean=(16,0),slump=5,lf=(-.10,.12,-.16-.1*a),lk=(-.1,.1,1),rf=(.10,.30,.40),rk=(.1,.5,1),lw=(-.18,min(1.25,max(.80,4.24-z)),.34-.30*a),rw=(.20,min(1.22,max(.78,4.22-z)),.32-.34*a),le=(-.6,-.2,-.6),re=(.6,-.2,-.6),lh="grip",rh="grip",head=(0,-4,0),ground=False,face="determined",scarf=30*a+wob(t)); J=solve(P)[0]; Pc,Jc=climbJ(3.02); J=jmix(Jc,J,S(u,0,.2)); J.pop("moving",None)
    if y<0: fence(U,Z,c); draw(U,Z,c,"sable",P,(X,y,z),J=J,tint=T,shadow=False)
    else: draw(U,Z,c,"sable",P,(X,y,z),J=J,tint=T,shadow=False); fence(U,Z,c)
wob=lambda t:8+7*sin(t*12)
def fence_first(U,Z,c): pass
def climbJ(h):
    s=.60; lh,rh=1.50+stair(h,s,.0)-h,1.50+stair(h,s,.5)-h; lf,rf=.12+stair(h,s,.5)-h,.12+stair(h,s,.0)-h
    P=Pose(view=-66,hips=(0,.95,.02),lean=(2,0),lw=(-.15,min(1.80,lh+.02,4.24-h),.37),rw=(.15,min(1.80,rh+.02,4.24-h),.37),le=(-.5,-1,-.1),re=(.5,-1,-.1),lh="grip",rh="grip",lf=(-.11,max(.045,lf+.05),.30),rf=(.11,max(.045,rf+.05),.30),lk=(-.2,.3,1),rk=(.2,.3,1),ground=False,face="determined",head=(0,-8,0),scarf=70+8*sin(h*7)); J=dict(solve(P)[0]); return P,J
SX=-.75; LIP=[None]; _inm=[None]
def INM():
    if _inm[0] is None:
        x=34.6
        while x<36.4:
            q=Cam(x,"E").pj((SX,.46,1.35)); 
            if q[2]<.08 or q[0]<-.27*(H/2*Cam(x,"E").l/18)/q[2]: break
            x+=1/60
        _inm[0]=x; print("prisoner from",round(x,2))
    return _inm[0]
def wifeE(t,c,U,Z,T):
    st="lf=(-.15,.04,0)"; seat=S(t,34.3,35.05); base=dict(ground=False)
    if t<33.95:
        a,b=np.array((-.20,-3.0)),np.array((SX,-.66)); u=min(1,(t-31.9)/2.05); p=a+(b-a)*u; h=(b-a)/np.linalg.norm(b-a); 
        Ps=Pose(view=vw(c,p,h),face="calm",mouth="flat"); J=going(Ps,c,p,np.linalg.norm(p-a),.26,1-S(t,33.65,33.95)); draw(U,Z,c,"wife",Ps,(*p,0),J=J,tint=T); return
    if t>52.0: draw(U,Z,c,"wife",breathe(Pose(view=16,face="smug" if t<53.0 else "devious",mouth="smile",head=(8,4,0)),t),(-.35,-2.15,0),tint=T); return
    v=vw(c,(SX,-.62),(0,1)); sit=Pose(view=v,lean=(5*seat,0),face=blink(t,"calm",(34.9,36.1)),mouth="flat",lf=(-.15,.04,0),rf=(.15,.04,0))
    k=S(t,36.45,37.12)*(1-S(t,38.35,39.05)); kp=replace(sit,lean=(30,0),head=(0,-14,0),face="proud",mouth="kiss",lw=(-.17,1.145,.27),rw=(.17,1.145,.27),le=(-.6,-.2,-.8),re=(.6,-.2,-.8),lh="flat",rh="flat",ld=(0,0,1),rd=(0,0,1),ground=False)
    ph=S(t,39.1,39.65)*(1-S(t,42.3,42.9)); pp=replace(sit,lean=(6,0),face="smug",mouth="smile",rw=(-.08,1.45,.47),re=(.9,-.8,-.1),rh="flat",rd=(0,1,.1),ground=False)
    P=mix(sit,kp,k) if k>0 else mix(sit,pp,ph)
    if t>38.35 and k<=0 and ph<=0: P=replace(sit,face="smug",mouth="smile")
    if 38.35<t<39.1 and k>0: P=replace(P,mouth="kiss" if k>.55 else "smile",face="proud" if k>.55 else "smug")
    y=-.62-.02*0; Q=None
    if k>0:   # the lips meet the glass exactly: head edge at y=-0.02
        J=solve(P)[0]; fz=J["head"][2]*.955*cos(radians(0)); hx=(J["head"][2]*sin(radians(75))+0)*.955; y=-.62+k*((-.018-.178-hx)+.62) if 0 else -.62+k*((-.100-hx)+.62)
    j=draw(U,Z,c,"wife",breathe(P,t),(SX,y,-.17*seat),tint=T,shadow=False,near=.0)
    if ph>.12 and j:
        wr=j['rwr']; u_=S(ph,.45,1); q=np.array((-.935,.012,1.39))*u_+(wr+np.array((-.015,.03,.085)))*(1-u_); w,hh=.076,.099; r=.06*sin(t*3)*.4-.07; f=lambda x,z:(q[0]-(x*cos(r)-z*sin(r)),q[1],q[2]+x*sin(r)+z*cos(r)); L_=1-S(t,42.5,42.9)
        photo[0]=(f,w,hh)
    else: photo[0]=None
photo=[None]
def setE(t,c,U,Z):
    T=(.93,.97,.985); 
    # Sable: in through the door, then watching, then over to the desk
    g=[]
    if t<33.6: a,b=np.array((-2.62,-6.15)),np.array((-1.95,-4.35)); u=(t-32.0)/1.75; p=a+(b-a)*min(u,1); h=(b-a)/np.linalg.norm(b-a); P=Pose(view=vw(c,p,h),face="determined" if t<33.2 else "surprised",scarf=20+6*sin(t*5)); J=going(P,c,p,np.linalg.norm(p-a),.27); g.append((p,"sable",P,J))
    elif t<37: p=np.array((-1.95+0,-4.35)); P=breathe(Pose(view=14,face=blink(t,"shocked",(34.8,)),scarf=16+4*sin(t*3)),t); J=going(P,c,p,1.755,.27,1-S(t,33.6,33.95)) if t<33.95 else dict(solve(P)[0]); g.append((p,"sable",P,J))
    elif t<42.55: p=np.array((.95,-3.30)); P=breathe(Pose(view=-16,face=blink(t,"shocked",(40.3,)) if t<42 else "confused",scarf=16+4*sin(t*3)),t); J=dict(solve(P)[0]); g.append((p,"sable",P,J))
    elif t<44.35:
        a,b=np.array((.95,-3.30)),np.array((2.08,-4.28)); u=min(1,(t-42.55)/1.62); p=a+(b-a)*u; h=(b-a)/np.linalg.norm(b-a); v=vw(c,p,h); P=Pose(view=v,face="confused",scarf=(168 if v>0 else 12)+6*sin(t*5)); J=going(P,c,p,np.linalg.norm(p-a),.25,S(t,42.55,42.85)*(1-S(t,43.95,44.3))); g.append((p,"sable",P,J))
    else:
        p=np.array((2.08,-4.28)) if t<49.2 else np.array((1.88,-4.12)); end=S(t,51.75,52.55); v=vw(c,p,(.93,-.37)) if t<51.9 else keyed(t,[(51.9,vw(Cam(51.9,"E"),p,(.93,-.37))),(52.7,8)])
        face="confused" if t<44.9 else "suspicious" if t<51.3 else "surprised" if t<52.45 else "shocked"; lean=keyed(t,[(44.3,2),(44.9,8),(46.9,8),(47.6,4),(52,4),(52.6,0)]); ge=S(t,44.7,45.2)*(1-S(t,46.8,47.4)); P=Pose(view=v,face=blink(t,face,(45.6,48.2,50.1)),mouth=talk(t,44.95,46.75),lean=(lean,0),head=(0,4,0),rw=lerp((.202,.905,.02),(.20,1.08+.03*sin(t*5),.32),ge),re=lerp((1,-.1,-.6),(.8,-.8,-.3),ge),rh="flat" if ge>.5 else "relax",scarf=(168 if t<52 else 14)+4*sin(t*3)); P=breathe(P,t); J=dict(solve(P)[0]); g.append((p,"sable",P,J))
    if t>42.6 and t<52.75:
        p=np.array((3.50,-4.62)); look=S(t,47.4,47.85)*(1-S(t,50.3,50.75)); P=Pose(view=vw(c,p,(-1,.05)),hips=(0,.50,-.05),lf=(-.2,.04,.34),rf=(.2,.04,.34),lk=(-.3,.6,1),rk=(.3,.6,1),ground=False,lw=(-.16,.80+.012*sin(t*17)*look,.36),rw=(.16,.80+.012*sin(t*19+2)*look,.36),le=(-1,-.4,-.2),re=(1,-.4,-.2),face=blink(t,"cold" if look<.5 else "serious",(45.2,49.2)),mouth=talk(t,51.02,52.0),head=(-10*look,8+18*look,0),lh="fist",rh="fist"); g.append((p,"guard",P,None))
    wy=-.62; items=[(np.linalg.norm(np.array((p[0],p[1]))-c.E[:2]),"g",(p,who,P,J)) for p,who,P,J in g]
    if 34.3<t<44:   # their soft shadow on the steel counter
        if "sh" not in _im: g=np.hypot(*np.meshgrid(np.linspace(-1,1,96),np.linspace(-1,1,96))); g=np.clip(1-g,0,1); _im["sh"]=np.dstack((np.zeros((96,96,3)),g*g*(3-2*g)*190)).astype("u1")
        kk=S(t,36.45,37.12)*(1-S(t,38.35,39.05)); y0,y1=-.419,-.24+.20*kk; e=.23
        for a_,b_ in((-.60,.20-0+y1+.24-.2),(.60,.24)): 
            lo,hi=(a_,y1+.06) if a_<0 else (.16,a_); lo=max(lo,-.60); decal(U,Z,c,((SX-e,hi,.838),(SX+e,hi,.838),(SX+e,lo,.838),(SX-e,lo,.838)),_im["sh"],bias=1.02) if min(c.pj((SX-e,lo,.838))[2],c.pj((SX-e,hi,.838))[2])>.1 else None
    items.append((hypot(SX-c.E[0],-.45-c.E[1]) if t<52 else 9,"wife",None))
    if t>INM() and t<44.6: items.append((hypot(SX-c.E[0],.46-c.E[1]),"inmate",None))
    if 37.15<t<44: items.append((hypot(SX-c.E[0],0-c.E[1]),"kiss",None))
    for _,n,a in sorted(items,key=lambda q:-q[0]):
        if n=="g": p,who,P,J=a; draw(U,Z,c,who,P,(p[0],p[1],0 if who!="guard" else .20),J=J,tint=T,shadow=who!="guard")
        elif n=="wife": wifeE(t,c,U,Z,T)
        elif n=="inmate":
            f="tired" if t<35.9 else "surprised" if t<36.7 else "shocked" if t<37.3 else "terrified" if t<40.0 else "crying"; tr=.006*sin(t*31)*S(t,37.3,38); draw(U,Z,c,"inmate",breathe(Pose(view=vw(c,(SX,.46),(0,-1)),face=f,lean=(keyed(t,[(35.6,3),(36.6,-3),(37.2,-6),(39.6,-6),(40.4,5)]),0),head=(0,keyed(t,[(35.5,16),(36.2,0),(39.9,0),(40.8,14)]),0),lf=(-.15,.04,0),rf=(.15,.04,0)),t),(SX+tr,.46,-.21),tint=(.92,.97,.985),shadow=False)
        elif n=="kiss":
            a=S(t,38.35,38.6); z=1.335
            if a>0:
                for fn,w in(("tex/fog.png",.17*(1)),("tex/kiss.png",.068)): i=img(fn).copy(); i[...,3]=(i[...,3]*a*(1-S(t,39.2,39.9))).astype("u1"); decal(U,Z,c,((SX+w,-.004,z+w),(SX-w,-.004,z+w),(SX-w,-.004,z-w),(SX+w,-.004,z-w)) if c.E[1]>0 else ((SX-w,-.004,z+w),(SX+w,-.004,z+w),(SX+w,-.004,z-w),(SX-w,-.004,z-w)),i,bias=1.0)
    if photo[0] and t<44:
        f,w,hh=photo[0]; P4=(f(-w,hh),f(w,hh),f(w,-hh),f(-w,-hh)); a=S(c.E[1],.10,.24); i=img("tex/photo.png",520); i=i if a>.99 else np.dstack((i[...,:3],(i[...,3]*a).astype("u1"))); decal(U,Z,c,P4,i,tint=(.97,.98,.97),bias=1.02)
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
def frame(t):
    if t>=CUT: return np.zeros((H,W,3),"u1")
    for k,(a,b,_) in PT.C.items():
        if t<b: break
    c=Cam(t,k); gain=1
    if k=="A" and t>12.3: # into the black of his eye
        u=S(t,12.3,13.05); px,_=PUP(); e0=np.array(PT.cam(12.3,"A")[1]); d=(1-u)**2.2; f0=np.array(PT.cam(12.3,"A")[2])-e0; f0/=np.linalg.norm(f0); tgt=px-e0; D=np.linalg.norm(tgt); tgt/=D; c.E=px-tgt*(D*d+.0032); a=S(t,12.3,12.6); ff=f0*(1-a)+tgt*a; c.f,c.r,c.u=basis(np.zeros(3),ff)
    if k=="B":
        pr,pb=0,0
        if t<17.2:
            l=S(t,13.05,13.75); 
            if t>15.9: l=1 if t<16.0 else .25 if t<16.06 else 1 if t<16.24 else .03 if t<16.5 else .9 if t<16.62 else .15 if t<16.7 else .8 if t<16.95 else .8*(1-S(t,16.95,17.05))
            u,Z=view(t,k,"","B0"); u*=l; lit=l
        else:
            on=S(t,17.35,17.8); pr,pb=pulse(t,0)*on,pulse(t,.5)*on; lit=(.72+.22*S(t,18.6,19.3))*on; u,Z=view(t,k,"w"); R_,_=view(t,k,"r"); B_,_=view(t,k,"b"); u=255*(1-(1-u/255*lit)*(1-np.minimum(R_/255*1.15*pr,.98))*(1-np.minimum(B_/255*1.35*pb,.98)))
        gain=1-S(t,20.5,20.72)
    elif k=="C": gain=S(t,20.78,21.2)*(1-S(t,22.72,23.0)); u,Z=view(t,k)
    elif k=="D": gain=S(t,23.08,23.6); u,Z=view(t,k)
    else:
        if k=="A": gain=1-S(t,12.93,13.04)
        if k=="A" and t>12.3: u,Z=view(12.3,k)
        else: u,Z=view(t,k)
    U=np.ascontiguousarray(u.clip(0,255).astype("u1"))
    if k=="A": HOLD[0]=np.array(PT.cam(12.3,"A")[1]) if t>12.3 else None; setA(t,c,U,Z); HOLD[0]=None
    if k=="B": setB(t,c,U,Z,pr,pb,lit)
    if k=="C": setC(t,c,U,Z,1)
    if k=="D":
        setD(t,c,U,Z,1)
        if os.environ.get("DBG"): print("E",t,c.E,c.f)
        if c.E[1]<-.06: bars(U,Z,c)
    if k=="F": setF(t,c,U,Z)
    if k=="E": setE(t,c,U,Z)
    if gain<1: U=(U*gain).astype("u1")
    for tw in(27.75,32.15):
        if abs(t-tw)<.24: pillar(U,(t-tw)/.48+.5)
    U=np.ascontiguousarray((U*VIG+GR[int(t*FPS)%4]).clip(0,255).astype("u1")); caption(U,t); return U
_pp=[None]
def PUP():
    if _pp[0] is None:
        c=Cam(12.3,"A"); U=np.zeros((H,W,3),"u1"); Z=np.zeros((H,W),"f4"); at=np.array((*PT.P1,0.)); P=breathe(Pose(view=keyed(12.3,[(9.4,10),(13,6)]),face="shocked"),12.3); J=solve(P)[0]; d=c.E-at; d[2]=0; d/=np.linalg.norm(d); r=np.cross((0,0,1),d); look=P.view*.8; fx=sin(radians(look))*40*.46; hd=np.array((J["head"][0],J["head"][1])); _pp[0]=(at+r*(.0042+hd[0]+(fx-15.5*(1-look/260))/UNITS)+np.array((0,0,hd[1]-2/UNITS)),0)
    return _pp[0]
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
