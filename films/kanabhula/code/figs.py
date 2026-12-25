"""Bodies and things the rest of the film needs: a man on the ground, a head in a lap, an embrace, cloth in a hand, a bag, an old man."""
import cast; from cast import CAST, LK, SKN
import numpy as np, cv2
from math import sin, cos, pi, radians, hypot
from dataclasses import replace
from stickman import stick
from stickman.cinema import rig, body as B, motion as M
from stickman.cinema.rig import *
from stickman.cinema.rig import GAMCHA, checks, clipd, tube, compose, skel_layers, Pen, RGB, SH, O, INK
from stickman.cinema.world import Sheet
P_=lambda **k:Pose(**k)
# ---- people
_b=CAST["baba"]
CAST.update(
 baba_fog=replace(_b,mud=.55,cold=.8), sajib_cape=replace(CAST["sajib"],bag=False,mud=1.0,cold=.35,wrap="5b3a2a"), baba_lap=replace(CAST["baba_dawn"]), baba_shawl=replace(CAST["baba_dawn"],cold=.35),
 sajib_go=replace(CAST["sajib_play"],bag=True,feet="shoe"),                       # the afternoon he leaves
 sajib_mess=replace(CAST["sajib"],bag=False,feet="bare"), sajib_day=replace(CAST["sajib"],bag=False),
 sajib_wet=replace(CAST["sajib"],mud=.7,cold=.3), sajib_bare=replace(CAST["sajib"],bag=False,mud=1.0,cold=.35),
 vendor=Who(LK(name="vendor",skin="a9744a",hair="1d1716",beard="stubble",beard_color="2a1c18",belly=1.06,size=1.0,style="short"),top="6b5a48",legs="3f434c",feet="shoe",shoe="4a3a30",neck="shirt",wrap="7a3b34"),
 old=Who(LK(name="old",skin="c99a6c",hair="9b958d",beard="stubble",beard_color="8f8a82",belly=.98,size=1.0,low_color="4a5a4a",low_line="d8d0b8"),top="d8d2c4",low="lungi",hair="sajib",neck="shirt",age=.85,shawl=True),
)
rig.PEOPLE.update(CAST)
# ---- things in a hand
def _strip(p,x,y,w,l,seed=0,sway=.02):
    k=p.k
    def f(): k.move_to(x-w,y+.02); k.curve_to(x-w*1.1-sway,y-l*.35,x-w*.8+sway,y-l*.7,x-w*1.25,y-l); k.curve_to(x-w*.5,y-l-.015,x+w*.2,y-l+.02,x+w*1.1,y-l*.96); k.curve_to(x+w*.9+sway,y-l*.6,x+w*1.2-sway,y-l*.3,x+w*.9,y+.02); k.close_path()
    f(); p.soft(GAMCHA,x-w,y-l,x+w,y,.70,1.12); k.fill(); checks(p,f,x-w*1.6,x+w*1.6,y-l-.03,y+.04)
    def d():
        for q in(-.35,.25): k.move_to(x+w*q,y); k.curve_to(x+w*q+.012,y-l*.4,x+w*q-.012,y-l*.7,x+w*q*1.2,y-l); p.ink(.011,INK,.30)
    clipd(p,f,d); f(); p.ink(.021)
    for i in range(7): u=x-w*1.15+i*w*.37; k.move_to(u,y-l); k.line_to(u-.003,y-l-.035); p.ink(.009,"7d1512")
@stick.hold("gamcha")
def _g1(p,x,y,Q): _strip(p,x+.03,y-.005,.040,.40,1,.012); _strip(p,x-.012,y,.050,.50)
@stick.hold("gfist")
def _g2(p,x,y,Q):
    k=p.k; _strip(p,x-.004,y-.02,.040,.19)
    for a,b,r in((-.050,.015,.036),(.050,.018,.038),(.0,.050,.040)):
        p.oval(x+a,y+b,r,r*.85); k.set_source_rgb(*RGB(GAMCHA)); k.fill_preserve(); p.ink(.016); k.move_to(x+a-r*.6,y+b); k.line_to(x+a+r*.6,y+b+.008); p.ink(.008,"f0d9c0",.8)
@stick.hold("folded")
def _g3(p,x,y,Q):
    """The brown shawl, folded, on the hand."""
    k=p.k; s=1 if Q.turn>=0 else -1; X=x+s*.055
    for i in range(3):
        yy=y+.012+i*.036; k.rectangle(X-.145,yy,.29,.040); p.soft("6b3f2b",X,yy,X,yy+.04,.75,1.15); k.fill_preserve(); p.ink(.014)
        for j in range(8): u=X-.125+j*.034; k.move_to(u,yy+.006); k.line_to(u,yy+.034); p.ink(.006,"b08a5a",.75)
@stick.hold("paper")
def _g4(p,x,y,Q):
    k=p.k; k.translate(x,y+.05); k.rotate(-.10); k.rectangle(-.075,-.06,.15,.20); k.set_source_rgb(*RGB("f3ecd9")); k.fill_preserve(); p.ink(.013)
    for i in range(4): k.move_to(-.055,.105-i*.030); k.line_to(.05-.03*(i==3),.105-i*.030); p.ink(.006,"31415f",.8)
