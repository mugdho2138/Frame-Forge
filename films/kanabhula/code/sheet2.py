"""The second film of Kanabhula (scenes 5 to 8) as pictures: python sheet2.py [names] [--small] | python sheet2.py pages
What the first film taught: one calm camera a scene (it comes at most a tenth nearer), no cut inside a talk, whoever is in the
scene stays in the picture, both hands in sight, the caption low inside a full 16:9 picture."""
from fix import *; from shots import TORCH as _T; import film1 as F1; from film1 import up_, ax, put, D2
S2=RS.parent/"film2"; S2.mkdir(exist_ok=True); SM=[False]
def body(at,e,face,n=(-98,-102),f=(-76,-84),**k): return up_(at,np.array(e),face,n,f,**k)
def one(name,at,e,look,light,face=60,n=(-98,-102),f=(-76,-84),px=2600,glow=.8,S=None): return person(name,S or body(at,e,face,n,f),look,at,px,light,glow)
def lit(p,sh,e,at,fov,fo,**k): return replace(p,sheets=sh,eye=tuple(e),at=tuple(at),fov=fov,focus=fo,**k)
# ==== 5. the road: one camera beside the two of them, 2.95 m and never nearer than 2.7 =================================
HB,SB=(.93,.440,-2.46),(2.02,-.02,-2.40)
def road(u,sl,hl,hn=(-97,-100),hf=(-74,-84),sn=(-98,-102),sf=(-74,-82),face=112):
    e=(2.62-.05*u,1.40,.72-.27*u); a=(1.50,1.15,-2.45); p=ROAD(); h=person("helper",body(HB,e,60,hn,hf),hl,HB,2400,HELL,.88); s=one("sajib",SB,e,sl,BUSL,face,sn,sf,2700,.80); return lit(p,[h,s],e,a,42,D2(e,SB))
def a01():
    p=ROAD(); e=(3.05,1.55,4.1); a=(2.30,-.02,-1.9); h=one("helper",HB,e,P_(mouth="flat",brow=.2,gaze=(.5,-.2)),HELL,60,(-97,-100),(-74,-84),1300,.88); s=one("sajib",a,e,P_(mouth="flat",brow=.3,gaze=(-.4,.1)),BUSL,112,px=1400,glow=.80); return lit(p,[h,s],e,(1.35,1.28,-3.0),47,6)
def a02(): return road(0,P_(mouth="flat",brow=.25,gaze=(-.6,.2)),P_(mouth="e",brow=.5,gaze=(.55,-.25)))
def a03(): return road(.25,P_(mouth="e",brow=.45,lids=.16,gaze=(-.55,.2)),P_(mouth="flat",brow=.4,gaze=(.55,-.25)))
def a04(): return road(.5,P_(mouth="flat",brow=.35,gaze=(-.55,.25)),P_(mouth="o",brow=.75,lift=.15,gaze=(.5,-.2)))
def a05(): return road(.75,P_(mouth="flat",brow=.55,lift=.1,gaze=(-.55,.25)),P_(mouth="a",brow=.95,eyes="wide",lift=.3,gaze=(.40,-.10)),hf=(-60,62))
def a09():
    p=road(.85,P_(mouth="flat",brow=.65,lift=.15,gaze=(-.55,.25)),P_(mouth="o",brow=.95,eyes="wide",lift=.3,gaze=(.45,-.15))); e=(2.62-.05*.85,1.40,.72-.27*.85); SEEN.pop(0)
    h=person("helper",M.reach(body(HB,e,60,(-97,-100),(-74,-84)),None,(.30,1.17,98)),P_(mouth="o",brow=.95,eyes="wide",lift=.3,gaze=(.45,-.15)),HB,2400,HELL,.88); return replace(p,sheets=[h,p.sheets[1]])
def a06(): return road(1,P_(mouth="grin",brow=.15,lids=.10,gaze=(-.45,.25)),P_(mouth="flat",brow=.6,gaze=(.5,-.25)),sf=(-58,10))
RA=(1.66,.03,.30)
def off(torch,look,face=40,n=(-98,-102),f=(-70,-78)):
    p=ROAD(False); e=(1.35,1.24,3.55); at=(1.22,1.04,-1.2)
    if not torch: return lit(p,[one("sajib",RA,e,look,replace(_T,key_c=(.55,.44,.40),amb=(.24,.27,.36)),face,n,f,2600,.95)],e,at,43,3.3,fog=.075,lamps=[p.lamps[0],p.lamps[1]])
    S=M.reach(body(RA,e,face,n,f),(.42,.90,-13),None); s=person("sajib",S,replace(look,prop="torch"),RA,2600,_T,.78); return lit(p,[s],e,at,43,3.3,fog=.085,lamps=[p.lamps[0],replace(p.lamps[1],color=tuple(.35*q for q in p.lamps[1].color)),*beam(RA,S,e,-13,.10,13,.8)])
