"""A person built in space: stands, sits, turns, reaches. The camera may go all the way round.

The walk comes from recordings (motion.py); everything a person does on one spot is made here, upright and in balance.
Angles are world degrees seen from above: 0 looks along +x, 90 along +z.
"""
from dataclasses import replace
from functools import lru_cache
from math import sin, cos, pi, radians, hypot
import numpy as np
from stickman.cinema.rig import Skel, UP, FORE, TORSO
from stickman.cinema import motion as M
A=lambda *v:np.array(v,float); flat=lambda a:A(cos(radians(a)),0,sin(radians(a))); left=lambda f:A(f[2],0,-f[0]); Y=A(0,1,0)
def ik(a,b,l1,l2,pole):
    d=b-a; L=np.linalg.norm(d); m=(l1+l2)*.996
    if L>m: b=a+d/L*m; L=m
    u=(b-a)/max(L,1e-6); x=(L*L+l1*l1-l2*l2)/(2*L); h=np.sqrt(max(0,l1*l1-x*x)); p=pole-u*(pole@u); p/=max(np.linalg.norm(p),1e-6); return a+u*x+p*h,b
def body(t,right,toward,face=0.0,head=0.0,nod=0.0,lean=0.0,sit=0.0,hands=(None,None),front="R",step=0.0,life=1.0,seed=0.0):
    """Returns (Skel, world places of the right and left hand from the ground point). right, toward: the camera's axes on the ground.
    head: how far the head is turned from the chest. hands: (forward, height, outward) for right and left, None hangs down.
    step 0 to 1: the feet are lifted in turn while the person turns."""
    f=flat(face); l=left(f); fh=flat(face+head); w=t*1.0+seed; sw=life*(.010*sin(w*.9)+.005*sin(w*2.1)); br=life*.5*(1+sin(w*1.7)); hj=.7035*(1-sit)+.372*sit-.004*abs(sin(w*.9))*life; pel=l*sw+Y*(hj-.05); up=Y*cos(lean)+f*sin(lean)-l*sw*.9; up/=np.linalg.norm(up); neck=pel+up*(TORSO+.004*br); chest=pel+up*(TORSO*.80+.005*br); mid=(pel+neck)/2+f*(.012*br+.03*lean)
    J={}
    for n,s in(("R",-1),("L",1)):
        hp=pel+Y*.05+l*s*.050; li=step*max(0,sin(t*2*pi*1.6+(0 if s>0 else pi)))*.055; ft=l*s*(.080 if sit<.5 else .066)+f*(.012*s*(1-sit)+.350*sit)+Y*(.051+li); kn,_=ik(hp,ft,.345,.309,f+l*s*.10); toe=flat(face+s*(10 if sit<.5 else 4)); q=toe@right
        sh=chest+l*s*.150; h=hands[0 if n=="R" else 1]
        if h is None: wr=sh+A(0,-1,0)*(UP+FORE)*.955+f*(.075+.012*sin(w*1.1+s))+l*s*.045; hd=Y*-1+f*.12
        else: wr=f*h[0]+l*s*h[2]+Y*h[1]; hd=None
        el,wr=ik(sh,wr,UP,FORE,-Y*.8+l*s*.55-f*.45); hd=(wr-el)/FORE if hd is None else hd/np.linalg.norm(hd); J[n]=dict(hip=hp,knee=kn,ank=ft,s=1.0 if q>=0 else -1.0,n=float(np.clip(abs(q),.55,1)),tilt=li*6,sh=sh,el=el,wr=wr,hd=hd)
    P=lambda p:(round(float((p-pel)@right),4),round(float(p[1]),4)); D=lambda p:(round(float(p@right),4),round(float(p[1]),4)); N=front if front else ("R" if J["R"]["sh"]@toward>J["L"]["sh"]@toward else "L"); F="L" if N=="R" else "R"; a,b=J[N],J[F]; hx,hc=fh@right,fh@toward
    legn=("R","L") if J["R"]["hip"]@toward>J["L"]["hip"]@toward else ("L","R"); c,d=J[legn[0]],J[legn[1]]; wide=float(np.clip(hypot(f@toward,.80*(f@right)),.80,1))
    S=Skel(P(pel),P(mid),P(neck),round(wide,3),P(d["hip"]),P(d["knee"]),P(d["ank"]),d["tilt"],d["s"],d["n"],P(c["hip"]),P(c["knee"]),P(c["ank"]),c["tilt"],c["s"],c["n"],P(b["sh"]),P(b["el"]),P(b["wr"]),D(b["hd"]),P(a["sh"]),P(a["el"]),P(a["wr"]),D(a["hd"]),round(float(np.clip(hx*1.02,-1,1)),3),round(nod,3),0.0,bool(hc<-.10),0.0,round(.05*sin(w*1.3)*life,4)); return S,pel*A(1,0,1),(J["R"]["wr"],J["L"]["wr"],J["R"]["hd"],J["L"]["hd"])
