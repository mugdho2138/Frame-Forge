"""The pictures of the render sheet, one for each spoken line: python shots.py [1 2 ...] [--small]"""
import sys, time, cast; from cast import _P; from places import *
from stickman.cinema.plates import noise
SH_=_P(__file__).resolve().parents[1]/"images"/"minute-1"; SH_.mkdir(parents=True,exist_ok=True)
y_=lambda h,x,z:float(h(np.array(float(x)),np.array(float(z))))
def turnhead(S,t,nod=None): return replace(S,turn=t,nod=S.nod if nod is None else nod)
def who(name,clip,i,at,light,face=Pose(),am=None,px=1700,glow=1.0,near=None,far=None,head=None,nod=None,**kw):
    S,_=M.play(clip,**kw); s=M.reach(S[i],near,far); s=M.aim(s,am) if am is not None else s; s=turnhead(s,head,nod) if head is not None else s; return Sheet(draw_skel(name,s,face,px,light),at,TALL,FOOT,glow),s
def puff(at,w=.30,a=.34,seed=1,c=(.80,.84,.92)):
    """Breath in the cold."""
    n=400; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; q=noise(n,n,seed,2.8); q=(q-q.mean())/q.std(); k=np.clip(1-np.hypot(x+.10*q,y*1.45+.12*q),0,1)**1.5*np.clip(.75+.25*q,0,1.2)*a; k=cv2.GaussianBlur(k,(0,0),9); return Sheet((np.dstack([k*c[0],k*c[1],k*c[2],k])*255).astype("u1"),(at[0],at[1]-w/2,at[2]),w,0,.75)
def torchlight(a,s,to,cone=13,k=1.0,haze=2.1,flip=1):
    """The lamps of the night: the breath of the sky, the torch, its spill on the grass."""
    h=(a[0]+s.hdn[0]*.17+s.wrn[0],a[1]+s.wrn[1]+s.hdn[1]*.17,a[2]+.02); return [Lamp("sun",(-.55,.62,-.62),(0,0,-3),(.050,.075,.130),size=26,haze=.55,blur=2.2),Lamp("spot",h,to,tuple(k*q for q in(52,40,23)),cone=cone,soft=.9,haze=haze,blur=1.5,reach=40),Lamp("spot",(h[0]+.02*flip,h[1]+.02,h[2]+.05),(h[0]+.9*flip,0,h[2]+.75),(1.5,1.12,.64),cone=62,soft=1.0,haze=.10,blur=3,reach=9)],h
KEEP={}
def place(n,f):
    if n not in KEEP: KEEP.clear(); KEEP[n]=f()
    return KEEP[n]
Q=1.0; P_=lambda **k:Pose(**k)
FIELD=lambda:place("field",lambda:field(Q)); GY=.252  # the bund where he stands

def s1():
    p=FIELD(); a=p.sheets[0].at; b,s=who("sajib","start_run",0,a,TORCH,P_(brow=.8,lift=.3,eyes="wide",mouth="flat",prop="torch"),am=-8,view=30,glow=.66,px=2300); L,h=torchlight(a,s,(a[0]+6,-.2,a[2]+.6),14)
    return replace(p,lamps=L,sheets=[b,puff((a[0]+.56,a[1]+1.22,a[2]+.05),.34)],eye=(.85,1.22,1.75),at=(.02,1.10,-1.6),fov=38,focus=3.4)
def s2():
    p=FIELD(); a=p.sheets[0].at; b,s=who("sajib","start_run",0,a,TORCH,P_(brow=1.0,lift=.6,eyes="wide",mouth="o",prop="torch",gaze=(-.9,0)),am=-8,view=30,glow=.80,px=3400,head=-.62); L,h=torchlight(a,s,(a[0]+6,-.2,a[2]+.6),14)
    return replace(p,lamps=L,sheets=[b,puff((a[0]-.52,a[1]+1.20,a[2]+.05),.30,.30,2)],eye=(-.75,1.52,.62),at=(-.42,1.42,-1.5),fov=33,focus=2.15)
