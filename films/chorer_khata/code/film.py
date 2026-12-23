"""Chorer khatay 5ta nam: one flowing camera through six homes. Private film; the engine is stickman/ in FrameForge."""
import sys; from pathlib import Path as _P; _H=_P(__file__).resolve().parent; sys.path[:0]=[str(_H.parents[2]),str(_H)]
from dataclasses import replace
from functools import lru_cache
from math import pi, sin, cos
import numpy as np, cairocffi as cr
from scipy.interpolate import PchipInterpolator
import building as B, scenes as X, timing
from scenes import at, P, chor, rak, sad, ins, cop, nus, tan, smoke
from stickman import stick
from stickman.film import keep
from stickman.geom import mat
from stickman.lettering import caption
from stickman.render import Card
from stickman.stage import Stage
SOUND=str(_H/'mix.wav'); N0=3  # lines of the opening
V=timing.load(); HA=[a for a,_ in V.lines][:N0]; HZ=[b for _,b in V.lines][:N0]; A=[a for a,_ in V.lines][N0:]; Z=[b for _,b in V.lines][N0:]
SECONDS=round(Z[-1]+1.9,2)
def w(word,line): return next(a for a,_,x,i in V.words if i==line+N0 and word in x)
KH=[x[0] for x in V.words if x[3]==0]; KN=[x[0] for x in V.words if x[3]==20+N0]; OPEN=A[21]+.12

# ---- camera: (second, room, eye, aim, lens). Two keys on one place are a slow push; between places it glides.
C=[]
def k(t,room,eye,aim,f):
    if room: e,a=at(room,*(eye[0],eye[2],eye[1])),at(room,*(aim[0],aim[2],aim[1]))
    else: e,a=eye,aim
    C.append((t,e,a,f))