def a07(): return off(False,P_(mouth="flat",brow=.35,gaze=(-.75,.1)),112)
def a08(): return off(True,P_(mouth="smile",brow=.25,lids=.08,gaze=(.55,-.1)))
# ==== 6. father's voice: he walks, the camera walks beside him, and the land goes by =================================
# One long field, x runs the way he goes: road bank -13, straw stack -6, row of date palms 1 to 9, bare paddy 10 to 17, reeds and a
# leafless tree 19 to 27, wet mud after that. He keeps to the ail, the raised path, as people do at night.
import places as PC
AIL=lambda x:-1.5+.10*np.sin(x*.45)
def landheight():
    H=Hills(3); prof=lambda d:.15*np.exp(-(np.abs(d)/.50)**3.2)
    return lambda x,z:prof(z-AIL(x))*(1+.25*(H(x,z,.02)-.5))+(H(x,z,.007)-.5)*.10+(H(x,z,.05,1)-.5)*.055+(H(x,z,.22,2)-.5)*.022+1.15*np.clip((-9.4-x)/3.4,0,1)**1.3,H
LAND=landheight(); gy=lambda x,z=None:float(LAND[0](np.array(float(x)),np.array(float(AIL(x) if z is None else z))))
def land(cx):
    def f():
        h,H=LAND; N=PC.N; q=q_(); eye=np.array([cx,1.3,1.8]); dd=lambda x,z:z-AIL(x)
        def mask(x,z,y): d=np.abs(dd(x,z)); e=np.exp(-(d/.66)**4); p=np.exp(-(d/.18)**4); return np.clip(e*(1-.75*p)*.75+.16*H(x,z,.03,1)+.10,0,1)*(1-.85*p),np.clip(.34-.2*e+.3*p,0,1),p
        ms=[terrain(h,mask,(cx+.4,-.4),4.2,95,int(950*q))]; r=np.random.default_rng(5); gx,gz=np.meshgrid(np.arange(cx-15,cx+15,.205),np.arange(-20,3.4,.185)); x=gx.ravel()+r.normal(0,.022,gx.size); z=gz.ravel()+r.normal(0,.022,gx.size); k=(np.abs(dd(x,z))>.62)&(r.random(len(x))>.06)&(np.hypot(x-eye[0],z-eye[2])>.9)&(x>-9.6)&((x<18.6)|(r.random(len(x))<.25)); x,z=x[k],z[k]; n=len(x)
        t=np.clip(1+r.normal(0,.13,(n,1))+r.normal(0,.03,(n,3)),.5,1.5); ms+=split(rows(x,h(x,z),z,np.stack([r.uniform(0,6.3,n),r.uniform(.75,1.2,n)],1),t,r.normal(0,.10,(n,2))),CL(),6.5,eye); G=TF(green=("56612f","6f7840","858450","474f2a","9a8e58"))
        x,z,ys,t,r=scatter(15000,7,(cx-9,cx+9,-2.4,-.6),lambda x,z,r:(np.abs(dd(x,z))<.70)&(np.abs(dd(x,z))>.15+.10*r.random(len(x))),(.5,1.2)); ms+=split(rows(x,h(x,z),z,ys,t,r.normal(0,.12,(len(x),2))),G,5,eye)
        if cx<-6: x,z,ys,t,r=scatter(15000,11,(-20,-8.4,-14,2.6),lambda x,z,r:np.abs(dd(x,z))>.35,(.6,1.5)); ms+=split(rows(x,h(x,z),z,ys,t,r.normal(0,.12,(len(x),2))),G,5,eye)
        if cx>12:
            x,z,ys,t,r=scatter(9000,23,(18.4,31,-13,-3.2),lambda x,z,r:(np.abs(dd(x,z))>.95)&(H(x,z,.02,1)>.50),(4.6,8.5)); ms+=split(rows(x,h(x,z),z,ys,t*np.array([1.12,1.0,.80]),r.normal(0,.16,(len(x),2))),G,5,eye)
        put=lambda x,z,a,s=1.0:[x,h(np.array(x),np.array(z))-.05,z,a,s,1,1,1,0,0]; near=lambda P:[p for p in P if abs(p[0]-cx)<17]
        def add(m,P): P=near(P); ms.extend([m().done(P)] if P else [])
        add(lambda:N.straw_stack(1),[put(-6.9,-5.0,.4,.95)]); add(lambda:N.straw_stack(2),[put(16.6,-9.5,1.4,.8)])
        add(lambda:N.date_palm(1,5.6,54,False,.45),[put(1.4,-4.4,2.4),put(6.4,-3.9,.9,1.05)]); add(lambda:N.date_palm(2,4.6,46,False,-.5),[put(3.9,-5.6,.6,1.1),put(9.0,-6.0,1.9)]); add(lambda:N.date_palm(3,5.0,48,False,.2),[put(1.25,-.12,2.2)])
        add(lambda:N.trunk_tree(3,7.5,15000,4.0,(.09,.17),stem=.20),[put(22.9,-5.2,.8)]); add(lambda:N.trunk_tree(9,6.0,14000,3.8,(.09,.17),stem=.16),[put(-14.6,-5.2,.6),put(-18.2,-3.4,2.0)])
        r=np.random.default_rng(4); K=[N.trunk_tree(3,8.5,17000,4.2,(.09,.17),stem=.20),N.trunk_tree(9,6.0,14000,3.8,(.09,.17),stem=.12),N.bamboo(7,20,9.0),N.date_palm(4,6.8,30,False,.6)]; n=150; X=r.uniform(-50,80,n); Z=-r.uniform(28,48,n); R=np.stack([X,0*X-.1,Z,r.uniform(0,6.3,n),r.uniform(.8,1.3,n),.55+0*X,.53+0*X,.57+0*X,0*X,0*X],1); ms.extend(k.done(R[i::4][np.abs(R[i::4][:,0]-cx)<38]) for i,k in enumerate(K))
        return Place(ms,[MOON],[],tuple(eye),(cx,1,-1.5),41,dark_sky(),.9,0,1.0,.135,2.8,0,(.42,.58,.86),.017,None,.65,5.0,.35,2.5,dict(NIGHTFILM))
    return place(f"land{cx}",f)