def plumb(S,k=.8):
    """Takes the constant lean out of a recorded walk: the head comes over the feet, the movement stays."""
    b=np.mean([s.neck[0]/max(s.neck[1]-s.pel[1],.2) for s in S])*k; g=lambda q,y0:(round(q[0]-b*(q[1]-y0),4),q[1]); o=[]
    for s in S: y=s.pel[1]; o.append(replace(s,mid=g(s.mid,y),neck=g(s.neck,y),shf=g(s.shf,y),elf=g(s.elf,y),wrf=g(s.wrf,y),shn=g(s.shn,y),eln=g(s.eln,y),wrn=g(s.wrn,y)))
    return o
@lru_cache(256)
def _walk(name,view,flip,back,upright): S,_=M.play(name,view=view,flip=flip,back=back,upright=upright); return plumb(S)
@lru_cache(8)
def _loop(name):
    """The two frames of a recording that are most alike, a few steps apart, and the way in metres."""
    S,x=M.play(name,view=0.0); x=np.abs(x-x[0]); v=np.array([[*s.ankf,*s.ankn,*s.kneef,*s.kneen,*s.wrn] for s in S]); n=len(S); b=(9,0,0)
    for i in range(6,n//2):
        for j in range(i+34,n-6): e=np.abs(v[i:i+3]-v[j:j+3]).mean()+.0002*(n-j+i); b=min(b,(e,i,j))
    return b[1],b[2],x
def walk(t,right,toward,face,name="walk",upright=.25,rate=1.0):
    """(Skel, metres gone) after t seconds of walking towards face."""
    i,j,x=_loop(name); q=t*30*rate; k=0; q=q+i*0
    while q>=j: q-=(j-i); k+=1
    f=flat(face); v=round(np.degrees(np.arcsin(np.clip(f@toward,-1,1)))/4)*4; a=int(q); u=q-a; S=_walk(name,float(min(abs(v),80)),bool(f@right<0),bool(v<-6),upright); s=mix(S[a],S[min(a+1,len(S)-1)],u); return s,(np.interp(q,np.arange(len(x)),x)+k*(x[j]-x[i]))
def mix(a,b,u):
    if u<=0: return a
    if u>=1: return b
    d={}
    for f in Skel.__dataclass_fields__: p,q=getattr(a,f),getattr(b,f); d[f]=(p if u<.5 else q) if isinstance(p,bool) else tuple(x+(y-x)*u for x,y in zip(p,q)) if isinstance(p,tuple) else p+(q-p)*u
    d["sn"],d["sf"]=(a.sn,a.sf) if u<.5 else (b.sn,b.sf); return Skel(**d)


def jog(t,view=14.0,rate=1.0,lean=8.0,torch=False):
    """Somebody runs: the legs of a recorded runner, the body a little forward, elbows bent, fists that swing against the legs.
    Draw it with rig.FIST[0]=True. Returns the Skel and the metres run."""
    from stickman.cinema import motion as M; from stickman.cinema.rig import UP, FORE
    from math import radians, tan
    S,x=M.play("run_fast",upright=.6,view=view); S=plumb(S,.6); x=np.abs(x-x[0]); n=22; q=t*30*rate; k=int(q//n); q-=k*n; i=int(q); s=mix(S[i],S[i+1],q-i); d=float(np.interp(q,np.arange(len(x)),x)+k*x[n]); y0=s.pel[1]; T=tan(radians(lean)); sh=lambda p:(p[0]+T*(p[1]-y0),p[1])
    s=replace(s,mid=sh(s.mid),neck=sh(s.neck),shf=sh(s.shf),shn=sh(s.shn),nod=0.0,roll=0.0); o={}
    for z,kn,hp in(("n",s.kneen,s.hipn),("f",s.kneef,s.hipf)):
        w=float(np.clip(-(kn[0]-hp[0]-.06)/.22,-1,1)); a=radians(-90-8+34*w) if not(torch and z=="n") else radians(-62+6*w); b=a+radians(92 if not(torch and z=="n") else 58); S0=np.array(getattr(s,"sh"+z)); E=S0+UP*.92*np.array([np.cos(a),np.sin(a)]); H=E+FORE*.92*np.array([np.cos(b),np.sin(b)]); o["el"+z]=tuple(E); o["wr"+z]=tuple(H); o["hd"+z]=(float(np.cos(b)),float(np.sin(b)))
    return replace(s,**o),d

def flee(t,view=20.0,torch=True,look=0.0,seed=0):
    """Somebody runs for his life in the dark, on mud. Not a jog: the body falls ahead of the feet, the shoulders are up at the ears,
    one hand feels its way in front, the other is thrown out for balance, steps are uneven and a foot slips now and then."""
    from stickman.cinema import motion as M; from stickman.cinema.rig import UP, FORE
    from math import radians, tan, sin, cos
    S,x=M.play("run_fast",upright=.6,view=view); S=plumb(S,.6); x=np.abs(x-x[0]); n=22
    q=t*30*1.12+1.6*sin(t*5.3+seed)+.9*sin(t*8.9+1.3*seed); k=int(q//n); q-=k*n; i=int(q); s=mix(S[i],S[i+1],q-i); d=float(np.interp(q,np.arange(len(x)),x)+k*x[n]); y0=s.pel[1]
    T=tan(radians(19+4*sin(t*4.1+seed))); up=.030; sh=lambda p,u=0.0:(p[0]+T*(p[1]-y0),p[1]+u-.10*T*(p[1]-y0)); lo=-.030
    s=replace(s,mid=sh(s.mid),neck=sh(s.neck),shf=sh(s.shf,up),shn=sh(s.shn,up),nod=0.0,roll=0.0); o={}
    def put(z,a,b): a,b=radians(a),radians(b); A=np.array(getattr(s,"sh"+z)); E=A+UP*np.array([cos(a),sin(a)])*.94; H=E+FORE*np.array([cos(b),sin(b)])*.94; o["el"+z]=tuple(E); o["wr"+z]=tuple(H); o["hd"+z]=(cos(b),sin(b))
    w=sin(t*7.7+seed)
    put("f",-28+16*w,14+14*w)                                     # feels ahead in the dark
    put("n",-72+13*sin(t*6.1+1+seed),-22+13*sin(t*6.1+.4+seed)) if torch else put("n",-140+24*w,-60+40*w)
    return replace(s,**o),d

def stroll(i,view=14.0,swing=21.0):
    """An easy walk: the recorded legs, the back upright, each arm swings against the leg of its own side, almost straight."""
    from stickman.cinema import motion as M; from stickman.cinema.rig import UP, FORE
    from math import radians, sin, cos
    S,_=M.play("walk",upright=1.0,view=view); s=plumb(S,1.0)[i]; o={}
    dx=s.pel[0]-s.neck[0]; f=lambda q:(q[0]+dx*(q[1]-s.pel[1])/(s.neck[1]-s.pel[1]),q[1]); s=replace(s,mid=f(s.mid),neck=f(s.neck),shf=f(s.shf),shn=f(s.shn),nod=0.0,roll=0.0)
    for z,an,hp in(("n",s.ankn,s.hipn),("f",s.ankf,s.hipf)):
        w=float(np.clip(-(an[0]-hp[0])/.22,-1,1)); a=radians(-90+swing*w); b=a+radians(16+8*max(w,0)); A=np.array(getattr(s,"sh"+z)); E=A+UP*.97*np.array([cos(a),sin(a)]); H=E+FORE*.97*np.array([cos(b),sin(b)]); o["el"+z]=tuple(E); o["wr"+z]=tuple(H); o["hd"+z]=(cos(b),sin(b))
    return replace(s,**o)