k(0,"chor",(.75,1.50,2.7),(-.80,1.30,-.80),41)
k(HA[1],"chor",(.60,1.50,2.2),(-.42,1.34,-.80),39)
k(HZ[1]+.05,"chor",(.34,1.50,1.30),(-.24,1.43,-.80),35)
k(HA[2]+.42,"chor",(-.62,1.76,1.15),(-.86,1.80,-3.1),21)
k(HZ[2]+.10,"chor",(-.70,1.78,.75),(-.86,1.80,-3.1),20)
k(A[0]+.45,"chor",(.58,1.52,1.25),(.22,1.36,-1.9),33)
k(Z[0]-.02,"chor",(.48,1.56,1.60),(.16,1.40,-1.9),33)
k(A[1]+.35,"chor",(.50,1.68,1.25),(.40,1.66,-3.1),33)
k(Z[1]+.02,"chor",(.58,1.68,.90),(.43,1.66,-3.1),33)
k(A[2]+.75,"chor",(-.30,1.62,3.0),(.02,1.32,-1.9),36)
k(w("আপনার",3)+.12,"chor",(-.12,1.58,2.35),(.0,1.36,-1.9),36)
k(w("হ্যাক",3)+.18,"rakib",(.55,1.22,2.7),(.0,1.32,-1.6),37)
k(A[4]+.2,"rakib",(.42,1.32,2.3),(.05,1.34,-1.6),36)
k(w("পিনও",4)+.1,"rakib",(.16,1.66,2.15),(.50,1.46,-1.6),36)
k(Z[4]+.10,"rakib",(.16,1.66,2.05),(.50,1.46,-1.6),36)
k(A[5]+.50,"nusrat",(-.35,1.46,3.2),(.28,1.32,-1.7),39)
k(Z[6]+.02,"nusrat",(-.05,1.50,2.35),(.16,1.38,-1.7),37)
k(A[7]+.55,"tanvir",(-.55,2.05,2.9),(.12,1.20,-1.6),40)
k(Z[8]+.05,"tanvir",(-.05,1.62,2.25),(.10,1.36,-1.7),37)
k(A[9]+.62,"mim",(.45,2.05,2.3),(-.26,.98,-1.6),41)
k(Z[9]+.05,"mim",(.15,1.90,1.85),(-.32,1.00,-1.6),40)
k(A[10]+.62,"sadia",(-.30,1.36,2.9),(.10,1.26,-2.0),37)
k(Z[12],"sadia",(-.02,1.52,2.05),(.04,1.30,-2.0),36)
k(Z[13]+.02,"sadia",(.10,1.54,2.05),(-.02,1.31,-2.0),37)
k(A[14]+1.0,"sadia",(1.42,1.62,1.75),(-.62,1.34,-2.0),50)
k(Z[14],"sadia",(1.50,1.62,1.70),(-.70,1.34,-2.0),50)
k(A[15]+.80,None,(1.0,5.4,14.6),(-.1,4.85,-1.2),39)
k(Z[15]-.05,None,(.8,5.5,14.3),(-.15,4.95,-1.2),39)
k(Z[15]+.62,"chor",(.10,1.60,2.9),(-.22,1.44,-1.9),37)
k(A[16]+.25,"chor",(.10,1.58,2.6),(-.16,1.42,-1.9),36)
k(Z[16],"chor",(.06,1.54,2.05),(-.02,1.38,-1.9),34)
k(Z[17],"chor",(.03,1.50,1.25),(.0,1.42,-1.9),33)
k(A[18]+.75,"stair",(.34,1.55,3.5),(.24,1.36,-1.0),37)
k(Z[19]-.25,"stair",(.42,1.53,2.35),(.42,1.42,-1.0),35)
k(KN[0]+.22,"stair",(1.08,1.62,6.0),(1.02,1.32,-.8),39)
k(KN[2]+.25,"stair",(1.10,1.62,5.7),(1.06,1.32,-.8),39)
k(OPEN+.75,"chor",(-.25,1.58,4.6),(-.42,1.30,-.8),40)
k(A[22]+.1,"chor",(-.30,1.56,4.0),(-.52,1.32,-.8),39)
k(w("সাইবার",22)+.2,"chor",(-.48,1.50,2.45),(-.60,1.38,-.6),36)
k(Z[22]+.05,"chor",(-.50,1.50,2.15),(-.60,1.40,-.6),36)
k(A[23]+.1,"chor",(-.20,1.54,3.2),(-.30,1.34,-.7),38)
k(A[24]+.35,"chor",(.10,1.54,2.3),(.10,1.38,-.7),36)
k(Z[24]+.1,"chor",(.12,1.54,2.1),(.12,1.40,-.7),36)
k(A[25]+.45,"chor",(-.40,1.52,2.6),(-.52,1.36,-.6),36)
k(Z[25],"chor",(-.46,1.51,2.15),(-.54,1.39,-.6),36)
k(w("আপনার",26),"rakib",(.02,1.56,3.6),(.02,1.34,-1.4),38)
k(Z[26]+.05,"rakib",(.02,1.54,2.75),(.03,1.38,-1.4),36)
k(A[27]+.75,None,(2.6,4.9,17.6),(-.6,5.25,-1.0),42)
k(SECONDS,None,(3.4,4.5,18.8),(-.8,5.40,-1.0),42)
T=[c[0] for c in C]; assert all(b>a for a,b in zip(T,T[1:])),[(a,b) for a,b in zip(T,T[1:]) if b<=a]
EYE=np.array([c[1] for c in C],float); AIM=np.array([c[2] for c in C],float)
# long glides go out in front of the house a little, so no wall or floor passes through the lens
tt,ee,aa,ff=[],[],[],[]
for i,c in enumerate(C):
    if i:
        d=np.linalg.norm(EYE[i,:2]-EYE[i-1,:2])
        if 2.2<d<5 and T[i]-T[i-1]<2 and min(EYE[i,2],EYE[i-1,2])<5:
            m=(T[i]+T[i-1])/2; e=(EYE[i]+EYE[i-1])/2; e[2]=max(EYE[i,2],EYE[i-1,2])+.55*min(1.6,d/2.6); tt.append(m);ee.append(e);aa.append((AIM[i]+AIM[i-1])/2);ff.append((c[3]+C[i-1][3])/2+1)
    tt.append(c[0]);ee.append(EYE[i]);aa.append(AIM[i]);ff.append(c[3])
PE,PA,PF=(PchipInterpolator(tt,np.array(q,float)) for q in(ee,aa,ff))
# a hand holds it: rounding of the corners of the path
G=np.exp(-.5*np.linspace(-2,2,9)**2); G/=G.sum(); W=np.linspace(-.10,.10,9)
def camera(t):
    q=np.clip(t+W,0,SECONDS); e=G@PE(q); a=G@PA(q); f=float(G@PF(q))
    b=np.array([sin(t*.9),sin(t*1.3+1)*.7,0])*.006
    return tuple(e+b),tuple(a+b*.4),f