def go_(i,ang=-26,near=(.35,.86),view=16,**k): return M.reach(B.stroll(i,view=view,**k),(*near,ang),None)
def out(cx,x,look,S=None,face=38,ang=-26,near=(.35,.86),f=(-74,-84),dist=3.25,lead=.55,fog=.135,k=.85,haze=1.8,cone=14,depth=.25,extra=(),xl=(),light=None,moon=None,glow=.76,torch=True,ey=1.34,px=2700,fov=41):
    """He at x on the ail, the camera level with him and always as far away; lead: free room in front of him."""
    p=land(cx); a=(x,gy(x)-.012,float(AIL(x))); y=a[1]; e=(x+lead*.9,y+ey,a[2]+dist); at=(x+lead,y+1.02,a[2]); S=S or body(a,e,face,(-98,-102),f); S=M.reach(S,(*near,ang),None) if torch else S
    s=person("sajib",S,replace(look,prop="torch") if torch else look,a,px,light or _T,glow); return lit(p,[*extra,s],e,at,fov,D2(e,a),fog=fog,lamps=[moon or MOON]+(beam(a,S,e,ang,depth,cone,k,haze) if torch and k else [])+list(xl))
def wall(x,k=1.0): y=gy(x); return [Lamp("spot",(x+.62,y+.95,AIL(x)+.08),(x+1.5,y+.86,AIL(x)+.4),tuple(k*q for q in(.60,.46,.27)),cone=80,soft=1,haze=1.25,blur=3,reach=4.5)]
def b01(): return out(-10.6,-11.2,P_(mouth="flat",brow=.35,gaze=(.55,-.35)),go_(8),fog=.20,k=.5,xl=wall(-11.2,.55))
def b12(): return out(-10.6,-9.4,P_(mouth="flat",brow=.80,lift=.2,gaze=(.75,.0)),f=(-30,8),fog=.36,k=0,near=(.33,.80),ang=-8,xl=wall(-9.4))
def b02(): return out(-6,-6.3,P_(mouth="flat",brow=.85,lift=.5,eyes="wide",gaze=(.90,.05)),face=42,ang=-34,near=(.30,.80),extra=[puff((-5.85,gy(-6.3)+1.18,AIL(-6.3)+.06),.26,.20,2)])
def b03():
    p=land(-6); y=gy(-4); o=(-6.2,y+.95,-1.1); return lit(p,[],(-4.9,y+1.36,1.5),(-2.2,y+1.0,-5),46,5,fog=.17,lamps=[MOON,Lamp("spot",o,(1.2,y+1.0,-5.2),(26,20,11.5),cone=13,soft=1,haze=1.25,blur=2,reach=10)])
