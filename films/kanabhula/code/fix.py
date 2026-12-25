"""The shots the corrected script changes: python fix.py [names] [--small]
Poses measured on photographs and recordings; whoever calls is seen, and when nobody is there the camera shows nobody."""
from rest import *; from figs import _strip; from shots import TORCH as _T
FX=RS.parent/"fix"; FX.mkdir(exist_ok=True)
def shoulder(name,S,look,px,light):
    """The red gamcha lies over his near shoulder."""
    L=skel_layers(name,S,look,px); p=Pen(px); s=1 if S.turn>=0 else -1; x,y=S.neck[0]*.35+S.shn[0]*.65+s*.035,S.neck[1]+.020; _strip(p,x,y,.055,.36,3,.006); i=len(L)-1; return compose(L[:i]+[(p,.03,1)]+L[i:],px,light)
def cross(face,near=None,far=None,nod=0.0,bow=.07,cloth=False):
    """Cross-legged on a mat, as people sit to eat: seat down, knees low and wide, shins crossed in front, back a little bent over the plate."""
    S=up(face); s=1 if S.turn>=0 else -1; dy=S.pel[1]-.135; g=lambda q,b:(round(q[0]+s*bow*b,4),round(q[1]-dy,4))
    S=replace(S,pel=g(S.pel,0),mid=g(S.mid,.4),neck=g(S.neck,1),shf=g(S.shf,.85),elf=g(S.elf,.6),wrf=g(S.wrf,.3),shn=g(S.shn,.85),eln=g(S.eln,.6),wrn=g(S.wrn,.3))
    return M.reach(replace(S,hipf=(s*.05,.150),kneef=(s*.330,.150),tiltf=.2,sf=s*1.0,nf=.8,hipn=(-s*.05,.150),tiltn=.2,sn=s*1.0,nn=.8,nod=nod,**{**dict(kneen=(-s*.255,.130),ankn=(s*.13,.062),ankf=(s*.02,.075)),**(dict(kneen=(-s*.09,.135),ankn=(s*.16,.070),ankf=(s*.10,.075)) if cloth else {})}),near,far)
def onshoulder(R,q): p=R.layer(.03); _strip(p,q*.145,.655,.055,.30,3,.004)
@stick.hold("jug")
def _jug(p,x,y,Q):
    """A tin water jug, carried by its neck."""
    k=p.k; f=lambda:p.curve([(x-.030,y+.02),(x-.026,y-.035),(x-.074,y-.085),(x-.070,y-.150),(x-.036,y-.180),(x+.036,y-.180),(x+.070,y-.150),(x+.074,y-.085),(x+.026,y-.035),(x+.030,y+.02)],True)
    f(); p.soft("a8b0b4",x-.07,y,x+.07,y,.72,1.20); k.fill_preserve(); p.ink(.018)
def hang(S,z,up,fore):
    """An arm by its angles, degrees: -90 hangs straight down."""
    A=np.array(getattr(S,"sh"+z)); a,b=radians(up),radians(fore); E=A+np.array((cos(a),sin(a)))*rig.UP*.98; H=E+np.array((cos(b),sin(b)))*rig.FORE*.98; return replace(S,**{"el"+z:tuple(E),"wr"+z:tuple(H),"hd"+z:(cos(b),sin(b))})
# ---- dishes
def dishes(P,jug=None):
    s=Soup()
    for x,y,z,fish in P:
        turned(s,(x,y,z),[(.02,0),(.125,.004),(.150,.022),(.146,.026),(.120,.012),(.0,.010)],hexc("b9c0c4"),TIN,40); turned(s,(x,y,z),[(.100,.012),(.085,.034),(.045,.052),(.0,.056)],hexc("f0ece0"),CLAY,26)
        if fish: turned(s,(x+.055,y+.040,z+.045),[(.040,0),(.044,.012),(.030,.024),(0,.026)],hexc("9a5a24"),CLAY,16)
    if jug: x,y,z=jug; turned(s,(x,y,z),[(.045,0),(.075,.03),(.080,.09),(.045,.15),(.040,.18),(.055,.20)],hexc("a8b0b4"),TIN,32)
    return s.done()