# ---- drawn extras
@lru_cache(None)
def ring():
    s=cr.ImageSurface(cr.FORMAT_ARGB32,300,360);c=cr.Context(s); r=np.random.default_rng(3)
    for off,wd in((0,13),(7,8)):
        c.save();c.translate(150+off,180-off);c.scale(1,1.2);th=np.linspace(-.6,6.1,60);R=118+4*np.sin(th*2.3+off)
        for i,(a,q) in enumerate(zip(th,R)): (c.line_to if i else c.move_to)(q*cos(a),q*sin(a))
        c.restore();c.set_line_width(wd);c.set_line_cap(cr.LINE_CAP_ROUND);c.set_source_rgba(.88,.10,.10,1);c.stroke()
    s.flush();a=np.frombuffer(s.get_data(),"u1").reshape(360,300,4);return a[:,:,[2,1,0,3]].copy()
@lru_cache(None)
def word(t,c="ffd94a"): return caption(t,c)
PH=dict(rakib=(-.10,1.90,.10),nusrat=(.42,1.98,-.06),tanvir=(.94,1.90,.05),mim=(.10,1.45,-.05),sadia=(.76,1.44,.07))
def say(s,room,text,x,y,z,size,t0,t,tilt=0,c="ffd94a",dur=.9):
    u=(t-t0)
    if 0<=u<dur:
        g=min(1,u/.10)*(1+.18*max(0,1-u/.22)) ; pic=word(text,c); h=size*g; s.cards.append(Card(pic,at(room,x,z,y+.10*u),(h*pic.shape[1]/pic.shape[0],h),0,shadow=False,tilt=tilt,contact=0,name=text+str(t0)))
def shake(p,h,k=1): return replace(p,x=p.x+.007*k*sin(h*47),roll=p.roll+.014*k*sin(h*39+1))
def talk(i,t): return V.lips(t) if A[i]-.05<=t<=Z[i]+.08 else None
def ease(a,b,t): u=float(np.clip((t-a)/(b-a),0,1)); return u*u*(3-2*u)
act=stick.act; snap=stick.snap
HOOK=HA[2]+.52
def wh(word,line=1): return next(a for a,_,x,i in V.words if i==line and word in x)
def hour(t):
    """Minutes on the thief's clock: back forty at the start, forward forty in the middle."""
    a=ease(HA[2]+.10,HZ[2]+.10,t); b=ease(Z[15]-.2,A[16]+.15,t); end=ease(A[16]+.15,OPEN,t)
    return 580-40*a-720*0*a+39*b+end
def spin(t): return ease(HA[2]+.10,HZ[2]+.10,t),ease(Z[15]-.2,A[16]+.15,t)
def fly(kit,s,name,p0,v,t0,t,floor,turn=9.0,g=6.5,life=1.6,bounce=.35):
    """A thrown thing: falls, bounces a little, comes to rest."""
    u=t-t0
    if u<0 or u>life: return
    y,vy,q=p0[1],v[1],u; x=p0[0]+v[0]*u; z=p0[2]+v[2]*u; n=0
    while n<4:
        T_=(vy+np.sqrt(max(0,vy*vy+2*g*(y-floor))))/g
        if q<T_: y=y+vy*q-.5*g*q*q; break
        q-=T_; y=floor; vy=bounce*np.sqrt(max(0,vy*vy+0))+bounce*g*T_*.5; n+=1
    s.items.append((kit[name],mat((x,max(floor,y),z),turn*u,turn*.7*u,turn*.5*u),(1,1,1)))