def s3():
    p=FIELD(); a=p.sheets[0].at; N_=Light(key=(.5,.2,.2),key_c=(.30,.27,.22),amb=(.12,.15,.22),rim=(.75,.35),rim_c=(1.15,.90,.58),rim_k=1.7); S,_=M.play("start_run",view=150,back=True); s=M.reach(S[0],near=(.44,.88,25)); b=Sheet(draw_skel("sajib",s,P_(prop="torch"),2400,N_),a,TALL,FOOT,.62)
    h=(a[0]+.50,a[1]+.92,a[2]-.06); L=[Lamp("sun",(-.55,.62,-.62),(0,0,-3),(.050,.075,.130),size=26,haze=.55,blur=2.2),Lamp("spot",h,(h[0]+1.0,1.15,-16),(80,62,37),cone=25,soft=1.0,haze=.62,blur=2,reach=50),Lamp("spot",(h[0],h[1],h[2]),(h[0]+.3,0,h[2]-1.4),(2.4,1.8,1.05),cone=62,soft=1.0,haze=.10,blur=3,reach=9)]
    return replace(p,lamps=L,sheets=[b],eye=(-.55,1.50,1.75),at=(.42,1.10,-4.0),fov=40,focus=3.2,fog=.135)
def s4():
    p=FIELD(); a=p.sheets[0].at; b,s=who("sajib","start_run",32,a,TORCH,P_(brow=.8,lift=.5,eyes="wide",mouth="teeth"),near=(.47,1.10,72),px=2800,view=30,glow=.80); L=[Lamp("sun",(-.55,.62,-.62),(0,0,-3),(.050,.075,.130),size=26,haze=.55,blur=2.2),Lamp("spot",(a[0]+.12,a[1]+.50,a[2]-.10),(a[0]+6,.9,a[2]-1.0),(52,40,23),cone=16,soft=.9,haze=2.1,blur=1.5,reach=40),Lamp("spot",(a[0]+.5,a[1]+.35,a[2]+.4),(a[0]+.6,a[1]+1.3,a[2]-.2),(1.2,.9,.5),cone=60,soft=1.0,haze=.08,blur=3,reach=9)]
    return replace(p,lamps=L,sheets=[b,puff((a[0]+.86,a[1]+1.10,a[2]+.05),.46,.45,3)],eye=(.55,1.18,1.15),at=(.12,1.22,-1.6),fov=36,focus=2.7)
def homefar(p):
    if "home" not in KEEP: KEEP["home"]=[(m[0],m[1],inst([[7.5,-.05,-25.0,-.35,1.15,1,1,1,0,0]])) for m in yard(.4).meshes[1:2]]
    return p.meshes+KEEP["home"],[Lamp("spot",(8.6,1.75,-23.9),(6.2,0,-19.5),(26,14.5,5.2),cone=75,soft=.9,haze=1.5,blur=3,reach=16)]
def s5():
    p=FIELD(); ms,hl=homefar(p); a=(-.30,.24,-2.6); b,s=who("sajib","walk_scared",42,a,TORCH,P_(brow=.8,eyes="wide",mouth="flat",prop="torch"),am=-13,view=30,glow=.85,px=1300); L,h=torchlight(a,s,(a[0]+6,-.4,a[2]+.8),14,1.3); L[0].color=(.14,.20,.32)
    return replace(p,meshes=ms,lamps=L+hl,sheets=[b],eye=(-3.4,4.3,6.6),at=(1.9,.9,-9.0),fov=42,focus=10,fog=.085,fog_top=1.15,fog_sky=.024)