def b04(): return out(-6,-5.0,P_(mouth="a",open=.5,brow=.75,lift=.3,gaze=(.80,.05)),go_(4,ang=-6,near=(.40,.92)),ang=-6,near=(.40,.92))
def b05():
    """From where the call comes: between the palms, he far off, his torch towards us."""
    p=land(0.5); x=-3.4; a=(x,gy(x)-.012,float(AIL(x))); e=(3.75,gy(3.7)+1.50,-1.15); S=M.reach(body(a,e,80,(-98,-102),(-76,-84)),(-.02,.90,-60),None); S=replace(S,wrn=(.10,.90)); S=M.reach(S,(.12,.90,-30),None); s=person("sajib",S,P_(mouth="flat",brow=.8,eyes="wide",lift=.35,gaze=(0,.05),prop="torch"),a,1500,_T,.66); h=(x+.25,a[1]+.94,a[2]-.27)
    return lit(p,[s],e,(x,a[1]+1.25,a[2]-.25),33,7,fog=.115,lamps=[MOON,Lamp("spot",h,(x+3.2,a[1]+.05,a[2]+.75),(24,18.5,10.6),cone=16,soft=.9,haze=1.5,blur=1.5,reach=12),Lamp("spot",(h[0],h[1]+.03,h[2]+.03),(x+.9,a[1],a[2]+.3),(1.5,1.12,.64),cone=62,soft=1,haze=.10,blur=3,reach=9)])
def b06(): return out(0.5,-.6,P_(mouth="smile",brow=.7,lift=.25,lids=.10,gaze=(.75,.05)),go_(10))
def b13(): return out(4,4.2,P_(mouth="smile",brow=.5,lift=.25,lids=.06,gaze=(.80,.05)),go_(22,ang=-20),ang=-20)
def flame(x,y,z,k=1.0): return Lamp("spot",(x,y,z),(x-.7,0,z+1.2),tuple(k*q for q in(3.4,2.0,.75)),cone=80,soft=1,haze=.9,blur=3,reach=8)
def b07():
    x=9.6; y=gy(x); o=(x+4.0,y+1.25,-5.2); S=M.reach(B.jog(.40,view=20,torch=True)[0],None,(.66,1.24,18)); return out(10,x,P_(mouth="shout",brow=.55,lift=.4,eyes="wide",gaze=(.75,.05)),S,ang=-20,near=(.40,.86),dist=3.9,lead=1.0,xl=[Lamp("spot",(o[0]+.2,o[1]+.6,o[2]-.6),(o[0]-.6,0,o[2]+1.2),(3.4,2.0,.75),cone=80,soft=1,haze=.10,blur=3,reach=8)],k=.75,haze=1.5,depth=.05,glow=.80)
def reachfor(on):
    x=14.4; y=gy(x); S=None; return out(14,x,P_(mouth="smile" if on else "flat",brow=.6 if on else .9,lift=.3,eyes="dot" if on else "wide",gaze=(.80,.1)),S,ang=-40,near=(.28,.74),f=(-30,14),face=36,k=.55,light=replace(_T,key=(.85,.10,.45),key_c=(1.05,.74,.40)) if on else None,xl=[Lamp("spot",(x+.9,y+1.7,-1.9),(x+.8,y,-1.2),(3.0,1.85,.72),cone=70,soft=1,haze=.12,blur=3,reach=6)] if on else [],glow=.78)
def b08(): return reachfor(True)
def b09(): return reachfor(False)
def b10(): return out(18,18.2,P_(mouth="flat",brow=.6,lids=.05,gaze=(.35,-.45)),go_(2,ang=-44,near=(.27,.76)),ang=-44,near=(.27,.76),k=.7)
def b14(): return out(18,19.4,P_(mouth="flat",brow=.95,lift=.1,gaze=(.10,-.10)),face=58,ang=-52,near=(.24,.72),k=.7)
def b15(): return out(22,21.4,P_(mouth="flat",brow=1.0,eyes="wide",lift=.35,gaze=(-.95,.05)),face=64,ang=-52,near=(.24,.72),k=.7,extra=[puff((21.85,gy(21.4)+1.16,AIL(21.4)+.06),.26,.20,4)])
def b11(): return out(25,25.6,P_(mouth="flat",brow=.85,lift=.15,gaze=(.80,-.1)),M.reach(B.stroll(16,view=16,swing=26),(.36,.88,-22),None),ang=-22,near=(.36,.88))
# ==== 7. the footprints ===============================================================================================
def mudland(): m=mud(MUDP(),(.9,-.4),1.9); y=lambda x,z:float(mud.ground(np.array([x]),np.array([z]))[0])-.05; m.insert(-1,PC.N.trunk_tree(3,7.5,15000,4.0,(.09,.17),stem=.20).done([[3.5,y(3.5,-6.8),-6.8,2.0,1,1,1,1,0,0]])); return m
MUDP=lambda:trail([(-2.0,-.84),(.1,-.82),(1.6,-.72),(3.4,-.5)],"shoe",off=0)
def mudman(S_,look,a0,e,at,fov,ang,P,key,extra=()):
    p=place("m1",lambda:NIGHTP(mudland())); a=(a0[0],pg(*a0)-.01,a0[1]); S=S_(a,e); s=person("sajib",S,replace(look,prop="torch"),a,2700,_T,.78); return lit(p,[s],e,at,fov,D2(e,a),lamps=[MOON,*beam(a,S,e,ang,.42,20,.42,1.1,far=2.0,reach=9),*extra])