VY=.335; WF=6
def YE(k,P,jug):
    def f():
        p=low_sun(yard(q_(),True)); m=Soup(); m.box((2.32,VY+.006,-.94),(1.95,.012,.72),hexc("c2a468"),PLAIN); [m.box((2.32,VY+.0135,-.94+z),(1.95,.003,.012),hexc("8a3b2c"),PLAIN) for z in(-.32,-.29,.29,.32)]; return replace(p,meshes=p.meshes+[m.done(),dishes(P,jug)])
    return place(k,f)
def fixed(name,S,look,at,px,light,glow=1.0): return Sheet((shoulder if name=="baba_blue" else draw_skel)(name,S,look,px,light),at,TALL,FOOT,glow)
PL=[(1.94,VY+.012,-.70,True),(2.68,VY+.012,-.70,False)]; JG=(2.33,VY+.012,-1.10)
BG=lambda:Sheet(bagpic(900,EVE),(1.49,VY,-1.16),TALL*.86,FOOT*.86,.86)
def ear_wide(): return o1()
def fog_empty():
    p=NB(); y=nightbeel.y; return replace(p,sheets=[puff((AT[0]-2.0,y+.75,AT[1]-1.2),.9,.5,5)],eye=(AT[0]-.9,y+1.15,AT[1]-1.55),at=(AT[0]-2.2,y+.62,AT[1]-6.5),fov=46,focus=5,fog=.15,fog_sky=.024)
def ear_close(): return o4()
def father_calls():
    p=YS(); e=(1.42,1.62,1.02); b=stand("baba_blue",(2.36,.328,-1.36),e,118,P_(mouth="a",open=.7,brow=.35,lift=.2,lids=.10,gaze=(-.75,.05)),EVB,near=(-.315,1.165,75),px=3000,glow=.95); return replace(p,sheets=[b],eye=e,at=(2.02,1.50,-1.36),fov=40,focus=2.6)
def son_hears():
    p=GF(); a=f_(-.35,-1.6); e=(.95,1.30,1.75); d=np.array([e[0]-a[0],0,e[2]-a[2]]); d/=np.linalg.norm(d); r=np.array([d[2],0,-d[0]]); S=B.stroll(10); SEEN.append(("sajib_play",S,a))
    return replace(p,sheets=[Sheet(shoulder("sajib_play",S,P_(mouth="smile",brow=.3,lift=.3,gaze=(.65,.05)),2300,SUN),a,TALL,FOOT)],eye=e,at=(.25,a[1]+.98,-1.6),fov=42,focus=3.6)
def low(name,look,at,px,light,glow=1.0,**k): return Sheet(crossed(name,look,px,light,**k),at,TALL,FOOT,glow)
def meal():
    p=YE("eat",PL,JG); e=(2.32,1.22,1.80); s=low("sajib_play",P_(turn=.42,nod=-.25,mouth="flat",brow=.65,lids=.30,gaze=(.30,-.8)),(1.82,VY-.006,-1.00),2600,EVE); b=low("baba_blue",P_(turn=-.42,mouth="smile",brow=.30,lids=.14,gaze=(-.60,-.15)),(2.86,VY-.006,-1.00),2600,EVB,.97,right=(.215,.235),left=(-.150,.215),cloth=onshoulder)
    return replace(p,sheets=[BG(),s,b],eye=e,at=(2.32,.86,-1.0),fov=43,focus=2.9)
def bag_seen():
    p=YE("eat2",PL,None); e=(2.50,1.45,1.95); s=low("sajib_play",P_(turn=.40,mouth="flat",brow=.95,eyes="wide",lift=.35,gaze=(.6,.55)),(1.82,VY-.006,-1.00),2700,EVE,right=(.215,.240)); at=(2.84,VY-.012,-1.04); d=np.array([e[0]-at[0],0,e[2]-at[2]]); d/=np.linalg.norm(d); r=np.array([d[2],0,-d[0]]); w=np.degrees(np.arctan2(d[2],d[0]))-90
    S=B.body(.3,r,d,face=126+w,life=.4)[0]; S=hang(hang(S,"n",-88,-97),"f",-94,-101); b=Sheet(shoulder("baba_blue",S,P_(mouth="flat",brow=.75,lids=.08,gaze=(-.80,-.65),prop="jug"),3000,EVB),at,TALL,FOOT,.96)
    return replace(p,sheets=[BG(),s,b],eye=e,at=(2.26,1.06,-1.0),fov=43,focus=2.9)