# ---- people
def thief(s,t,h):
    if t<HOOK:  # the very first picture: he backs away from the door
        x=-.62+.42*ease(KH[0]+.05,KH[2]+.3,t); hop=sum(.07*sin(pi*float(np.clip((t-k)/.22,0,1))) for k in KH)
        f=replace(chor["fear"],turn=-.55,prop="")
        p=act(h,(0,replace(chor["sweat"],turn=-.5,prop="",hr=(.30,-.10),hl=(-.30,-.10),gaze=(-.8,0))),(KH[0]+.02,f),(KH[1]+.02,replace(f,hl=(-.46,.32),hr=(.46,.30))),(KH[2]+.02,replace(f,hl=(-.22,.34),hr=(.24,.34),mouth="teeth")),(HA[1]-.1,replace(f,mouth="teeth",hl=(-.12,.02),hr=(.12,.02),lids=.05,nod=-.05)),(wh("জানলে")-.05,replace(f,turn=.10,gaze=(.1,0),mouth="sad",hl=(-.12,.02),hr=(.12,.02),eyes="dot")),(wh("ফোন")-.05,replace(chor["caught"],turn=.05,tear=0,sweat=1,hl=(-.24,.34),hr=(.26,.34),nod=-.1)))
        a_=at("chor",x,-.70); s.person("chor",p,(a_[0],a_[1]+hop,a_[2])); return
    if t<A[2]+.05 or A[2]+.05<=t<OPEN-1.4:
        # steps aside for the board, then comes back to the desk
        a=ease(Z[0]+.05,A[1]+.35,t)-ease(Z[1]-.05,A[2]+.55,t); x=B_X-.98*a; z=-1.72+.34*float(np.clip((-(x)-.45)/.3,0,1))
        moving=(Z[0]+.05<t<A[1]+.35) or (Z[1]-.05<t<A[2]+.55)
        point=P(turn=.55,mouth="grin",brow=-.6,lids=.3,hr=(.52,.12),hl=(-.30,-.28),gaze=(.8,.3))
        open_=replace(chor["plan"],nod=.05,gaze=(.1,.1),mouth="smile")
        ring_=replace(chor["lie"],mouth="flat",hl=(-.30,-.28),gaze=(-.5,.1),brow=-.2)
        lie=replace(chor["lie"],turn=.18,lean=.05)
        p=act(h,(0,open_),(w("পাঁচটা",0),chor["plan"]),(A[1]+.05,point),(A[2]+.45,replace(chor["plan"],prop="")),(w("অফিসার",2),replace(ring_,prop="",hr=(.06,-.10),hl=(-.06,-.12),mouth="smile",nod=.15)),(w("ফোন",2)-.1,ring_),(A[3]-.05,lie),(w("কোডটা",3),replace(lie,hl=(-.52,-.06),lean=.08,brow=-.7)),
              (Z[3]+1.5,chor["joy"]),(A[12],chor["bored"]),(A[15],chor["bored"]),(Z[15]+.15,replace(chor["bored"],roll=.10,hl=(-.20,.16),mouth="o",open=.3,lids=.7)),(Z[15]+.62,replace(chor["bored"],roll=-.08,hl=(-.10,-.06),lids=.55,mouth="teeth",sweat=.6)),(Z[15]+1.02,replace(chor["bored"],roll=.06,hl=(-.26,.30),lids=.2,mouth="sad",brow=.7,sweat=.9)),(A[16]-.1,replace(chor["sweat"],hl=(-.30,-.30),eyes="dot",sweat=.7)),(w("ঘামছে,",16)+.1,chor["sweat"]),(w("লোভে",16),replace(chor["joy"],eyes="dot",mouth="grin",sweat=1,brow=.5,lids=.1,lift=.4)),(A[17]-.1,chor["beg"]),(Z[17]+.1,replace(chor["beg"],mouth="smile",brow=.2,lift=.7)))
        if moving: q=stick.walk(h,P(mouth=p.mouth,brow=p.brow,lids=p.lids),rate=2.4,stride=.24,turn=-.7 if t<A[1]+.4 else .7); p=q
        s.person("chor",p,at("chor",x,z),lips=talk(3,t) or talk(11,t) or talk(13,t) or talk(17,t))
        return
    # the door: freezes, creeps to it, is thrown back
    a=ease(KN[0]-.9,KN[1],t); x=-.02+(-.70)*a
    b=ease(OPEN+.06,OPEN+.40,t); x+=.92*b; hop=.22*sin(pi*b)
    z=-1.72+1.06*ease(KN[0]-.9,KN[0]-.1,t)
    z+=.30*ease(OPEN+.3,OPEN+.9,t)*(1-ease(OPEN+1.84,OPEN+2.29,t))  # steps forward while the constable passes behind
    p=act(h,(0,chor["beg"]),(KN[0]-.05,chor["fear"]),(KN[1]-.03,replace(chor["fear"],y=-.03)),(OPEN,replace(chor["fear"],hl=(-.46,.34),hr=(.46,.34),lean=.12)),(OPEN+.55,replace(chor["fear"],turn=-.5,mouth="teeth")),(A[22]+.4,replace(chor["caught"],tear=0,brow=.9)),(A[23],replace(chor["caught"],tear=0,mouth="o",open=.4)),(A[24]-.05,chor["caught"]),(w("কপাল",24)-.05,replace(chor["caught"],hr=(.22,.30),er=1,eyes="shut",mouth="sad")),(A[25],chor["caught"]),(A[27],replace(chor["caught"],mouth="teeth",tear=.6)))
    x0,y0,z0=at("chor",x,z); s.person("chor",p,(x0,y0+hop,z0))
    if t>A[24]-.1 and t<A[25]+.6:
        for i in range(9):
            u=((t*.9+i/9)%1); s.puffs.append((at("chor",x+.10*sin(i*2+t)*(.4+u),z+.06,1.72+.55*u),.05+.09*u,(.42,.40,.44),.55*(1-u)*ease(A[24]-.1,A[24]+.3,t)))