def c01(): return mudman(lambda a,e:M.reach(body(a,e,34,(-98,-102),(-60,-42)),(.40,.84,-36),None),P_(mouth="shout",brow=.75,eyes="wide",lift=.3,gaze=(.78,.0)),(-.66,-1.02),(.55,1.60,2.05),(.50,.68,-.9),45,-35,MUDP(),"m1")
def c02():
    A=trail([(-2.0,-.84),(.1,-.82),(1.6,-.72),(3.4,-.5)],"shoe",off=0); return mudman(lambda a,e:M.reach(B.stroll(10,view=16),(.40,.82,-42),None),P_(mouth="flat",brow=.75,lids=.12,gaze=(.55,-.75)),(-.30,-1.0),(.62,1.62,1.95),(.62,.62,-.9),46,-38,A,"m1")
def c03():
    A=trail([(-1.9,.20),(2.3,-.20)],"shoe",off=0); C=trail([(-.05,.60),(.35,.46),(2.3,.24)],"shoe",off=.5); p=place("m3",lambda:NIGHTP(mud(A+C,(.3,.1),1.6))); L=[MOON,Lamp("spot",(-1.15,1.15,.75),(.60,0,.12),(17,13,7.6),cone=36,soft=.8,haze=.16,blur=2,reach=9),Lamp("spot",(.2,2.2,1.6),(.3,0,0),(.10,.14,.24),cone=60,soft=1,haze=0,blur=4,reach=8)]
    return lit(p,[],(.30,1.75,1.55),(.35,0,.06),44,2.9,lamps=L,fog=.09)
def c04(): return r40()
def still(look,x=-.45,ang=-50,near=(.24,.72),face=56,f=(-76,-84),n=(-98,-102),torch=True,dist=3.05,lead=.55,light=None,moon=None,glow=.78,k=.42,extra=()):
    """The same patch of mud, the same calm distance."""
    p=place("m1",lambda:NIGHTP(mudland())); a=(x,pg(x,-1.02)-.01,-1.02); e=(x+lead*.9,1.40,a[2]+dist); S=body(a,e,face,n,f); S=M.reach(S,(*near,ang),None) if torch else S; s=person("sajib",S,replace(look,prop="torch") if torch else look,a,2700,light or _T,glow)
    return lit(p,[*extra,s],e,(x+lead,.98,a[2]),41,D2(e,a),fog=.135,lamps=[moon or MOON]+(beam(a,S,e,ang,.42,20,k,1.1,far=2.0,reach=9) if torch and k else []))
def c05(): return still(P_(mouth="flat",brow=.9,lids=.05,gaze=(.45,-.75)),ang=-42,near=(.30,.78))
def c06(): return still(P_(mouth="flat",brow=1.0,eyes="wide",lift=.35,gaze=(-.35,-.55)),ang=-60,near=(.20,.72),face=64,extra=[puff((-.03,1.14,-.96),.24,.18,4)])
# ==== 8. grandmother: both stay in the picture ========================================================================
def fire(u,dl,kl,dn=(.28,.44,-8),kn=(-.23,.40,-20),df=(.31,.42,-20),kf=(-.30,.42,-20)):
    p=YN(); e=(.02,1.00,3.45-.32*u); d=seated("dadi",(-1.00,-.115,.42),e,48,dl,FR_(.75),near=dn,far=df,px=2500,glow=.80); k=seated("kid",(.98,-.14,.52),e,128,kl,FR_(-.75),near=kn,far=kf,px=2500,glow=.80); return lit(p,[p.sheets[2],d,k],e,(-.01,.70,-.2),42,3.1)