def standing(name,at,e,face,look,light,n=(-88,-78),f=(-92,-82),px=2700,glow=1.0,gam=True,**k):
    """Upright with arms given by their angles; the gamcha on the shoulder when gam."""
    d=np.array([e[0]-at[0],0,e[2]-at[2]]); d/=np.linalg.norm(d); r=np.array([d[2],0,-d[0]]); w=np.degrees(np.arctan2(d[2],d[0]))-90; S=B.body(.3,r,d,face=face+w,life=.4,**k)[0]
    if n: S=hang(S,"n",*n)
    if f: S=hang(S,"f",*f)
    SEEN.append((name,S,at)); return Sheet((shoulder if gam else draw_skel)(name,S,look,px,light),at,TALL,FOOT,glow)
def tells():
    p=YE("eat2",PL,None); e=(2.02,1.18,1.05); s=low("sajib_play",P_(turn=.38,mouth="e",brow=.65,lids=.22,gaze=(.35,-.35)),(1.82,VY-.006,-1.00),3400,EVE,right=(.215,.240)); return replace(p,sheets=[BG(),s],eye=e,at=(2.02,1.02,-1.0),fov=40,focus=2.0)
SQ,FQ=(.86,-.012,.80),(1.98,-.012,.80)
def father_asks():
    p=YS(); e=(1.72,1.42,2.72); s=standing("sajib_go",SQ,e,60,P_(mouth="flat",brow=.35,lids=.14,gaze=(-.45,-.2)),EVE,gam=False); b=standing("baba_blue",FQ,e,124,P_(mouth="o",brow=.95,lids=.12,gaze=(-.55,.05)),EVB,n=(-100,-172),f=(-88,-100),glow=.97); return replace(p,sheets=[s,b],eye=e,at=(1.66,1.16,.2),fov=40,focus=1.95)
def he_shouts():
    p=YS(); e=(1.36,1.38,3.05); s=standing("sajib_go",SQ,e,40,P_(mouth="shout",brow=-.95,lids=.02,eyes="wide",gaze=(.45,.05)),EVE,gam=False,n=(-62,20),f=(-84,-60)); b=standing("baba_blue",FQ,e,128,P_(mouth="flat",brow=.75,lids=.08,eyes="wide",gaze=(-.5,0)),EVB,n=(-90,-98),f=(-88,-96),glow=.97); return replace(p,sheets=[s,b],eye=e,at=(1.42,1.08,.2),fov=43,focus=2.3)
def father_silent():
    p=YS(); e=(2.04,1.40,2.45); b=standing("baba_blue",FQ,e,118,P_(mouth="sad",brow=.95,lids=.34,gaze=(-.25,-.55),prop="gfist"),EVB,n=(-82,-162),f=(-90,-98),px=3300,glow=.95,gam=False); return replace(p,sheets=[b],eye=e,at=(1.80,1.10,.3),fov=39,focus=1.65)
def caller_view():
    p=NF(); a=(.10,y_(field.ground,.10,-3.6)-.012,-3.6); e=(-.45,1.55,2.6); s,S=torch_hand("sajib",a,e,70,P_(mouth="o",brow=.85,eyes="wide",lift=.4,gaze=(0,.05)),-10,(.34,.94),px=1300,glow=.62)
    return replace(p,lamps=[MOON,*beam(a,S,e,-10,.75,15,.75,1.7)],sheets=[s],eye=e,at=(.05,1.10,-3.6),fov=36,focus=6,fog=.115)
def _run(S,look,a,e,ang,at,fov,fo,lamps=(),extra=(),k=.8,px=2600,who="sajib",depth=.05):
    p=NF(); rig.FIST[0]=False; s=person(who,S,look,a,px,_T,.80); return replace(p,lamps=[MOON,*beam(a,S,e,ang,depth,13,k,1.5),*lamps],sheets=[*extra,s],eye=e,at=at,fov=fov,focus=fo)