def s6():
    p=FIELD(); ms,hl=homefar(p); hl[0].color=(8,4.4,1.6); a=(-.42,.24,-4.6); b,s=who("sajib","walk_scared",42,a,TORCH,P_(brow=.8,eyes="wide",mouth="flat",prop="torch"),am=-13,view=30,flip=True,glow=.95,px=1100); d=-1 if s.hdn[0]<0 else 1; L,h=torchlight(a,s,(a[0]+5*d,-.5,a[2]+3.0),14,1.7,2.1,d); L[0].color=(.19,.27,.42)
    return replace(p,meshes=ms,lamps=L+hl,sheets=[b],eye=(-5.2,8.2,7.4),at=(1.0,.2,-9.0),fov=42,focus=15,fog=.115,fog_top=1.25,fog_sky=.030)
BEEL=lambda:place("beel",lambda:beel(Q))
def s7():
    p=BEEL(); a=p.sheets[0].at; return replace(p,eye=(2.05,1.52,4.75),at=(1.55,1.18,1.0),fov=39,focus=3.1,sheets=[p.sheets[0]])
def s8():
    p=BEEL(); a=p.sheets[0].at; L=Light(key=(-.35,.35,.5),key_c=(.86,.68,.54),amb=(.44,.46,.54),rim=(-.85,.40),rim_c=(1.0,.74,.50),rim_k=1.4); b,_=who("sajib_dawn","cold",0,a,L,P_(brow=.85,lids=.30,mouth="flat"),view=30,px=3200,glow=(.92,.95,1.0))
    return replace(p,sheets=[b,puff((a[0]+.54,a[1]+1.18,a[2]+.04),.30,.40,4,(1,.96,.92))],eye=(2.62,1.50,3.75),at=(1.92,1.25,1.0),fov=34,focus=2.1)
# ---- six months earlier: the rains, late afternoon, the same yard
def overcast():
    y=np.clip(np.cos((np.arange(128)+.5)/128*pi),0,1)[:,None,None]; n=cv2.resize(noise(64,256,5,2.4),(256,128))[...,None]; return ((np.array([.70,.73,.74])*(1-y)**1.5+np.array([.40,.46,.53])*(1-(1-y)**1.5))*(.80+.40*n)).astype("f4")
RAINS=Light(key=(.25,.75,.55),key_c=(.62,.63,.62),amb=(.52,.55,.58),rim=(-.6,.7),rim_c=(.80,.88,.95),rim_k=.75)
def YARD():
    def f():
        p=yard(Q,True); return replace(p,lamps=[Lamp("sun",(.35,.85,.55),(.4,0,-.3),(.85,.86,.84),size=15,haze=.10,blur=9)],sheets=[],sky=overcast(),sky_gain=.95,ambient=.86,fog=.020,fog_top=5,fog_color=(.70,.76,.80),fog_sky=.62,wet=.85,exposure=.92,grade=dict(shadow=(-.002,.006,.010),light=(.0,.004,-.004),sat=.92,contrast=1.12,bloom=.25,edge=.26,grain=.004))
    return place("yard",f)
g_=lambda x,z:(x,.0,z)
def s9():
    p=YARD(); a,b=g_(-.92,1.05),g_(.98,1.05); A,_=who("sajib_home","start_run",25,a,RAINS,P_(brow=-.9,mouth="teeth"),near=(.58,1.02,8),view=30,px=1900); B,_=who("baba","look",0,b,RAINS,P_(brow=-.25,mouth="flat",lids=.2),view=30,flip=True,px=1900)
    return replace(p,sheets=[A,B],eye=(.30,1.28,4.55),at=(.12,1.02,-.4),fov=36,focus=3.5)
def s10():
    p=YARD(); a,b=g_(-.55,.95),g_(1.20,1.70); A,_=who("sajib_home","start_run",25,a,RAINS,P_(brow=-1.0,mouth="teeth",eyes="wide"),near=(.50,1.22,38),view=30,px=2900,head=.55); S,_=M.play("look",view=150,back=True,flip=True); B=Sheet(draw_skel("baba",S[0],P_(),2900,RAINS),b,TALL,FOOT,.92)
    return replace(p,sheets=[A,B],eye=(.62,1.42,3.75),at=(.02,1.16,.3),fov=36,focus=2.85)