LK,LD=dict(gaze=(-.55,.15)),dict(gaze=(.6,-.1))
def d01(): return fire(0,P_(mouth="smile",lids=.12,**LD),P_(mouth="a",open=.4,brow=.4,lift=.3,**LK))
def d02(): return fire(.35,P_(mouth="o",brow=.35,lids=.10,**LD),P_(mouth="flat",eyes="wide",brow=.5,lift=.35,**LK),dn=(.44,.72,30))
def d05(): return fire(.5,P_(mouth="a",open=.4,brow=.55,lids=.05,**LD),P_(mouth="flat",eyes="wide",brow=.7,lift=.35,**LK),dn=(.50,.60,-12),kn=(-.17,.47,20),kf=(-.22,.50,20))
def d03(): return fire(.65,P_(mouth="flat",lids=.12,**LD),P_(mouth="e",brow=.95,eyes="wide",lift=.2,**LK))
def d04(): return fire(1,P_(mouth="a",open=.4,brow=.1,lids=.18,**LD),P_(mouth="flat",eyes="wide",brow=.4,lift=.35,**LK),dn=(.42,.80,78))
CM=replace(MOON,color=(.085,.122,.21))
DK=replace(COLD,amb=(.20,.215,.25),rim_c=(.42,.54,.80))
def dark_(look,**k): return still(look,torch=False,light=DK,moon=CM,glow=1.0,face=66,**k)
def e01(): return still(P_(mouth="flat",brow=.9,lids=.10,gaze=(.25,-.75)),ang=-66,near=(.17,.76),f=(-112,-28),face=62,k=.25)
def e02(): return dark_(P_(mouth="flat",brow=1.0,eyes="wide",lift=.25,gaze=(0,0)))
def e03(): return dark_(P_(mouth="flat",brow=1.0,eyes="wide",lift=.5,gaze=(1.0,.05)),lead=.65)
def e04(): return dark_(P_(mouth="teeth",brow=1.0,eyes="wide",lift=.5,gaze=(1.0,.05)),lead=1.02,dist=2.9,extra=[puff((.9,.95,-2.2),2.8,.13,7),puff((1.7,.70,-1.9),2.4,.11,9),puff((.4,.45,-2.6),2.6,.10,5)])
# ---- in the order of the story: name, seconds, who, words on the picture, what happens
T5,T6,T7,T8="৫. ফাঁকা রাস্তা","৬. বাবার গলা","৭. পায়ের ছাপ","৮. দাদির কথা"
STORY=[("a01",4.0,"",T5,"কুয়াশার রাতে বাস থামে, সজীব নামে। শুধু ইঞ্জিনের শব্দ"),("a02",3.4,"ভাই, বাড়ি থেইকা কেউ নিতে আসব না?",T5,"হেলপার দরজা থেকে জিজ্ঞেস করে"),("a03",3.0,"কেউ জানেই না যে আমি আইতেছি।",T5,"সজীব উত্তর দেয়। ক্যামেরা একই জায়গায়"),("a04",3.6,"তাইলে এই কুয়াশায় মাঠে নাইমেন না।",T5,"হেলপারের মুখ গম্ভীর হয়ে যায়"),("a05",3.2,"এই বিলে মানুষরে কানাভুলায় ধরে।",T5,"হাত তুলে সাবধান করে"),("a09",3.0,"চেনা মানুষের গলায় ডাকে।",T5,"গলা নামায়, হাত কানের কাছে নেয়"),("a06",3.8,"এই মাঠ আমি চোখ বাইন্ধা পার হইছি, ভাই।",T5,"সজীব হেসে উড়িয়ে দেয়"),("a07",4.0,"",T5,"বাসের লাল আলো কুয়াশায় মিলিয়ে যায়। চারদিক চুপ"),("a08",5.4,"মাঠের ওপারেই বাড়ি। সোজা হাঁটলে দশ মিনিট।",T5,"টর্চ জ্বালিয়ে মাঠের দিকে নামে"),
("b01",3.4,"কুয়াশাটা ছিল ঠিক চোখে বাঁধা গামছার মতো।",T6,"রাস্তার ঢাল বেয়ে মাঠে নামে, কুয়াশা গড়িয়ে আসে"),("b12",3.6,"শুধু এবার ওটা খোলার কোনো উপায় ছিল না।",T6,"হাঁটতে হাঁটতে এক হাতে সামনে পথ খোঁজে"),("b02",3.4,"সজীব... ও সজীব...",T6,"খড়ের গাদার পাশে। ডাক শুনে পা থেমে যায়, আগে চোখ যায় শব্দের দিকে"),("b03",2.4,"",T6,"টর্চ ডাকের দিকে ঘোরে। খেজুরগাছ আর কুয়াশা, কেউ নেই"),("b04",1.8,"আব্বা?",T6,"এক পা দুই পা এগোয়, টর্চ উঁচু করে"),("b05",3.6,"এইদিকে আয়, বাপ। এইদিকে।",T6,"গাছের সারির ভেতর থেকে, যেখানে ডাক, সেখান থেকে দেখা"),("b06",3.4,"ঠিক সেই কথা, ঠিক সেই গলা।",T6,"স্বস্তির হাসি, হাঁটা থামে না"),("b13",4.2,"আর আমি তো জানি, এই গলা নকল করা যায় না।",T6,"খেজুরগাছের সারি পার হচ্ছে, পা দ্রুত হয়"),("b07",3.4,"আব্বা! আমি এইখানে!",T6,"খোলা মাঠে দৌড়। দূরে হারিকেনের মতো আলো"),("b08",2.6,"",T6,"আলোটার কাছে পৌঁছে হাত বাড়ায়"),("b09",4.6,"আমি যত এগোই, গলাটা তত দূরে সরে যায়।",T6,"আলো দপ করে নিভে যায়। হাত শূন্যে"),("b10",2.6,"তখনই কথাটা মাথায় এলো।",T6,"নলখাগড়ার ধারে, হাঁটা ধীর হয়ে আসে"),("b14",3.6,"আমি যে আসছি, সেটা তো কেউ জানেই না।",T6,"থেমে দাঁড়ায়, ভাবছে"),("b15",2.8,"তাহলে আমাকে ডাকছে কে?",T6,"অচেনা জায়গা, একলা একটা গাছ। চোখ সরে যায় পেছনের দিকে"),
("b11",3.2,"",T7,"নলখাগড়ার ভেতর দিয়ে দ্রুত হাঁটা, কান খাড়া"),("c01",4.0,"ও ভাই! সামনে কেউ আছেন?",T7,"ভেজা মাটিতে টাটকা জুতার ছাপ"),("c02",3.6,"",T7,"কোনো জবাব নেই। টর্চ মাটিতে, ছাপ ধরে হাঁটে"),("c03",3.4,"",T7,"একজোড়া ছাপ হয়ে গেছে দুইজোড়া, পাশাপাশি"),("c04",4.4,"",T7,"নিজের জুতা রাখে, খাপে খাপে মিলে যায়। আলোর কিনারায় একটা খালি পায়ের ছাপ"),("c05",3.6,"এতক্ষণ আমি কোনো মানুষের পিছু নিইনি।",T7,"ছাপগুলোর দিকে তাকিয়ে থাকে"),("c06",3.4,"আমি নিজেরই পিছু নিয়েছিলাম।",T7,"আলো নিজের পায়ের কাছে ফিরে আসে, দম আটকে যায়"),
("mix",2.4,"",T8,"টর্চের আলো আস্তে আস্তে হয়ে যায় চুলার আগুন"),("d01",3.4,"কানাভুলা ধরলে কী করে, দাদি?",T8,"অনেক বছর আগের রাত। দাদি আর ছোট সজীব"),("d02",3.6,"মারে না, ধরেও না। খালি হাঁটায়।",T8,"দাদি হাত নেড়ে বলে, ছোট সজীব চোখ বড় করে শোনে"),("d05",3.8,"হাঁটাইতে হাঁটাইতে বিলের পানিতে নিয়া যায়।",T8,"দাদির হাত সামনে এগোয়, ছোট সজীব হাত গুটিয়ে নেয়"),("d03",2.6,"তাইলে বাঁচব কেমনে?",T8,"দুজন সবসময় এক ফ্রেমে, কাট নেই"),("d04",5.0,"হাঁটবি না। যে বইসা থাকে, তারে সে পায় না।",T8,"দাদি হাত তুলে নিয়মটা বলে দেয়"),("e01",2.6,"",T8,"আগুন আবার টর্চের আলো। অন্য হাত টর্চের বোতামে"),("e02",3.4,"",T8,"টর্চ নিভিয়ে নিঃশ্বাস আটকে দাঁড়ায়। তিন সেকেন্ড কোনো শব্দ নেই"),("e03",3.6,"কী রে বাপ, থামলি ক্যান?",T8,"গলাটা একদম কানের কাছে। শুধু চোখ সরে যায়"),("e04",3.4,"",T8,"ক্যামেরা তার কাঁধের পাশ দিয়ে তাকায়। শুধু অন্ধকার আর নড়তে থাকা কুয়াশা। শেষ")]
def finish(n,im):
    H,W=im.shape[:2]; im=im.copy(); c=next(q for q in STORY if q[0]==n)[2]
    if n=="a01": put(im,"রাত সাড়ে বারোটা",H*.062,W*.055,H*.115,1,left=True)
    if n in("b07","b08"):   # the small light he runs to and reaches for: a flame in fog
        y,x=np.mgrid[0:H,0:W]; u,v,q=(.592,.375,1) if n=="b08" else (.79,.405,.62); d=np.hypot(x-W*u,y-H*v)/H/q; g=np.exp(-(d/.013)**2)*1.1+np.exp(-(d/.045)**2)*.42+np.exp(-(d/.16)**2)*.20; im=(im+g[...,None]*np.array([255,178,72])).clip(0,255).astype("u1")
    if c: put(im,c,H*.053,W/2,H*.925,1,(255,255,255))
    return im