def run_hope():
    e=(.75,1.10,2.75); a=(-.55,y_(field.ground,-.55,-1.45)-.012,-1.45); o=(3.1,1.35,-5.2); S=M.reach(B.jog(.40,view=20,torch=True)[0],None,(.66,1.20,12))
    return _run(S,P_(mouth="shout",brow=.55,lift=.4,eyes="wide",gaze=(.6,.05),prop="torch"),a,e,-6,(.62,1.04,-1.8),44,4.3,[Lamp("spot",o,(2.4,0,-4.0),(3.4,2.0,.75),cone=80,soft=1,haze=.9,blur=3,reach=8)],[orb(o,.75)])
def run_fear():
    e=(.55,1.12,1.75); a=(-.30,y_(field.ground,-.30,-1.45)-.012,-1.45); S=B.flee(.74)[0]
    return _run(S,P_(mouth="teeth",brow=1.0,lift=.5,eyes="wide",gaze=(-1.0,.05),prop="torch"),a,e,-14,(.12,.98,-1.6),44,3.3)
def run_fear2():
    e=(.55,1.12,1.75); a=(-.30,y_(field.ground,-.30,-1.45)-.012,-1.45); S=B.flee(.51)[0]
    return _run(S,P_(mouth="shout",brow=1.0,lift=.5,eyes="wide",gaze=(-1.0,.0),prop="torch"),a,e,-22,(.12,.98,-1.6),44,3.3)
def run_father():
    """He sees his father on the ground: a dash, bent forward, both arms already reaching for him."""
    p=dawnbeel(0); e=(3.05,1.22,5.0); a=G10(1.70,1.75); S=B.flee(.51,view=24,torch=False); S=hang(hang(S[0],"n",-38,-6),"f",-22,8)
    s=person("sajib_cape",S,P_(mouth="shout",brow=1.0,eyes="wide",lift=.3,gaze=(.6,-.35)),a,2500,BLUE,1.0); return replace(p,sheets=[s,*lying(G10(MAN[0]+.25,MAN[1]+.1),BLUE,1700)],eye=e,at=(2.75,.72,1.6),fov=43,focus=3.4)
def void6():
    """Where the voice came from: the light ends on a wall of fog, and nobody is there."""
    p=NF(); return replace(p,lamps=[MOON,Lamp("spot",(-1.25,.98,-.6),(2.6,.92,-5.5),(26,20,11.5),cone=13,soft=1,haze=1.25,blur=2,reach=9)],sheets=[],eye=(-.15,1.35,1.3),at=(1.3,.95,-6),fov=44,focus=5,fog=.20)
def void8(): p=NF(); return replace(p,lamps=[replace(MOON,color=(.10,.145,.25))],sheets=[],eye=(-.6,1.42,-.6),at=(-3.2,1.15,-7),fov=42,focus=5,fog=.17)
def void14(): p=YF(); return replace(p,lamps=[p.lamps[0]],sheets=[],eye=(1.7,1.60,-.2),at=(-3.6,1.15,2.6),fov=46,focus=5)
def plates_left(): p=YE("eat2",PL,None); return replace(p,sheets=[],eye=(2.32,1.02,.55),at=(2.32,.36,-.85),fov=40,focus=1.6)
F_={k:v for k,v in globals().items() if k in("ear_wide fog_empty ear_close father_calls son_hears meal bag_seen tells father_asks he_shouts father_silent caller_view run_hope run_fear run_fear2 run_father void6 void8 void14 plates_left".split())}
if __name__=="__main__":
    small="--small" in sys.argv; want=[a for a in sys.argv[1:] if a in F_] or list(F_); f=Film(640,360,1.5) if small else Film(1920,1080,1.6); last=None; OPN.Q=.6 if small else 1.1
    for n in want:
        t=time.time(); SEEN.clear()
        try: p=F_[n]()
        except Exception: import traceback; print(n,"FAILED",traceback.format_exc()[-600:],flush=True); KEEP.clear(); continue
        k=next(iter(KEEP))
        if k!=last: f.kept.clear(); last=k
        p=replace(p,sheets=[Sheet(footshadow(4.2,.62,120),(a[0],a[1]-.045,a[2]-.012),.125,0,1) for _,_,a in SEEN]+p.sheets); im=f.shot(p); print(n,round(time.time()-t,1),flush=True); cv2.imwrite(f"/tmp/x_{n}.png" if small else str(FX/f"{n}.jpg"),im[...,::-1],[] if small else [cv2.IMWRITE_JPEG_QUALITY,94])