def s11():
    p=YARD(); a=g_(-.52,2.05); A,_=who("sajib_home","walk",30,a,RAINS,P_(brow=-.75,mouth="flat",lids=.12),view=30,flip=True,px=2900); B,_=who("baba","look",0,(2.36,.34,-1.22),RAINS,P_(brow=.5,mouth="flat"),near=(-.42,.98,105),view=30,flip=True,px=1100,glow=.86)
    return replace(p,sheets=[A,B],eye=(.35,1.30,5.0),at=(.42,1.12,-.6),fov=38,focus=3.0)
def s12():
    p=YARD(); K=replace(RAINS,key=(-.45,.55,.55),amb=(.44,.46,.49)); B,_=who("baba","look",0,(2.36,.34,-1.22),K,P_(brow=.75,mouth="flat",lids=.22),near=(-.42,1.00,105),view=30,flip=True,px=2800,glow=.92)
    return replace(p,sheets=[B],eye=(1.55,1.52,1.75),at=(2.12,1.36,-1.4),fov=33,focus=3.1)
# ---- winter again: the bus at dusk
def dusk_sky():
    h,w=128,256; y=np.cos((np.arange(h)+.5)/h*pi)[:,None,None]; u=np.clip(y,0,1); az=((np.arange(w)+.5)/w-.5)[None,:,None]; k=np.exp(-(az/.22)**2); lo=np.array([.215,.265,.335])+k*np.array([.36,.19,.05]); return (lo*(1-u)**5+np.array([.085,.120,.215])*(1-(1-u)**5)).astype("f4")
DUSK=dict(shadow=(-.002,.002,.016),light=(.016,.004,-.014),sat=.98,contrast=1.10,bloom=.5,edge=.36,grain=.005)
def cabin():
    """One side of the bus with three windows and seats; z<0 is outside."""
    H=Hills(12); height=lambda x,z:-1.15-.25*np.clip(-z/6,0,1)+(H(x,z,.02)-.5)*.2; ms=[terrain(height,lambda x,z,y:(.6+.2*H(x,z,.05,1),.3+0*x,0*x),(0,-6),6,95,500)]; s=Soup(); cr,gn,mt=hexc("cdbf98"),hexc("2f6f63"),hexc("8f8c84")
    s.box((0,.42,0),(7,.92,.07),cr,PLAIN,tr=.35); s.box((0,.40,-.045),(7,.90,.02),gn,PLAIN,tr=.45); s.box((0,.80,-.05),(7,.10,.025),hexc("a83a2a"),PLAIN,tr=.45); s.box((0,1.92,0),(7,.36,.07),cr,PLAIN,tr=.35); s.box((0,1.92,-.045),(7,.36,.02),gn,PLAIN,tr=.45)
    for k in range(-2,4): x=-.70+1.30*k; s.box((x,1.30,0),(.17,.94,.085),cr*.92,PLAIN,tr=.35); s.box((x,1.30,-.05),(.17,.94,.02),gn,PLAIN,tr=.45)
    for k in range(-2,3):
        x=-.05+1.30*k
        for y,w in((.885,.035),(1.735,.035)): s.box((x,y,.0),(1.15,w,.10),mt,TIN)
        for y in(1.03,1.16): s.tube([(x-.58,y,-.03),(x+.58,y,-.03)],.011,mt,TIN,9)
        # a seat: rexine cushions on a steel frame
        X=x-.40; r=hexc("6b2a26"); u=np.linspace(0,2*pi,49)[:-1]; pr=lambda a,b,n=.32:np.stack([np.sign(np.cos(u))*np.abs(np.cos(u))**n*a,np.sign(np.sin(u))*np.abs(np.sin(u))**n*b],1)
        for c,a,b,ln,tilt in(((X,.92,.62),.075,.33,.92,.13),((X+.28,.47,.62),.24,.075,.92,.0)):
            q=pr(a,b); ct,st=cos(tilt),sin(tilt); q=np.stack([q[:,0]*ct-q[:,1]*st,q[:,0]*st+q[:,1]*ct],1); z=np.array([-1,-.99,-.95,0,.95,.99,1])*ln/2; k_=np.array([.0,.80,1,1.03,1,.80,.0]); G=np.stack(np.broadcast_arrays(c[0]+q[None,:,0]*k_[:,None],c[1]+q[None,:,1]*k_[:,None],c[2]+z[:,None]),-1); s.grid(G,np.zeros(G.shape[:2]+(2,)),r,PLAIN,tr=.38,wrap=True); s.grid(G,np.zeros(G.shape[:2]+(2,)),r,PLAIN,tr=.38,wrap=True,flip=True)
        s.tube([(X-.06,1.27,.16),(X-.075,1.33,.20),(X-.075,1.33,1.02),(X-.06,1.27,1.06)],.016,mt,TIN,10); [s.tube([(X+dx,.40,z),(X+dx,.0,z)],.016,mt*.6,TIN,8) for dx in(.05,.46) for z in(.25,1.0)]
    s.box((0,-.02,1.2),(7,.04,2.6),hexc("4a4640"),PLAIN,tr=.2); s.box((0,2.13,1.0),(7,.05,2.2),cr*.8,PLAIN,tr=.3); s.tube([(-3.4,1.93,.95),(3.4,1.93,.95)],.015,mt,TIN,10); ms.append(s.done())
    ms+=[k for k in far_trees(31,46,(13,34),(-1.45,1.45),(.7,1.2),tone=.45)]; r=np.random.default_rng(2)
    x,z,ys,t,r=scatter(1500,5,(-9,9,-12,-1.2),None,(.8,1.8)); ms+=split(rows(x,height(x,z),z,ys,t),TF(green=("56612f","6f7840","858450","474f2a","9a8e58")),1,(0,1,3)); return ms