def pages():
    """The pictures with their times and what happens, six a page."""
    import textwrap; from PIL import Image; from all_sheet_put import put as pt
    a,b=(cv2.imread(f"/tmp/raw2hd_{n}.png") for n in("c05","d01")); cv2.imwrite(str(S2/"mix.jpg"),np.clip(cv2.GaussianBlur(a,(0,0),14)*.5+b*.58,0,255).astype("u1"),[cv2.IMWRITE_JPEG_QUALITY,95])
    W,G,w=2000,40,940; h=w*9//16; P=[]; t=0; no=0; mm=lambda q:"%d:%02d"%(q//60,q%60); groups=[]
    for q in STORY:
        if not groups or groups[-1][0]!=q[3] or len(groups[-1][1])==6: groups.append((q[3],[]))
        groups[-1][1].append(q)
    for title,g in groups:
        im=Image.new("RGB",(W,125+(len(g)+1)//2*(h+125)),"#14181f"); pt(im,G,36,title,46,"#f2e9d8")
        for i,(n,sec,c,_,what) in enumerate(g):
            no+=1; x=G+i%2*(w+G); y=125+i//2*(h+125); im.paste(Image.open(S2/f"{n}.jpg").resize((w,h),Image.LANCZOS),(x,y)); pt(im,x+4,y+h+14,f"{no}. {mm(t)} - {mm(t+sec)}",27,"#e0a458"); [pt(im,x+4,y+h+54+j*36,l,26,"#d8d2c4") for j,l in enumerate(textwrap.wrap(what,70)[:2])]; t+=sec
        P.append(im)
    P[0].save(S2/"kanabhula-2-sheet.pdf",save_all=True,append_images=P[1:],resolution=110,quality=90); [q.resize((1200,int(q.height*.6))).save(f"/tmp/p2_{i}.jpg") for i,q in enumerate(P)]; print("pages",len(P),"pictures",no,"length",mm(t))
if __name__=="__main__":
    if sys.argv[1:]==["pages"]: pages(); sys.exit()
    small="--small" in sys.argv; W,H=(640,360) if small else (1600,900); OPN.Q=.5 if small else 1.1; have={k:v for k,v in globals().items() if len(k)==3 and k[1:].isdigit() and k[0] in "abcde"}; want=[a for a in sys.argv[1:] if a in have] or [q[0] for q in STORY if q[0]!="mix"]; f=Film(W,H,1.4); last=None
    key=lambda n:"c" if n in("c01","c02","c05","c06","e01","e02","e03","e04") else {"b01":"b0","b12":"b0","b02":"b1","b03":"b1","b04":"b1","b05":"b2","b06":"b2","b13":"b3","b07":"b4","b08":"b5","b09":"b5","b10":"b6","b14":"b6","b15":"b7","b11":"b8"}.get(n,n if n[0]=="c" else n[:1])+("r" if n in("a07","a08") else "")
    for n in sorted(want,key=lambda n:(key(n),n)):
        t=time.time(); SEEN.clear()
        try: p=have[n]()
        except Exception: import traceback; print(n,"FAILED",traceback.format_exc()[-300:],flush=True); KEEP.clear(); continue
        k=next(iter(KEEP))
        if k!=last: f.kept.clear(); last=k
        p=replace(p,sheets=[Sheet(footshadow(4.2,.62,120),(a[0],a[1]-.045,a[2]-.012),.125,0,1) for q,_,a in SEEN if q not in("dadi","kid")]+p.sheets); im=f.shot(p); print(n,round(time.time()-t,1),flush=True); cv2.imwrite(f"/tmp/raw2{'' if small else 'hd'}_{n}.png",im[...,::-1]) if n in("c05","d01") else None; cv2.imwrite(f"/tmp/x2_{n}.png" if small else str(S2/f"{n}.jpg"),finish(n,im)[...,::-1],[] if small else [cv2.IMWRITE_JPEG_QUALITY,95])