@stick.hold("pen")
def _g5(p,x,y,Q): k=p.k; k.move_to(x-.045,y+.10); k.line_to(x+.040,y-.050); p.ink(.030); k.move_to(x-.045,y+.10); k.line_to(x+.026,y-.026); p.ink(.015,"2f5fa8")
@__import__("functools").lru_cache(8)
def bagpic(px=700,light=STUDIO):
    """His cotton bag, packed, standing on the ground."""
    p=Pen(px); k=p.k; f=lambda:p.curve([(-.17,.005),(-.205,.14),(-.185,.30),(-.10,.345),(.10,.345),(.185,.30),(.205,.14),(.17,.005)],True); q=Pen(px); tube(q,[(-.12,.33),(-.10,.47),(0,.53),(.10,.47),(.12,.33)],.024,"b7552f",.012)
    f(); p.soft("c8693a",-.2,0,.2,.34,.76,1.14); k.fill()
    def d():
        for y,c in((.275,"f0d9a0"),(.25,"4a3028"),(.075,"f0d9a0"),(.05,"4a3028")): k.move_to(-.3,y); k.line_to(.3,y); p.ink(.014,c,.95)
        for i in range(8): x=-.175+.05*i; k.move_to(x-.016,.165); k.line_to(x,.19); k.line_to(x+.016,.165); k.line_to(x,.14); k.close_path(); p.ink(.009,"f0d9a0",.95)
    clipd(p,f,d); f(); p.ink(.024); tube(p,[(-.13,.335),(0,.365),(.13,.335)],.036,"8a4a28",.013); return compose([(q,.02,1),(p,.12,1)],px,light)
from functools import lru_cache as _keep
@_keep(32)
def footshadow(w=1.2,a=.55,n=300):
    """The soft shade under a body that lies or kneels."""
    y,x=np.mgrid[-1:1:n*1j,-1:1:int(n*w)*1j]; k=np.clip(1-np.hypot(x,y),0,1)**1.1*a; return (np.dstack([0*k,0*k,0*k,k])*255).astype("u1")
# ---- several bodies in one picture
SW,SHI,SF=4.0,2.5,.30
class Stage:
    """Bodies composed by hand: each may be turned, layers may lie before and behind. Metres, x to the right, y up from the ground."""
    def __init__(s,px=1500): s.s=px/SHI; s.fp=int(round(s.s*TALL)); s.im=np.zeros((px,int(round(SW*s.s)),4),np.float32)
    def lay(s,pic,rot=0.0,pivot=(0,0),at=(0,0)):
        a=radians(rot); R=np.array([[cos(a),-sin(a)],[sin(a),cos(a)]]); f=pic.shape[0]/TALL; pts=np.array([(0,0),(1,0),(0,1)],float); u=np.array([((x+WIDE/2)*f,(TALL-FOOT-y)*f) for x,y in pts],np.float32); q=(pts-pivot)@R.T+at; v=np.array([((x+SW/2)*s.s,(SHI-SF-y)*s.s) for x,y in q],np.float32); c=cv2.warpAffine(pic.astype(np.float32),cv2.getAffineTransform(u,v),s.im.shape[1::-1],flags=cv2.INTER_AREA); al=c[...,3:4]/255
        sh=cv2.GaussianBlur(al[...,0],(0,0),.03*s.s); s.im[...,:3]*=(1-.30*sh)[...,None]*1.0; s.im=c+s.im*(1-al); return s
    def sheet(s,at,glow=1.0): return Sheet(s.im.clip(0,255).astype("u1"),tuple(at),SHI,SF,glow)
def tilt(L,rot):
    """The light as a body turned by rot sees it, so that the turned picture is lit from the right side."""
    a=radians(-rot); f=lambda v:(v[0]*cos(a)-v[1]*sin(a),v[0]*sin(a)+v[1]*cos(a),*v[2:]); return replace(L,key=f(L.key),rim=f(L.rim))
def parts(name,S,look,px,light):
    """(everything but the near arm, the near arm alone)."""
    L=skel_layers(name,S,look,px); W=PEOPLE[name]
    if W.shawl: return compose(L,px,light),None
    raised=S.wrn[1]>S.neck[1]+.19-.22; i=len(L)-1 if raised else len(L)-(3 if W.wrap else 2); return compose(L[:i]+L[i+1:],px,light),compose([L[i]],px,light)
R0,T0=np.array([1.,0,0]),np.array([0,0,1.])
def up(face,near=None,far=None,nod=0.0,front="R",t=.3,**k): return M.reach(replace(B.body(t,R0,T0,face=face,front=front,nod=nod,life=.3,**k)[0],roll=0.0),near,far)
def kneel(face=40,near=None,far=None,nod=0.0,bow=.10,s=1):
    """On both knees, sitting on the heels. s 1 looks right, -1 left."""
    S=up(face); dy=S.pel[1]-.245; g=lambda q:(q[0],round(q[1]-dy,4)); m=lambda q,b:(round(q[0]+s*bow*b,4),q[1]); S=replace(S,pel=g(S.pel),mid=m(g(S.mid),.45),neck=m(g(S.neck),1.0),shf=m(g(S.shf),.85),elf=m(g(S.elf),.6),wrf=m(g(S.wrf),.3),shn=m(g(S.shn),.85),eln=m(g(S.eln),.6),wrn=m(g(S.wrn),.3))
    hf,hn=(s*.02,.295),(-s*.02,.295); return M.reach(replace(S,hipf=hf,kneef=(s*.305,.095),ankf=(s*-.0,.060),tiltf=.95,sf=s*1.0,nf=.8,hipn=hn,kneen=(s*.265,.075),ankn=(s*-.045,.052),tiltn=.95,sn=s*1.0,nn=.8,nod=nod),near,far)