B_X=-.02

def police(s,t,h):
    go=OPEN+.10; D=dict(inspector=(.45,-.62,0,(-.66,-.55)),rahim=(-.78,-1.05,.24,(.92,-.86)),karim=(-.16,-1.15,.20,(-1.22,-.98)))
    if t<A[18]-1.2: return
    for n in("rahim","karim","inspector"):
        x,z,late,to=D[n]; a=at("stair",x,z); b=at("chor",*to); g=go+late; dur={"inspector":.62,"karim":.85,"rahim":1.55}[n]; u=float(np.clip((t-g)/dur,0,1)); via=at("chor",-1.62,-.62)
        q=np.array(a)+(np.array(via)-a)*min(1,u*2) if u<.5 else np.array(via)+(np.array(b)-via)*(u*2-1)
        if 0<u<1: p=stick.walk(h,P(brow=-.8,lids=.2,mouth="flat"),rate=2.6 if n=="rahim" else 3.4,stride=.36,turn=.85)
        elif n=="inspector":
            hit=any(0<=h-x<.10 for x in KN); knock=replace(ins["knock"],hr=(.60,.12) if hit else (.44,.20),lean=.10 if hit else .03)
            face=replace(ins["win"],turn=.05,gaze=(0,0),mouth="smile"); warn=replace(face,prop="",hr=(.40,.24),brow=-.1,lids=.1,mouth="smile")
            nod=replace(warn,nod=-.10,hr=(.42,.28))
            p=act(h,(0,ins["line"]),(w("আপনার",19)-.05,replace(ins["line"],turn=.75,brow=-.75,lids=.35)),(Z[19]+.02,knock),(go,knock),(A[22]-.1,replace(ins["win"],prop="",hr=(.44,-.08),turn=.6)),(w("নিজে,",22),replace(ins["win"],prop="",hr=(.26,.38),er=1.,turn=.12,gaze=(0,0),brow=-.2)),(w("ইন্সপেক্টর",22)-.1,replace(ins["win"],turn=.12,gaze=(0,0))),
                  (A[23],replace(ins["win"],prop="ladle",hr=(.42,.02),turn=.15,gaze=(0,0),brow=0,mouth="smile")),(A[24],replace(ins["win"],turn=.25)),(A[25]-.1,replace(warn)),(w("কখনো",25)-.05,nod),(w("না",25)-.1,warn),(A[26],replace(ins["win"],turn=.12,gaze=(0,0))))
            if Z[19]<t<go: p=replace(p,hr=knock.hr,lean=knock.lean)
        else:
            left=n=="karim"; p=replace(cop,turn=.7 if (t<go or left) else -.5,gaze=(.8 if (t<go or left) else -.8,0))
            if n=="rahim" and t>A[24]: p=replace(p,hl=(-.52,-.10),mouth="flat")
        s.person(n,p,tuple(q),lips=talk(19,t) if n=="inspector" else None)