def CABIN():
    def f():
        L=[Lamp("sun",(-.35,.42,-.80),(0,1,0),(.46,.42,.56),size=9,haze=.35,blur=5),Lamp("spot",(.35,2.05,1.15),(.05,0,.5),(1.35,.92,.46),cone=78,soft=1,haze=.0,blur=5,reach=7)]
        return Place(cabin(),L,[],(0,1,3),(0,1,0),34,dusk_sky(),.95,0,.62,.060,3.2,-1.2,(.42,.48,.57),.42,None,.3,2.0,.4,1.45,dict(DUSK))
    return place("cabin",f)
WIN=Light(key=(-.25,.35,.45),key_c=(.52,.42,.34),amb=(.28,.30,.38),rim=(-.75,.45),rim_c=(.55,.66,.95),rim_k=1.25)
def s13():
    p=CABIN(); b,_=who("sajib","sit",62,(-.12,.23,.44),WIN,P_(brow=.65,lids=.18,mouth="flat"),view=40,upright=.75,px=2800,head=.35,near=(.20,.55,-30),far=(.26,.52,-30))
    return replace(p,sheets=[b],eye=(.72,1.32,2.75),at=(.02,1.18,.2),fov=36,focus=2.4)
def s14():
    def f():
        p=road(Q); L=[Lamp("sun",(-.25,.40,-.88),(0,0,-6),(.50,.42,.40),size=30,haze=.55,blur=4),Lamp("spot",(-.62,1.0,-8.1),(-.35,.25,2.5),(4.5,.36,.18),cone=70,soft=.8,haze=.35,blur=3,reach=26),Lamp("spot",(-.62,1.0,-17.8),(-.62,.45,-48),(330,260,165),cone=32,soft=.9,haze=1.7,blur=3,reach=60)]
        return replace(p,lamps=L,sheets=[],sky=dusk_sky(),sky_gain=.95,ambient=.85,fog=.046,fog_top=3.4,fog_color=(.42,.48,.57),fog_sky=.42,eye=(2.95,1.75,.9),at=(-.25,1.35,-8.6),fov=36,focus=10,exposure=1.45,grade=dict(DUSK))
    return place("dusk",f)