def frame(kit,t):
    s=Stage(camera(t),t,hold=15.0); h=s.h; e,a,f=s.cam; wide=e[2]>9
    # the door and its shake
    u=float(np.clip((t-OPEN)/.30,0,1)); ang=-1.62*(1-(1-u)**3)+(.10*sin((t-OPEN-.3)*22)*np.exp(-(t-OPEN-.3)*7) if t>OPEN+.3 else 0)
    if t<OPEN: ang=-.012*sum(max(0,1-(t-x)/.12) for x in KH+KN if 0<=t-x<.12)
    hx,hy,hz=at("chor",-B.W/2-.05,-1.04); s.items.append((kit["door"],mat((hx,hy,hz),-ang),(1,1,1)))
    thief(s,t,h); police(s,t,h)
    r=np.random.default_rng(5)
    # the clock in his room tells the time; it races when time is skipped
    if abs(a[0]+1.8)<4 and a[1]>4:
        m_=hour(t); q1,q2=spin(t); c_=at("chor",-.86,-B.D+.085,1.80)
        s.items+=[(kit["hand_h"],mat(c_,0,0,-m_/720*2*pi),(1,1,1)),(kit["hand_m"],mat(c_,0,0,-m_/60*2*pi+(q1*3-q2*4)*2*pi),(1,1,1))]
    # noodle cups pile up while he waits
    for i in range(6):
        t0=Z[15]+.05+.19*i; q=t-t0
        if 0<q and t<OPEN+4 or (t>=OPEN+4):
            if q<0: continue
            g=min(1,q/.09)*(1+.25*max(0,1-q/.2)); x,z,y=((.16,-1.36,.78),(.30,-1.30,.78),(.44,-1.38,.78),(.23,-1.33,.91),(.37,-1.34,.91),(.30,-1.33,1.04))[i]; M=mat(at("chor",x,z,y),i*1.3)@np.diag([g,g,g,1]); s.items.append((kit["cup"],M,(1,1,1)))
    # dust jumps off the door at the first knocks
    for k_ in KH:
        if 0<=t-k_<.4:
            for i in range(5): u_=(t-k_)/.4; s.puffs.append((at("chor",-1.60+.22*u_,-.25-.18*i,.5+.32*i),.05+.08*u_,(.9,.85,.75),.45*(1-u_)))
    # popcorn when Rakib hears the news
    t0=w("হ্যাক",3)+.10
    if 0<=t-t0<2.2:
        for i in range(22):
            v=(r.uniform(-1.1,1.1),r.uniform(1.5,3.1),r.uniform(-.1,.9)); p0=at("rakib",-.30+r.uniform(-.08,.08),-1.0,.95); fly(kit,s,"corn",p0,v,t0+.012*i,t,at("rakib",0,0,.02)[1],8,life=2.2)
    # Tanvir turns the wallet over: one coin
    t0=w("তেরো",8)+.05
    if 0<=t-t0<2.4: fly(kit,s,"coin",at("tanvir",.52,-.90,1.10),(.05,.5,.35),t0,t,at("tanvir",0,0,.05)[1],7,life=2.4,bounce=.45)
    # the last alarm clock comes to wake Mim up
    t0=A[9]+.35; hit=A[9]+1.18
    if t0-1<t<hit+1.0:
        if t<hit:
            u_=max(0,t-t0); x=.62-.62*min(1,u_/(hit-t0)); s.items.append((kit["alarm"],mat(at("mim",x,-1.18,.98+.11*abs(sin(u_*14))),.0,0,.22*sin(u_*28)),(1.15,1.15,1.15)))
        else: fly(kit,s,"alarm",at("mim",.0,-1.10,1.02),(2.6,2.4,.3),hit,t,at("mim",0,0,.05)[1],8,life=1.0)
    # curry leaps in the pan
    for n_,t0 in enumerate((w("পুড়ে",14)-.15,Z[14]+.15)):
        for i in range(9):
            q=(t-t0-.02*i)/.62
            if 0<=q<1: s.items.append((kit[f"bit{i%3}"],mat(at("sadia",.72+r.uniform(-.10,.10)*(1+q),-2.62+r.uniform(-.06,.06),1.12+(.42+.25*r.random())*4*q*(1-q)),q*6,q*5),(1,1,1)))
    # papers fly off the desk when the door bursts open
    t0=OPEN+.32
    if 0<=t-t0<6:
        for i in range(12):
            u_=min(1.7+.3*r.random(),t-t0-.02*i); vx,vz=r.uniform(-.75,.75),r.uniform(.0,.05); f0=r.uniform(0,6)
            if u_>0:
                y=.85+1.5*u_-.95*u_*u_; low=.012+.002*i; ang_=(f0+u_*5 if y>low else f0); s.items.append((kit["paper"],mat(at("chor",.1+.8*r.uniform(-.8,.8)+vx*u_,-.80+vz*u_,max(low,y)),f0+u_*2,pi/2 if y<=low else ang_),(1,1,1)))
    # rings on the photos as the names are said
    if A[1]-.1<t and abs(a[0]+1.8)<3 and a[1]>6:
        for n,name in(("rakib","রাকিব"),("nusrat","নুসরাত"),("tanvir","তানভীর"),("mim","মিম"),("sadia","সাদিয়া")):
            t0=w(name,1)+(.12 if n=="sadia" else 0); q=t-t0
            if q>0:
                x,y,r=PH[n]; g=(1+.55*max(0,1-q/.13)); s.cards.append(Card(ring(),at("chor",x,-B.D+.13,y-.24*g),(.40*g,.48*g),0,yaw=0,shadow=False,contact=0,tilt=r,name="ring"+n))
    # Rakib
    worry=P(turn=-.12,mouth="sad",brow=1,lids=.06,lift=.35,sweat=.7,prop="call",hr=(.37,.22),hl=(-.25,.30),gaze=(-.2,.1))
    R=act(h,(0,rak["idle"]),(w("আপনার",3)-.4,replace(rak["idle"],prop="call",hr=(.37,.22),hl=(-.28,-.30),mouth="smile")),(w("হ্যাক",3)+.02,worry),(w("কোডটা",3)-.05,replace(worry,gaze=(.5,.45),mouth="flat")),(A[4]-.05,replace(rak["give"],eyes="dot",mouth="smile",lids=.1,brow=.4)),(w("দিলই",4),rak["give"]),(w("পিনও",4)-.1,replace(rak["give"],hl=(-.20,-.46),turn=.55,gaze=(.8,.5),eyes="dot",mouth="grin")),(Z[4]+.8,rak["give"]),
          (A[26]-.6,replace(rak["give"],prop="",hr=(.30,-.46),hl=(-.30,-.46),eyes="dot",mouth="smile",turn=0)),(w("কোন",26),replace(rak["give"],prop="",turn=0,hl=(-.48,-.10),hr=(.48,-.10),eyes="dot",mouth="smile",brow=.6,lift=.4)),(w("রাকিব",26)-.03,replace(rak["give"],prop="",turn=0,hr=(.10,-.16),hl=(-.44,.20),eyes="happy",mouth="grin")))
    if A[27]-.1<h: R=replace(rak["give"],prop="",turn=0,hl=(-.46,.30+.07*sin(h*11)),hr=(.46,.30-.07*sin(h*11)))
    jump=.20*sin(pi*float(np.clip((t-w("হ্যাক",3)-.06)/.36,0,1)))
    s.person("rakib",R,at("rakib",.02+.26*ease(A[4]-.1,w("সাথে",4),t)*(t<A[26]-1),-1.12,jump))
    # Nusrat
    q=nus; pose=replace(q,mouth="o",open=.5,roll=.04,turn=-.1,hl=(-.40,.02),gaze=(0,0))
    N=act(h,(0,q),(A[6]-.08,replace(q,hl=(-.46,.14),turn=.0,roll=0,gaze=(0,0),brow=-.3)),(w("আগে",6),q),(w("পোস্ট",6)-.05,replace(q,roll=.10,turn=-.2,hl=(-.20,.30),eyes="happy")),(Z[6]+.3,q))
    if h>A[27]-.1: N=replace(q,hl=(-.46,.30+.07*sin(h*12)),eyes="happy",mouth="grin")
    n_=ease(A[5]-.15,A[5]+.62,t) if t<A[8] else 1
    if A[5]-.15<t<A[5]+.62: N=stick.walk(h,P(mouth="smile"),rate=2.4,stride=.26,turn=-.7)
    s.person("nusrat",N,at("nusrat",.08+.85*(1-n_),-1.10),lips=talk(6,t))
    fl=t-(Z[6]-.06)
    if 0<=fl<.25 or any(0<=t-(w("পোস্ট",6)+d)<.12 for d in(0,)): s.puffs.append((at("nusrat",.52,-.9,1.45),.45,(1,1,1),.55*max(0,1-abs(fl)/.25)))
    if A[6]<t<Z[6]+.9:  # hearts and likes leave the phone
        for i in range(6):
            t0=w("ফেসবুকে",6)+.17*i; say(s,"nusrat","♥" if False else "+১",(.34,.78,.52,.92,.42,.70)[i],(1.50,1.62,1.86,1.95,2.10,1.76)[i],-1.0,.10,t0,t,c="ff9cc4",dur=.75)
    # Tanvir
    g=act(h,(0,tan),(A[8]-.05,replace(tan,turn=0,gaze=(0,0),hl=(-.40,-.02),lids=.25)),(w("তেরো",8)-.05,replace(tan,hr=(.50,.06),roll=.03,gaze=(.8,-.6))),(w("আছে",8),replace(tan,gaze=(.6,-1),nod=-.15)),(w("পারলে",8)-.05,replace(tan,prop="",turn=.0,gaze=(0,0),hr=(.44,-.06),hl=(-.44,-.06),brow=1,mouth="smile",lids=.1)),(Z[8]+.3,tan))
    if h>A[27]-.1: g=replace(tan,hl=(-.48,.30+.07*sin(h*10)),mouth="smile")
    s.person("tanvir",g,at("tanvir",.08,-1.10),lips=talk(8,t))
    # Mim sleeps through all of it
    hit_=A[9]+1.18
    if A[7]<t<A[11] or wide or t>A[26]:
        X.T=t; m=len(s.cards); sw=ease(hit_-.12,hit_,t)-ease(hit_+.25,hit_+.6,t)
        X.mimi(s,snore=False,pose=P(turn=.05,mouth="o",open=.7,eyes="shut",hl=(-.15,-.56),hr=(.15+.45*sw,-.56+.50*sw)))
        for i in range(3):
            v=(t*.45+i/3)%1; z_=.10+.16*v; pic=word("z","dfe6ff"); s.cards.append(Card(pic,at("mim",-.80+.42*v+.05*sin(v*9),-1.15,1.10+.75*v),(z_*pic.shape[1]/pic.shape[0],z_),0,shadow=False,tilt=.25*sin(v*7+i),contact=0,name=f"z{i}{int(t*.45+i/3)}"))
        say(s,"mim","রিং রিং!",.12,1.46,-1.2,.17,A[9]+.45,t,.08,"ffd94a",.70)
    # Sadia
    if A[8]<t<A[18]:
        smoke(s)
        stir=lambda p:replace(p,hr=(.44+.05*cos(h*7),-.12+.03*sin(h*7)))
        c_=replace(sad["call"],turn=.05)
        S=act(h,(0,replace(sad["cook"],turn=.10)),(A[10]+.15,replace(c_,mouth="flat")),(A[12]-.1,replace(c_,gaze=(0,0),brow=-.2)),(w("এক",12)-.1,replace(c_,brow=-.6,lids=.38,gaze=(-.6,0))),(A[13],replace(c_,lift=.3,gaze=(.4,.3))),(A[14]-.05,replace(c_,turn=.12,gaze=(.6,0),brow=.2)),(w("তরকারি",14)-.05,replace(sad["cook"],turn=.12,gaze=(0,0))))
        if t>w("তরকারি",14)+.2: S=stir(S)
        s.person("sadia",S,at("sadia",.0,-1.72),lips=talk(12,t) or talk(14,t))
    # sound words
    for i,x in enumerate(KH): say(s,"chor","ঠক!",(-.98,-.95,-.66)[i],(1.98,1.72,2.10)[i],-.40,.24,x,t,(-.12,.10,-.05)[i],dur=.62)
    for i,x in enumerate(KN): say(s,"stair","ঠক!",(.62,.86,.74)[i],(1.95,1.72,2.12)[i],-.25,.26,x,t,(-.12,.10,-.04)[i],dur=.62)
    if OPEN<t<OPEN+.5:
        for i in range(12):
            u=(t-OPEN)/.5; c=i*pi/6; s.puffs.append((at("chor",-1.55+.7*u*abs(cos(c)),-.5+.3*u*sin(c),.12+.5*u*abs(sin(c))),.08+.16*u,(.95,.90,.82),.6*(1-u)))
    F=s.frame(WORDS,SECONDS,lens=.20 if not wide else 0,low=.80 if wide else .775); F.ink=1.0-.65*float(np.clip((e[2]-2.9)/2.6,0,1))
    if t>SECONDS-.35: F.fade=float(np.clip((t-SECONDS+.35)/.35,0,1))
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
def build(): return B.build()
def load():
    kit=keep("names",B.build,B); kit["world"].mood=B.MOOD; return kit
DUSK=replace(B.MOOD,sky_horizon=(1.25,.62,.34),sky_zenith=(.30,.26,.62),sky_glow=(.50,.24,.12),cloud_lit=(1.15,.62,.50),cloud_shade=(.42,.28,.46),sky_color=(.34,.30,.50),bounce=(.20,.15,.17),fog=(.40,.26,.36))
def world(kit,t):
    q=round((1-ease(A[15]+.55,Z[15]+.30,t))*14)/14; m=B.MOOD
    if q>0:
        f={n:tuple(np.array(getattr(m,n))*(1-q)+np.array(getattr(DUSK,n))*q) for n in("sky_horizon","sky_zenith","sky_glow","cloud_lit","cloud_shade","sky_color","bounce","fog")}; m=replace(m,**{n:tuple(float(x) for x in v) for n,v in f.items()})
    kit["world"].mood=m; return kit["world"]