def glass(at,h=.83,w=1.13):
    r=np.random.default_rng(3); H_,W_=900,int(900*w/h); a=np.full((H_,W_),.10,np.float32)*.35+.016*cv2.resize((lambda q:(q-q.mean())/q.std())(noise(64,64,3,2.6)).astype('f4'),(W_,H_)); y=np.linspace(0,1,H_)[:,None]; a+=.05*(1-y); a=np.clip(a,.01,1).astype(np.float32)
    for _ in range(420): x,yy,q=r.integers(0,W_),r.integers(0,H_),r.uniform(1.0,3.6); cv2.circle(a,(int(x),int(yy)),int(q)+1,float(r.uniform(.12,.32)),-1,cv2.LINE_AA)
    for _ in range(9): x,yy,l=r.integers(20,W_-20),r.integers(0,H_-240),r.integers(80,230); cv2.polylines(a,[np.array([[x+int(3*sin(j*.9)),yy+j*l//8] for j in range(9)],np.int32)],False,.035,4,cv2.LINE_AA); cv2.circle(a,(int(x),int(yy+l)),5,.36,-1,cv2.LINE_AA)
    c=np.array([.66,.74,.92]); return Sheet((np.dstack([a*c[0],a*c[1],a*c[2],a])*255).clip(0,255).astype("u1"),at,h,0,.42)
def s15():
    p=CABIN(); L=[Lamp("sun",(-.35,.55,-.80),(0,1,0),(.30,.34,.52),size=9,haze=.3,blur=5),Lamp("spot",(.55,2.02,.95),(-.05,.6,.35),(2.6,1.75,.85),cone=78,soft=1,haze=0,blur=5,reach=7)]; F=Light(key=(-.45,.45,.35),key_c=(.80,.60,.40),amb=(.26,.28,.36),rim=(-.8,.5),rim_c=(1.0,.74,.44),rim_k=1.2)
    b,_=who("sajib","sit",62,(.02,.25,.34),F,P_(brow=.85,lids=.10,mouth="flat"),view=40,upright=.75,flip=True,px=3000,head=-.30,near=(-.20,.55,-30),far=(-.26,.52,-30))
    if 'far' not in KEEP:
        q=Soup(); cr=hexc('cdbf98'); q.box((0,.45,2.3),(9,.95,.05),cr,PLAIN,tr=.3); q.box((0,2.0,2.3),(9,.55,.05),cr,PLAIN,tr=.3); [q.box((-.45+1.3*k,1.3,2.3),(.2,.95,.05),cr,PLAIN,tr=.3) for k in range(-3,5)]; KEEP['far']=q.done()
    return replace(p,meshes=p.meshes+[KEEP['far']],lamps=L,sheets=[b,glass((-.05,.895,-.015))],eye=(-.42,1.36,-2.55),at=(.03,1.29,.1),fov=33,focus=2.75,fog=.03,exposure=1.35,sky_turn=0)
SHOTS=[s1,s2,s3,s4,s5,s6,s7,s8,s9,s10,s11,s12,s13,s14,s15]
if __name__=="__main__":
    small="--small" in sys.argv; want=[int(a) for a in sys.argv[1:] if a.isdigit()] or range(1,16); f=Film(640,360,1.5) if small else Film(1920,1080,1.6); last=None; Q=.6 if small else 1.1
    for i in want:
        t=time.time(); p=SHOTS[i-1](); k=next(iter(KEEP)); 
        if k!=last: f.kept.clear(); last=k
        im=f.shot(p); print(i,round(time.time()-t,1),flush=True); cv2.imwrite(f"/tmp/m{i}.png" if small else str(SH_/f"{i:02d}.jpg"),im[...,::-1],[] if small else [cv2.IMWRITE_JPEG_QUALITY,94])
