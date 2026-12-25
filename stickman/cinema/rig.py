"""Cinema rig: the ink people of stick.py with real joints, drawn in layers that are lit one by one like small solid things.

draw(who, pose, light, back) returns premultiplied RGBA. A layer gets a rounded height from its own outline, so a torch,
a stove or the dawn shapes it, and each layer drops a soft shade on the ones behind it.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from math import sin, cos, pi, hypot, atan2
import numpy as np, cv2
from stickman import stick
from stickman.stick import Pen, Pose, Look, limb, _rgb as RGB, _shade as SH, HIP, TORSO, HEAD, LEG, WIDE, TALL, FOOT, cr
INK="231816"; stick.INK=INK
O=.026  # outline: finer than in the Shorts, a cinema screen shows it larger

@dataclass(frozen=True)
class Light:
    key: tuple=(.55,.55,.62); key_c: tuple=(1.0,.95,.86); amb: tuple=(.50,.52,.60); rim: tuple=(-.8,.5); rim_c: tuple=(.55,.68,.95); rim_k: float=.55; low: float=0.0
STUDIO=Light()

@dataclass(frozen=True)
class Act(Pose):
    """A Pose with feet that tilt: pl and pr in radians, positive lifts the heel."""
    pl: float=0.0; pr: float=0.0
    glide: bool=False   # for heads that turn: ears go behind the cheek and the hair rolls over, nothing flips
    skew: float=0.0; squint: float=0.0; cheek: float=0.0   # one brow higher, one lid lower, cheeks up; eyes and mouth may be numbers too, see faces.py
UP,FORE=.292,.285  # upper arm and forearm never change their length

@dataclass(frozen=True)
class Who:
    look: Look; top: str; legs: str=""; feet: str="bare"; shoe: str="6b4a30"; low: str=""; hair: str=""; neck: str=""; bag: bool=False; shawl: bool=False; mud: float=0.0; age: float=0.0; cold: float=0.0; sleeve: str="full"; wrap: str=""; blind: float=None; held: bool=False  # blind: a gamcha over the eyes, or that far above them; held: its ends are pulled tight

class Rig:
    def __init__(s,W,P,px,back):
        s.W,s.L,s.P,s.px,s.back=W,W.look,P,px,back; s.layers=[]; L=s.L
        s.hip=np.array([P.x,HIP+P.y]); s.up=np.array([sin(P.lean),cos(P.lean)]); s.side=np.array([s.up[1],-s.up[0]])
        s.tall=TORSO*(1-P.squash); s.fat=.190*L.belly*(1+.6*P.squash)
        s.sho=np.array(s.B(0,s.tall*.80)); s.head=np.array(s.B(P.turn*.03*(0 if back else 1),s.tall+.190))
    def B(s,x,y): return tuple(s.hip+s.side*x+s.up*y)
    def layer(s,r,shade=1.0):
        p=Pen(s.px); p.k.scale(s.L.size,s.L.size); s.layers.append((p,r*s.L.size,shade)); return p

def tube(p,pts,w,c,o=O,light=1.0):
    p.curve(pts); p.ink(w+2*o*.8); p.curve(pts); p.k.set_source_rgb(*SH(c,light)); p.k.set_line_width(w); p.k.stroke()

def clipd(p,shape,f):
    p.k.save(); shape(); p.k.clip(); f(); p.k.restore()

FIST=[False]   # both hands closed, as when somebody runs
def earhand(R,p,e,q):
    """A palm pressed on an ear, seen from the front. The hand has the size of his other hand and is straight; it covers the ear
    and nothing else. e: the wrist, at the jaw. Four straight fingers close together, pointing up, a little back over the hair."""
    k=p.k; c=R.L.skin; k.save(); k.translate(*e); k.rotate(q*.10); k.scale(q*1.0,1.0)   # x now grows away from the face
    F=[(-.026,.176),(-.004,.190),(.018,.184),(.037,.160)]
    def palm(): k.move_to(-.034,.0); k.curve_to(-.046,.030,-.045,.070,-.040,.098); k.line_to(.050,.098); k.curve_to(.056,.065,.050,.025,.036,.0); k.close_path()
    k.set_line_cap(cr.LINE_CAP_ROUND)
    for x,y in F: k.move_to(x,.085); k.line_to(x,y); p.ink(.043)
    palm(); p.ink(.034); k.move_to(-.022,.028); k.line_to(-.052,.074); p.ink(.043)
    for x,y in F: k.move_to(x,.080); k.line_to(x,y); p.ink(.0265,c)
    palm(); k.set_source_rgb(*RGB(c)); k.fill()
    for x in(-.015,.007,.0285): k.move_to(x,.102); k.line_to(x,.158); p.ink(.0060,INK,.70)
    k.move_to(-.022,.028); k.line_to(-.052,.074); p.ink(.0265,c); k.move_to(-.038,.082); k.line_to(-.028,.052); p.ink(.0060,INK,.6)   # the thumb lies in front of the ear
    k.restore()

def hand(R,p,e,d,grip,s):
    """Palm, thumb and three fingers; closed round a thing when grip."""
    k=p.k; L=R.L; k.save(); k.translate(*e); k.rotate(atan2(d[1],d[0])+pi/2); k.scale(1.22,1.22); c=L.skin; grip=grip or FIST[0]
    if grip:
        p.oval(0,-.012,.040,.037); k.set_source_rgb(*RGB(c)); k.fill_preserve(); p.ink(.015)
        for i in(-1,0,1): k.move_to(-.022,-.012+i*.020); k.line_to(.012,-.014+i*.020); p.ink(.0075,INK,.75)
    else:
        q=[((-.020,-.022),(-.024,-.060)),((-.002,-.028),(-.002,-.070)),((.016,-.022),(.020,-.058)),((s*-.028,.002),(s*-.046,-.028))]
        for a,b in q: k.move_to(*a); k.line_to(*b); p.ink(.032)
        p.oval(0,-.006,.038,.036); p.ink(.020)
        for a,b in q: k.move_to(*a); k.line_to(*b); p.ink(.0175,c)
        p.oval(0,-.006,.034,.032); k.set_source_rgb(*RGB(c)); k.fill()
        for x in(-.011,.007): k.move_to(x,-.030); k.line_to(x*1.1,-.044); p.ink(.006,INK,.6)
    k.restore()

def hull(k,a,b,ra,rb,cap=True):
    """The outline round two circles: one tapered bone with its flesh."""
    d=b-a; n=max(hypot(*d),1e-6); u=d/n; v=np.array([-u[1],u[0]]); q=(ra-rb)/n if n>abs(ra-rb) else 0; c=(1-q*q)**.5
    for w in(1,-1): pass
    k.move_to(*(a+(u*q+v*c)*ra)); k.line_to(*(b+(u*q+v*c)*rb)); k.line_to(*(b+(u*q-v*c)*rb)); k.line_to(*(a+(u*q-v*c)*ra)); k.close_path(); k.fill()
    k.arc(*a,ra,0,2*pi); k.fill()
    if cap: k.arc(*b,rb,0,2*pi); k.fill()

CREASE=[True]
def bones(p,a,j,e,w0,w1,c,o=O,open_=False,flat=False,calf=0.0):
    """Two bones with a joint. open_ leaves out the outline at the top, so that the limb grows out of the body."""
    k=p.k; a,j,e=(np.array(q,float) for q in(a,j,e)); u=(j-a)/max(hypot(*(j-a)),1e-6); v=(e-j)/max(hypot(*(e-j)),1e-6)
    b=a+u*(.052 if open_ else 0); r0,r1,r2=w0/2,(w0+w1)/4,w1/2; z=.8*o; m=j+(e-j)*.30
    for c_,g,top in((INK,z,b),(c,0,a)):
        k.set_source_rgb(*RGB(c_)); hull(k,top,j,r0+g,r1+g)
        if calf: hull(k,j,m,r1+g,r1+calf+g); hull(k,m,e,r1+calf+g,r2+g,not flat)
        else: hull(k,j,e,r1+g,r2+g,not flat)
    t=u[0]*v[1]-u[1]*v[0]
    if abs(t)>.35 and CREASE[0]:  # the crease on the inside of a bent joint
        n=(v-u); n=n/max(hypot(*n),1e-6); k.move_to(*(j+n*r1*1.02)); k.line_to(*(j+n*r1*.12)); p.ink(.011,INK,.75)

def arm(R,h,bend,s,prop="",r=.055,at=None):
    p=R.layer(r); k=p.k; W,L,P=R.W,R.L,R.P
    if at: a,j,e,d=(np.array(q,float) for q in at); g=(e-j)/max(hypot(*(e-j)),1e-6); return _arm(R,p,a,j,e,g,d,s,prop)
    a=np.array(R.sho)+R.side*s*R.fat*.80; q=np.array(R.sho)+h
    if not bend:  # elbows point outwards and down; an arm held forward keeps its elbow low
        f=P.turn*s>.15 and s*(q-a)[0]>.08
        bend=max((-1,1),key=lambda b:(lambda j:-j[1] if f else s*j[0]-.55*j[1])(limb(a,q,UP+FORE,b)[0]))
    j,e=limb(a,q,UP+FORE,bend); j,e=np.array(j),np.array(e); d=e-j; d=d/max(hypot(*d),1e-6)
    return _arm(R,p,a,j,e,d,d,s,prop)

WRIST=38.0; ARMS=[]   # how far a hand may turn against its forearm; every arm drawn is noted here for the critic
def wrist(a,j,e,d,dh,P):
    """People bend the wrist about 60 degrees at most and hold it far straighter at rest: the hand is kept within WRIST of the forearm."""
    f=atan2(d[1],d[0]); h=atan2(dh[1],dh[0]); b=(h-f+pi)%(2*pi)-pi; u=np.array(j,float)-a; el=(f-atan2(u[1],u[0])+pi)%(2*pi)-pi
    ARMS.append(dict(wrist=np.degrees(b),elbow=np.degrees(el),up=float(hypot(*u)),fore=float(hypot(*(np.array(e,float)-j))),turn=float(P.turn)))
    b=max(-WRIST*pi/180,min(WRIST*pi/180,b)); return np.array((cos(f+b),sin(f+b)))

def _arm(R,p,a,j,e,d,dh,s,prop):
    """a shoulder, j elbow, e wrist, d along the forearm, dh along the hand."""
    k=p.k; W,L,P=R.W,R.L,R.P; grip=bool(prop); dh=wrist(a,j,e,d,dh,P)
    if prop and prop in stick.PROPS:
        k.save(); q=e+d*.045
        if prop=="torch": k.translate(*q); k.rotate(atan2(d[1],d[0])); k.translate(-q[0],-q[1])  # it points where the arm points
        stick.PROPS[prop](p,*q,replace(P,turn=1.0) if prop=="torch" else P); k.restore()
    bare=W.sleeve!="full"
    if bare: bones(p,a,j,e,.066,.046,L.skin,.022,False)
    hand(R,p,e+d*.012+dh*.022,dh,grip,s)
    if W.sleeve=="none": return e
    if bare: m=a*.42+j*.58; k.set_line_cap(cr.LINE_CAP_BUTT); bones(p,a,a*.5+m*.5,m,.112,.112,W.top,O,True); k.set_line_cap(cr.LINE_CAP_ROUND); return e
    m=e+d*.006; bones(p,a,j,m,.116,.088,W.top,O,True); u=(j-a)/max(hypot(*(j-a)),1e-6)
    dark="%02x%02x%02x"%tuple(int(255*x) for x in SH(W.top,.80)); k.set_line_cap(cr.LINE_CAP_BUTT)
    k.move_to(*(m-d*.030)); k.line_to(*(m+d*.030)); p.ink(.094+1.6*O); k.move_to(*(m-d*.026)); k.line_to(*(m+d*.020)); p.ink(.096,dark); k.set_line_cap(cr.LINE_CAP_ROUND)
    if W.neck!="jacket":
        for b,z,w,n in((a+u*.05,j,.044,9),(j,m-d*.03,.040,9)):
            g=(z-b)/max(hypot(*(z-b)),1e-6); v=np.array([-g[1],g[0]])
            for t in np.linspace(.06,.94,n): c=b*(1-t)+z*t; k.move_to(*(c+v*w)); k.line_to(*(c-g*.012)); k.line_to(*(c-v*w)); p.ink(.0062,INK,.25)
        z=np.array([-d[1],d[0]])
        for x in(-.03,-.015,0,.015,.03): k.move_to(*(m-d*.024+z*x)); k.line_to(*(m+d*.018+z*x)); p.ink(.005,INK,.45)
    else:
        for b,g,t in((a*.45+j*.55,u,1),(j*.5+m*.5,d,-1)): v=np.array([-g[1],g[0]])*t; k.move_to(*(b+v*.044)); k.curve_to(*(b+v*.02-g*.010),*(b-g*.014),*(b-v*.012-g*.006)); p.ink(.009,INK,.4)
    return e

def legs(R):
    W,L,P=R.W,R.L,R.P
    for f,bend,dx,tilt in((P.fl,P.kl,-.078,getattr(P,'pl',0)),(P.fr,P.kr,.078,getattr(P,'pr',0))):
        a=R.B(dx,.05); q=(f[0],f[1]+.035+.05*abs(sin(tilt))); d=hypot(q[0]-a[0],q[1]-a[1])
        j,e=limb(a,q,LEG if f[1]>.02 or P.y<-.06 else max(.30,d*1.0035),bend)
        s=(1 if P.turn>0 else -1) if abs(P.turn)>.22 and not R.back else (1 if dx>0 else -1); y=e[1]-.034; x=e[0]
        _leg(R,a,j,(x,y+.05),s,.62 if abs(P.turn)<=.22 or R.back else 1,tilt,dx)

def _leg(R,a,j,ank,s,n,tilt,dx):
    """a hip, j knee, ank ankle. s is the side the toes point to, n how long the foot looks."""
    W,L,P=R.W,R.L,R.P; p=R.layer(.05); k=p.k; x,y=ank[0],ank[1]-.05; e=ank
    k.save(); k.translate(x,y+.05); k.rotate(-s*tilt); k.translate(-x,-y-.05)
    if W.feet=="bare":
        k.restore(); bones(p,a,j,(x,y+.05),.080,.044,L.skin,.022,calf=.007); k.save(); k.translate(x,y+.05); k.rotate(-s*tilt); k.translate(-x,-y-.05)
        k.move_to(x-s*.026,y+.050); k.curve_to(x-s*.044,y+.020,x-s*.040,y,x-s*.024,y); k.line_to(x+s*.100*n,y); k.curve_to(x+s*.122*n,y+.002,x+s*.118*n,y+.026,x+s*.096*n,y+.030); k.curve_to(x+s*.060*n,y+.036,x+s*.034,y+.044,x+s*.026,y+.062)
        k.set_source_rgb(*RGB(L.skin)); k.fill_preserve(); p.ink(.017)
        for i in range(3): k.move_to(x+s*(.080+.014*i)*n,y+.004); k.line_to(x+s*(.078+.014*i)*n,y+.016); p.ink(.006,INK,.7)
    else:
        def sh(): k.move_to(x-s*.040,y); k.line_to(x-s*.040,y+.066); k.line_to(x+s*.030,y+.066); k.curve_to(x+s*.056*n,y+.054,x+s*.118*n,y+.050,x+s*.118*n,y+.004); k.line_to(x+s*.118*n,y); k.close_path()
        sh(); p.soft(W.shoe,x,y,x,y+.07,.78,1.15); k.fill_preserve(); p.ink(.018)
        k.move_to(x-s*.040,y+.004); k.line_to(x+s*.118*n,y+.004); p.ink(.018,"e9e2d2")
        k.move_to(x-s*.044,y-.006); k.line_to(x+s*.121*n,y-.006); p.ink(.012)
        for i in range(3): k.move_to(x+s*(.028+.020*i)*n,y+.056-.004*i); k.line_to(x+s*(.044+.020*i)*n,y+.040-.003*i); p.ink(.007,"efe9da")
    k.restore()
    if W.legs:
        z=np.array((x,y+.082)); w=.084
        if W.legs[0]=="s": z=np.array(a)*.38+np.array(j)*.62  # shorts
        c=W.legs[-6:]; pts=[a,j,z] if W.legs[0]!="s" else [a,z]
        k.set_line_cap(cr.LINE_CAP_BUTT); bones(p,a,j if len(pts)>2 else np.array(a)*.5+z*.5,z,.112,.086,c,O,False,True); k.set_line_cap(cr.LINE_CAP_BUTT)
        u=z-np.array(j if W.legs[0]!="s" else a); u=u/max(hypot(*u),1e-6); v=np.array([-u[1],u[0]])*(w/2+.018)
        k.move_to(*(z+v)); k.line_to(*(z-v)); p.ink(.018); k.set_line_cap(cr.LINE_CAP_ROUND)
        A,J=np.array(a),(np.array(j) if W.legs[0]!="s" else (np.array(a)+z)/2)
        for t,q in((.40,1),(.80,-1),(1.25,1),(1.62,-1)):  # folds lie across the bone they belong to
            b=A+(J-A)*t if t<1 else J+(z-J)*(t-1); g=(J-A) if t<1 else (z-J); g=g/max(hypot(*g),1e-6); v=np.array([-g[1],g[0]])*q; k.move_to(*(b+v*.040)); k.curve_to(*(b+v*.018+g*.010),*(b+v*.002+g*.012),*(b-v*.012+g*.004)); p.ink(.0075,INK,.36)
    if W.mud:
        r=np.random.default_rng(5+int(dx>0))
        for _ in range(int(34*W.mud)): u,v=r.uniform(-.045,.10),abs(r.normal(0,.10)); p.oval(x+s*u*n if v<.05 else x+r.uniform(-.034,.034),y+v,*(r.uniform(.004,.013,2))); k.set_operator(cr.OPERATOR_ATOP); k.set_source_rgba(.24,.17,.11,.85); k.fill(); k.set_operator(cr.OPERATOR_OVER)

def bean(R,p,gx=1.0,hem=0.0):
    B,f,t=R.B,R.fat*gx,R.tall; w=.82 if R.L.lashes else .96
    f0=f*.95; p.curve([B(-f0,.12-hem),B(-f*w,t*.52),B(-f*.93,t*.82),B(-f*.46,t*.985),B(f*.46,t*.985),B(f*.93,t*.82),B(f*w,t*.52),B(f0,.12-hem),B(f*.80,.010-hem),B(0,-.020-hem),B(-f*.80,.010-hem)],True)

def lap(R):
    """A saree on somebody who sits: over the thighs, round the knees, down to the feet."""
    p=R.layer(.13); k=p.k; L,P,B,f,K=R.L,R.P,R.B,R.fat,R.sk; s=K["sit"]; (kx,ky)=max(K["kp"],key=lambda q:q[0]*s); ax=max(q*s for q in K["ank"])*s; bx=min(q*s for q in K["ank"])*s; hx,hy=B(0,.0); y0=.050; q0,q9=B(-s*f*1.0,.20),B(s*f*.98,.19)
    def sh():
        k.move_to(*q0); k.curve_to(q0[0]-s*.05,q0[1]-.10,hx-s*f*1.22,hy-.02,hx-s*f*1.02,hy-.085); k.curve_to(hx-s*f*.5,hy-.125,hx+s*.02,hy-.115,bx-s*.075,ky-.13); k.curve_to(bx-s*.105,ky-.20,bx-s*.115,y0+.06,bx-s*.105,y0+.012); k.curve_to(bx,y0-.022,ax,y0-.022,ax+s*.085,y0+.010); k.curve_to(ax+s*.080,y0+.09,kx+s*.075,ky-.12,kx+s*.098,ky-.01); k.curve_to(kx+s*.10,ky+.075,kx+s*.02,ky+.105,kx-s*.06,ky+.098); k.curve_to((kx+q9[0])/2,ky+.11,q9[0]+s*.03,q9[1]-.05,*q9); k.close_path()
    sh(); p.soft(L.low_color,min(hx,kx)-.1,y0,max(hx,kx)+.1,hy+.2,.84,1.08); k.fill()
    def deco():
        for i in range(6):   # folds run along the thigh, turn over the knee and fall
            t=i/5; a0=(q9[0]*(1-t)+q0[0]*t,q9[1]-.02-.02*t); k1=(kx+s*(.055-.115*t),ky+.075-.12*t); h=(ax+s*(.055-.17*t),y0-.03)
            for o,c,w,al in((0,INK,.010,.34),(.012,"ffffff",.012,.17)): k.move_to(a0[0],a0[1]+o); k.curve_to(a0[0]+s*.10,a0[1]-.05+o,k1[0]-s*.10,k1[1]+.015+o,k1[0],k1[1]+o); k.curve_to(k1[0]+s*.035+o,k1[1]-.06,h[0]+s*.01+o,h[1]+.14,h[0]+o,h[1]); p.ink(w,c,al)
        for w,y in((.036,y0+.030),(.008,y0+.064)): k.move_to(bx-s*.16,y+.004); k.curve_to(bx,y-.026,ax,y-.026,ax+s*.14,y+.002); p.ink(w,L.trim)
        k.move_to(kx-s*.10,ky-.05); k.curve_to(kx-s*.05,ky-.10,kx,ky-.10,kx+s*.06,ky-.06); p.ink(.030,INK,.13)
    clipd(p,sh,deco); sh(); p.ink(O)

def lap_lungi(R):
    """A lungi on somebody who sits or kneels: over the thighs and round the knees; kneeling it reaches the ground."""
    p=R.layer(.13); k=p.k; L,B,f,K=R.L,R.B,R.fat,R.sk; s=K["sit"]; kx,ky=max(K["kp"],key=lambda q:q[0]*s); hx,hy=B(0,.0); q0,q9=B(-s*f*.99,.19),B(s*f*.97,.18); kneels=ky<.2; ax=(max if s>0 else min)(K["ank"]); bx=(min if s>0 else max)(K["ank"])
    def sh():
        k.move_to(*q0)
        if kneels: k.curve_to(q0[0]-s*.055,q0[1]-.10,bx-s*.055,.14,bx-s*.020,.075); k.curve_to(bx+s*.05,.028,kx-s*.16,.016,kx-s*.03,.018); k.curve_to(kx+s*.075,.020,kx+s*.095,.075,kx+s*.070,.135)
        else: k.curve_to(q0[0]-s*.05,q0[1]-.10,hx-s*f*1.2,hy-.02,hx-s*f*1.0,hy-.085); k.curve_to(hx-s*f*.4,hy-.12,bx-s*.10,ky-.09,bx-s*.080,.165); k.curve_to(bx-s*.02,.140,ax+s*.03,.140,ax+s*.075,.165); k.curve_to(ax+s*.075,.25,kx+s*.085,ky-.10,kx+s*.092,ky-.01); k.curve_to(kx+s*.095,ky+.07,kx+s*.03,ky+.095,kx-s*.05,ky+.092)
        k.curve_to((kx+q9[0])/2+s*.02,(ky+q9[1])/2+.055,q9[0]+s*.03,q9[1]-.05,*q9); k.close_path()
    sh(); p.soft(L.low_color,min(hx,kx)-.1,.0,max(hx,kx)+.1,hy+.2,.84,1.08); k.fill()
    def deco():
        d=np.array([kx-hx,ky-hy]); d/=max(hypot(*d),1e-6); n=np.array([-d[1],d[0]]); o=np.array([hx,hy])
        for u in(d,n):
            v=np.array([-u[1],u[0]])
            for i in range(-14,15): c=o+v*i*.040; j=i%4==0; k.move_to(*(c-u*.8)); k.curve_to(*(c-u*.2+v*.010),*(c+u*.2-v*.012),*(c+u*.8)); p.ink(.013 if j else .0055,L.low_line,.60 if j else .42)
        for t,g in((.25,.02),(.55,-.02),(.80,.015)): a=np.array(q9)*(1-t)+np.array(q0)*t; k.move_to(a[0],a[1]-.02); k.curve_to(a[0]+s*.06,a[1]-.09+g,kx-s*.12,ky+.02-.06*t,kx-s*.02,ky-.02-.05*t); p.ink(.011,INK,.36)
    clipd(p,sh,deco); sh(); p.ink(O)

SQUAT=[False]  # rising from the floor seen from the front: the cloth hangs between the knees
def skirt(R,kind):
    if SQUAT[0]: return squat_lungi(R)
    if getattr(R,"sk",None) and R.sk.get("sit") and kind=="lungi": return lap_lungi(R)
    if getattr(R,"sk",None) and R.sk.get("sit") and kind=="saree": return lap(R)
    p=R.layer(.17); k=p.k; W,L,P,B,f=R.W,R.L,R.P,R.B,R.fat; col=L.low_color
    y0=.175 if kind=="lungi" else .085
    a,b=min(P.fl[0],P.fr[0],P.x-f*.75)-.075,max(P.fl[0],P.fr[0],P.x+f*.75)+.075; u=max(P.fl[1],P.fr[1])*.5
    K=getattr(R,"sk",None); kl,kr=a,b
    if K: a,b=min(K["ank"])-.062+K["sway"],max(K["ank"])+.062+K["sway"]; a,b=min(a,P.x-f*.62),max(b,P.x+f*.62); kl,kr=min(min(K["knee"])-.062,a+.05),max(max(K["knee"])+.062,b-.05); u=K["up"]*.5
    q=[B(-f*.96,.17),(a,y0+(u if K and K["ank"][0]<K["ank"][1] else u*.3)),((a+b)/2,y0-.022),(b,y0+(u*.3 if K and K["ank"][0]<K["ank"][1] else u)),B(f*.96,.17)]
    def sk():
        k.move_to(*q[0]); k.curve_to(q[0][0]-.02,q[0][1]-.12,min(kl,q[1][0]) if K else q[1][0],q[1][1]+.17,*q[1]); k.curve_to(q[1][0]+.08,q[1][1]-.03,q[2][0]-.06,q[2][1],*q[2]); k.curve_to(q[2][0]+.06,q[2][1],q[3][0]-.08,q[3][1]-.03,*q[3]); k.curve_to(max(kr,q[3][0]) if K else q[3][0],q[3][1]+.17,q[4][0]+.02,q[4][1]-.12,*q[4]); k.close_path()
    sk(); p.soft(col,a,y0,b,y0+.5,.84,1.06); k.fill()
    def deco():
        A,Z=np.array(q[0]),np.array(q[4])
        if kind=="lungi":
            for i in range(17):
                t=i/16; c=A*(1-t)+Z*t; w=.013 if i%4==0 else .0055; k.move_to(*c); k.curve_to(c[0],c[1]-.15,a+(b-a)*t+.008*sin(i*2),y0+.2,a+(b-a)*t,y0-.04); p.ink(w,L.low_line,.60 if i%4==0 else .42)
            for i in range(13):
                y=y0+.012+i*.036; k.move_to(a-.1,y); k.curve_to(a+.05,y-.020,b-.05,y-.020,b+.1,y); p.ink(.013 if i%4==0 else .0055,L.low_line,.60 if i%4==0 else .42)
        else:
            k.move_to(a-.1,y0+.040); k.curve_to(a,y0+.014,b,y0+.014,b+.1,y0+.040+u); p.ink(.040,L.trim); k.move_to(a-.1,y0+.075); k.curve_to(a,y0+.049,b,y0+.049,b+.1,y0+.075+u); p.ink(.009,L.trim)
        s=1 if P.turn>=0 else -1
        for t,g,al in((.30,.05,.30),(.46,-.03,.50),(.55,.03,.60),(.64,.05,.45),(.80,.02,.28)):  # pleats fall from the knot
            c=A*(1-t)+Z*t; X=a+(b-a)*(.5+(t-.5)*1.15)
            k.move_to(c[0],c[1]-.02); k.curve_to(c[0]+g*s,c[1]-.16,X-g*s,y0+.18,X,y0-.02); p.ink(.010,INK,al*.75); k.move_to(c[0]+.012,c[1]-.02); k.curve_to(c[0]+.012+g*s,c[1]-.16,X+.014-g*s,y0+.18,X+.014,y0-.02); p.ink(.012,"ffffff",al*.22)
    clipd(p,sk,deco); sk(); p.ink(O)
    if kind=="lungi":  # the knot
        c=B(P.turn*f*.35,.155)
        if not R.back:
            for s in(-1,1): p.oval(c[0]+s*.022,c[1]-.012,.030,.022,s*.5); p.soft(col,c[0]-.03,c[1]-.03,c[0]+.03,c[1]+.02,.8,1.15); k.fill_preserve(); p.ink(.014)

def squat_lungi(R):
    """A lungi on somebody who gets up from the floor: tight over both knees, from the waist to above the ankles."""
    p=R.layer(.16); k=p.k; L,B,f=R.L,R.B,R.fat; (xf,yf),(xn,yn)=R.sk["kp"]; (l,ly),(r,ry)=sorted([(xf,yf),(xn,yn)]); a,b=min(R.sk["ank"]),max(R.sk["ank"]); wl,wr=B(-f*.96,.17),B(f*.96,.17); y0=.150+.03*min(1,max(0,(R.P.y+HIP-.2)/.4)); hl,hr=(min(a-.07,l*.62)),(max(b+.07,r*.62)); e=.070
    def sk():
        k.move_to(*wl); k.curve_to(wl[0]-.05,wl[1]+.0,l-e*.6,ly+e*1.25,l-e,ly+.004); k.curve_to(l-e*1.05,ly-.09,hl-.02,y0+.07,hl,min(y0,ly-.05)); k.curve_to(hl+.08,min(y0,ly-.05)-.022,hr-.08,min(y0,ry-.05)-.022,hr,min(y0,ry-.05)); k.curve_to(hr+.02,y0+.07,r+e*1.05,ry-.09,r+e,ry+.004); k.curve_to(r+e*.6,ry+e*1.25,wr[0]+.05,wr[1],*wr); k.close_path()
    sk(); p.soft(L.low_color,l,.1,r,.5,.82,1.10); k.fill(); m=(wl[0]+wr[0])/2,(wl[1]+wr[1])/2; lo=min(y0,ly-.05)
    def deco():
        for i in range(-8,9):
            j=i%4==0; t=i/8; X=(l-e if t<0 else r+e)*abs(t)+m[0]*(1-abs(t)); Y=(ly if t<0 else ry); k.move_to(m[0]+(wr[0]-m[0])*t,m[1]+.02); k.curve_to(X*.8,Y+.10,X,Y,(hl if t<0 else hr)*abs(t)+m[0]*(1-abs(t)),lo-.04); p.ink(.013 if j else .0055,L.low_line,.60 if j else .42)
        for i in range(14): y=lo+i*.036; k.move_to(l-.2,y); k.curve_to(l*.5,y+.020,r*.5,y+.020,r+.2,y); p.ink(.013 if i%4==1 else .0055,L.low_line,.60 if i%4==1 else .42)
        for q,kx,ky in((-1,l,ly),(1,r,ry)): k.move_to(m[0]+q*.03,m[1]-.02); k.curve_to(m[0]+q*.05,m[1]-.07,kx*.7,ky+.01,kx*.55,lo+.02); p.ink(.012,INK,.36); k.move_to(kx-q*.02,ky-.01); k.curve_to(kx*.9,ky-.06,kx*.7,lo+.08,kx*.5,lo); p.ink(.010,INK,.30)
    clipd(p,sk,deco); sk(); p.ink(O)

def torso(R):
    p=R.layer(.17); k=p.k; W,L,P,B,f,t=R.W,R.L,R.P,R.B,R.fat,R.tall; m=0 if R.back else P.turn*f*.45
    sh=lambda: bean(R,p); ln=lambda *q,w=.010,c=INK,a=.8:(k.move_to(*B(*q[0])),[k.line_to(*B(*z)) for z in q[1:]],p.ink(w,c,a))
    sh(); p.soft(L.skin if W.neck=="genji" else W.top,*B(-f,0),*B(f,t),.86,1.05); k.fill()
    def deco():
        if W.neck in("knit","kidknit"):
            for r_,y in enumerate(np.arange(.075,t*1.02,.026)):  # stitches, row by row
                for x in np.arange(-f*1.1,f*1.1,.026): x+= .013*(r_%2)*0; bow=-.020*(1-(x/f)**2)
                for x in np.arange(-f*1.12,f*1.12,.026):
                    bow=-.018*(1-min(1,(x/f)**2)); ln((x,y+bow+.012),(x+.013,y+bow),(x+.026,y+bow+.012),w=.0058,a=.24)
            if W.neck=="knit":
                for c in((m-.080,m+.080) if not R.back else (-.08,.08)):  # two cables
                    ln((c-.036,-.02),(c-.036,t),w=.007,a=.45); ln((c+.036,-.02),(c+.036,t),w=.007,a=.45)
                    for i in range(8):
                        y=.055+i*.066; k.move_to(*B(c-.026,y)); k.curve_to(*B(c-.026,y+.030),*B(c+.026,y+.030),*B(c+.026,y+.060)); p.ink(.026,INK,.55); k.move_to(*B(c-.026,y)); k.curve_to(*B(c-.026,y+.030),*B(c+.026,y+.030),*B(c+.026,y+.060)); p.ink(.015,"%02x%02x%02x"%tuple(int(255*z) for z in SH(W.top,1.22)))
            else:
                for i,(y,c) in enumerate(((.20,L.trim),(.255,"f3ead6"),(.31,L.trim))): k.move_to(*B(-f*1.2,y)); k.curve_to(*B(-f*.4,y-.020),*B(f*.4,y-.020),*B(f*1.2,y)); p.ink(.030,c)
                for x in np.arange(-f*1.1,f*1.1,.044): ln((x,.262),(x+.011,.244),(x+.022,.262),w=.008,c=W.top,a=1)
            k.move_to(*B(-f*1.2,.040)); k.curve_to(*B(-f*.4,.012),*B(f*.4,.012),*B(f*1.2,.040)); p.ink(.074,"%02x%02x%02x"%tuple(int(255*z) for z in SH(W.top,.82)))
            for x in np.arange(-f*1.1,f*1.1,.020): ln((x,-.03),(x,.066),w=.006,a=.42)
        elif W.neck=="genji":
            def v():
                k.move_to(*B(-f*1.2,-.1)); k.line_to(*B(-f*1.2,t*.52)); k.curve_to(*B(-f*.74,t*.58),*B(-f*.64,t*.78),*B(-f*.60,t*1.1)); k.line_to(*B(-f*.34,t*1.1)); y=.60 if not R.back else .82
                k.curve_to(*B(-f*.30+m,t*y),*B(f*.30+m,t*y),*B(f*.34,t*1.1)); k.line_to(*B(f*.60,t*1.1)); k.curve_to(*B(f*.64,t*.78),*B(f*.74,t*.58),*B(f*1.2,t*.52)); k.line_to(*B(f*1.2,-.1)); k.close_path()
            v(); p.soft(W.top,*B(-f,0),*B(f,t),.86,1.04); k.fill_preserve(); p.ink(.013)
            for x in np.arange(-f,f,.017): ln((x,0),(x,t*.60),w=.0035,a=.20)
            for x,y,g in((-.5,.24,.05),(.35,.30,-.05),(-.1,.14,.06),(.6,.14,-.03)): k.move_to(*B(x*f,y)); k.curve_to(*B(x*f+g,y-.02),*B(x*f+g,y-.06),*B(x*f+g*1.8,y-.08)); p.ink(.012,INK,.07)
            for x,y in((-.55,.33),(.42,.12)): p.oval(*B(x*f,y),.020,.013); k.set_source_rgba(.45,.36,.25,.22); k.fill()
            if not R.back: k.move_to(*B(m-.045,t*.86)); k.curve_to(*B(m-.02,t*.83),*B(m-.01,t*.82),*B(m-.008,t*.80)); k.move_to(*B(m+.045,t*.86)); k.curve_to(*B(m+.02,t*.83),*B(m+.01,t*.82),*B(m+.008,t*.80)); p.ink(.008,INK,.45)
        elif W.neck=="saree":
            k.move_to(*B(-f*1.2,.10)); k.line_to(*B(-f*1.2,t*1.1)); k.line_to(*B(f*1.2,t*1.1)); k.line_to(*B(f*1.2,-.1)); k.close_path(); p.soft(L.low_color,*B(-f,0),*B(f,t),.84,1.05); k.fill()
            for i,x in enumerate((-.75,-.40,-.05,.30,.62)): k.move_to(*B(f*1.1,.02+.05*i)); k.curve_to(*B(f*.4,t*.35+.02*i),*B(x*f*.7,t*.62),*B(x*f*.75-.02,t*1.05)); p.ink(.008,INK,.34); k.move_to(*B(f*1.1,.032+.05*i)); k.curve_to(*B(f*.4,t*.35+.032*i),*B(x*f*.7+.012,t*.62),*B(x*f*.75-.008,t*1.05)); p.ink(.010,"ffffff",.25)
            k.move_to(*B(f*1.15,-.02)); k.curve_to(*B(f*.3,t*.22),*B(-f*.7,t*.45),*B(-f*1.0,t*.95)); p.ink(.036,L.trim); k.move_to(*B(f*1.15,.030)); k.curve_to(*B(f*.35,t*.29),*B(-f*.60,t*.50),*B(-f*.88,t*.98)); p.ink(.008,L.trim)
        elif W.neck=="shirt":   # a thin cotton shirt with checks, buttons and a pocket
            for i,x in enumerate(np.arange(-f*1.15,f*1.15,.042)): ln((x,-.05),(x*1.02,t),w=.007 if i%2 else .015,c="f1ead8",a=.38)
            for i,y in enumerate(np.arange(-.04,t,.042)): k.move_to(*B(-f*1.2,y+.008)); k.curve_to(*B(-f*.4,y-.010),*B(f*.4,y-.010),*B(f*1.2,y+.008)); p.ink(.007 if i%2 else .015,"f1ead8",.34)
            if not R.back:
                ln((m+.018,-.04),(m+.018,t*.92),w=.007,a=.5); [(p.oval(*B(m,.07+.085*i),.008,.008),k.set_source_rgb(*RGB("f4efe2")),k.fill_preserve(),p.ink(.004)) for i in range(5)]
                for q in(-1,1): k.move_to(*B(m,t*.86)); k.line_to(*B(m+q*.075,t*.76)); k.line_to(*B(m+q*.125,t*.98)); k.line_to(*B(m+q*.03,t*1.02)); k.close_path(); k.set_source_rgb(*SH(W.top,1.12)); k.fill_preserve(); p.ink(.012)
        elif W.neck=="jacket":
            if not R.back:
                k.move_to(*B(m-.05,t*1.1)); k.line_to(*B(m-.035,-.1)); k.line_to(*B(m+.045,-.1)); k.line_to(*B(m+.05,t*1.1)); k.close_path(); k.set_source_rgb(*RGB("d9c48f")); k.fill()
                for q in(-1,1): ln((m+q*.042,-.05),(m+q*.050,t*.9),w=.014); ln((m+q*.056,-.05),(m+q*.064,t*.9),w=.006,c="d8d2c2",a=.9)
                for q in(-1,1): k.rectangle(*B(m+q*.112-.040,.105),.080,.090); k.set_source_rgb(*SH(W.top,.88)); k.fill_preserve(); p.ink(.010); ln((m+q*.112-.040,.170),(m+q*.112+.040,.170),w=.009)
            for x,y,g in((-.8,.35,.05),(.8,.33,-.05),(-.7,.22,.04)): k.move_to(*B(x*f,y)); k.curve_to(*B(x*f+g,y-.01),*B(x*f+g,y-.05),*B(x*f+g*1.7,y-.06)); p.ink(.009,INK,.4)
            k.move_to(*B(-f*1.2,.030)); k.line_to(*B(f*1.2,.030)); p.ink(.062,"%02x%02x%02x"%tuple(int(255*z) for z in SH(W.top,.72)))
        g=cr.LinearGradient(*B(0,t*.70),*B(0,t)); g.add_color_stop_rgba(0,.10,.05,.08,0); g.add_color_stop_rgba(1,.10,.05,.08,.38); k.set_source(g); k.paint()
    clipd(p,sh,deco); sh(); p.ink(O)
    if W.neck in("knit","kidknit"):  # shirt collar or rolled neck
        k.move_to(*B(-f*.86,.006)); k.curve_to(*B(-f*.4,-.026),*B(f*.4,-.026),*B(f*.86,.006)); p.ink(.030); k.move_to(*B(-f*.84,-.002)); k.curve_to(*B(-f*.4,-.032),*B(f*.4,-.032),*B(f*.84,-.002)); p.ink(.015,'dfe4ea')
        if W.neck=="knit" and not R.back:
            for q in(-1,1): k.move_to(*B(m,t*.86)); k.line_to(*B(m+q*.085,t*.80)); k.line_to(*B(m+q*.120,t*.98)); k.line_to(*B(m+q*.03,t*1.02)); k.close_path(); k.set_source_rgb(*RGB("dfe4ea")); k.fill_preserve(); p.ink(.013)
        else: tube(p,[B(-.115,t*.955),B(0,t*.90),B(.115,t*.955)],.050,W.top,.018,.86)
    if W.bag:  # cotton side bag
        s=-1 if R.back else 1; B0=B; B=lambda x,y:B0(s*x,y); ln=lambda *q,w=.010,c=INK,a=.8:(k.move_to(*B(*q[0])),[k.line_to(*B(*z)) for z in q[1:]],p.ink(w,c,a))
        tube(p,[B(-.125,t*.93),B(.02,t*.52),B(f*.94,.12)],.022,"b7552f",.011)
        w_=getattr(R,'sk',None); k.save()
        if w_: c_=B(f*1.1,.14); k.translate(*c_); k.rotate(w_['swing']); k.translate(-c_[0],-c_[1])
        def bg(): k.move_to(*B(f*.62,.13)); k.line_to(*B(f*1.62,.13)); k.curve_to(*B(f*1.72,-.02),*B(f*1.72,-.10),*B(f*1.60,-.155)); k.curve_to(*B(f*1.2,-.18),*B(f*.9,-.18),*B(f*.60,-.155)); k.curve_to(*B(f*.52,-.08),*B(f*.54,.04),*B(f*.62,.13)); k.close_path()
        bg(); p.soft("c8693a",*B(f*.6,-.15),*B(f*1.6,.13),.78,1.12); k.fill()
        def bd():
            for y,c in((.05,"f0d9a0"),(.025,"4a3028"),(-.085,"f0d9a0"),(-.11,"4a3028")): ln((f*.4,y),(f*1.9,y),w=.012,c=c,a=.95)
            for i in range(6): x=f*(.70+.17*i); ln((x-.012,-.030),(x,-.012),(x+.012,-.030),(x,-.048),(x-.012,-.030),w=.008,c="f0d9a0",a=.95)
        clipd(p,bg,bd); bg(); p.ink(.020)
        tube(p,[B(f*.66,.14),B(f*1.10,.165),B(f*1.58,.14)],.038,"8a4a28",.013); k.restore()  # folded shawl looks out

def wrap(R):
    """An old woman's woollen shawl over the shoulders and upper arms, open in front."""
    p=R.layer(.15); k=p.k; B,f,t,c=R.B,R.fat,R.tall,R.W.wrap; m=0 if R.back else R.P.turn*f*.5
    def sh():
        k.move_to(*B(-.10,t*1.02)); k.curve_to(*B(-f*1.25,t*.98),*B(-f*1.62,t*.74),*B(-f*1.60,t*.36)); k.curve_to(*B(-f*1.2,t*.27),*B(-f*.6,t*.22),*B(m-.030,t*.17))
        if R.back: k.curve_to(*B(f*.6,t*.22),*B(f*1.2,t*.27),*B(f*1.60,t*.36))
        else: k.curve_to(*B(m-.05,t*.45),*B(m-.045,t*.62),*B(m,t*.80)); k.curve_to(*B(m+.055,t*.62),*B(m+.075,t*.45),*B(m+.075,t*.16)); k.curve_to(*B(f*.9,t*.24),*B(f*1.3,t*.29),*B(f*1.60,t*.38))
        k.curve_to(*B(f*1.62,t*.74),*B(f*1.25,t*.98),*B(.10,t*1.02)); k.close_path()
    sh(); p.soft(c,*B(-f*1.4,t*.2),*B(f*1.2,t),.76,1.18); k.fill()
    def deco():
        for q in(-1.35,-1.05,-.70,-.40,.55,.90,1.25): k.move_to(*B(q*f*.40,t*.98)); k.curve_to(*B(q*f*.8,t*.80),*B(q*f*1.1,t*.50),*B(q*f*1.08,t*.12)); p.ink(.010,INK,.34); k.move_to(*B(q*f*.40+.013,t*.98)); k.curve_to(*B(q*f*.8+.013,t*.80),*B(q*f*1.1+.013,t*.50),*B(q*f*1.08+.013,t*.12)); p.ink(.010,"ffffff",.16)
        for i in range(24): y=t*(.12+.038*i); k.move_to(*B(-f*2,y+.03)); k.curve_to(*B(-f*.6,y-.02),*B(f*.6,y-.02),*B(f*2,y+.03)); p.ink(.0032,INK,.22)
        for d_ in(.030,.050): k.move_to(*B(-f*1.7,t*.36+d_)); k.curve_to(*B(-f*1.2,t*.27+d_),*B(-f*.6,t*.22+d_),*B(m-.02,t*.17+d_)); k.move_to(*B(m+.07,t*.16+d_)); k.curve_to(*B(f*.9,t*.24+d_),*B(f*1.3,t*.29+d_),*B(f*1.7,t*.38+d_)); p.ink(.007,"c9a86a",.9)
    clipd(p,sh,deco); sh(); p.ink(O)

def shawl(R):
    """A brown woollen chador: it slopes from the neck, bends round the elbows, and one end is thrown over the shoulder."""
    p=R.layer(.15); k=p.k; B,f,t=R.B,R.fat,R.tall; bk=R.back; m=0 if bk else R.P.turn*f*.35; c="5b3a2a"; hem="b08a5a"
    def wide(q,w,al,c=INK,n=4):   # a soft fold: many thin veils over each other
        for z in range(n): k.move_to(*B(*q[0])); k.curve_to(*B(*q[1]),*B(*q[2]),*B(*q[3])); p.ink(w*(1-z/n*.8),c,al/n*1.5)
    def sh():
        k.move_to(*B(-.105,t*1.02)); k.curve_to(*B(-f*.72,t*.97),*B(-f*1.02,t*.88),*B(-f*1.14,t*.68)); k.curve_to(*B(-f*1.26,t*.48),*B(-f*1.44,t*.32),*B(-f*1.42,t*.19)); k.curve_to(*B(-f*1.40,t*.08),*B(-f*1.16,t*.04),*B(-f*1.10,-.03)); k.curve_to(*B(-f*1.08,-.08),*B(-f*1.08,-.10),*B(-f*1.02,-.135))
        k.curve_to(*B(-f*.6,-.175),*B(-f*.2,-.150),*B(f*.25,-.125)); k.curve_to(*B(f*.6,-.105),*B(f*.85,-.100),*B(f*1.06,-.070)); k.curve_to(*B(f*1.10,-.02),*B(f*1.20,t*.05),*B(f*1.38,t*.16)); k.curve_to(*B(f*1.46,t*.30),*B(f*1.26,t*.48),*B(f*1.15,t*.68)); k.curve_to(*B(f*1.03,t*.88),*B(f*.72,t*.97),*B(.105,t*1.02)); k.close_path()
    sh(); p.soft(c,*B(-f*1.3,-.1),*B(f*1.1,t),.80,1.14); k.fill()
    def weave(a=.15):
        for i in range(46): y=-.24+i*.019; k.move_to(*B(-f*2,y)); k.curve_to(*B(-f*.5,y-.02),*B(f*.5,y-.02),*B(f*2,y)); p.ink(.0032,INK,a)
    def deco():
        weave()
        # cloth hangs in loops between the shoulders and is pulled to the elbows
        for y,d,w,al in((.86,.10,.030,.24),(.70,.15,.036,.26),(.50,.17,.040,.26),(.28,.15,.036,.22)): wide([(-f*1.05,t*y),(-f*.45,t*y-d),(f*.35,t*y-d),(f*1.1,t*(y+.06))],w,al); wide([(-f*1.0,t*y+.026),(-f*.45,t*y-d+.028),(f*.35,t*y-d+.028),(f*1.05,t*(y+.06)+.026)],w*.6,.13,"e0b48a",3)
        for q in(-1,1): wide([(q*f*.62,t*.90),(q*f*.98,t*.70),(q*f*1.02,t*.45),(q*f*1.30,t*.20)],.030,.26); wide([(q*f*1.30,t*.17),(q*f*.95,t*.16),(q*f*.80,t*.05),(q*f*.72,-.14)],.032,.30); wide([(q*f*1.34,t*.24),(q*f*1.0,t*.24),(q*f*.6,t*.14),(q*f*.4,-.02)],.026,.20)
        for w,o in((.020,.040),(.006,.066)): k.move_to(*B(-f*1.2,-.135+o)); k.curve_to(*B(-f*.6,-.178+o),*B(-f*.2,-.152+o),*B(f*.25,-.127+o)); k.curve_to(*B(f*.6,-.107+o),*B(f*.85,-.102+o),*B(f*1.2,-.066+o)); p.ink(w,hem,.62)
    clipd(p,sh,deco); sh(); p.ink(O)
    # the end thrown over the shoulder, a cloth of its own
    p=R.layer(.075); k=p.k; s=1 if bk else (-1 if R.P.turn>=0 else 1)
    if bk:
        q=[(s*f*.30,t*1.00),(s*f*1.00,t*.86),(s*f*.86,t*.20),(s*f*.62,-.235),(s*f*.02,-.200),(s*f*.10,t*.40)]
        def en(): k.move_to(*B(*q[0])); k.curve_to(*B(s*f*.62,t*1.0),*B(s*f*.90,t*.95),*B(*q[1])); k.curve_to(*B(s*f*1.05,t*.60),*B(s*f*.92,t*.40),*B(*q[2])); k.curve_to(*B(s*f*.80,.02),*B(s*f*.66,-.12),*B(*q[3])); k.curve_to(*B(s*f*.4,-.245),*B(s*f*.2,-.205),*B(*q[4])); k.curve_to(*B(s*f*.12,-.05),*B(s*f*.0,t*.2),*B(*q[5])); k.curve_to(*B(s*f*.18,t*.65),*B(s*f*.10,t*.85),*B(*q[0])); k.close_path()
        folds=[[(s*f*(.40+.17*i),t*.95),(s*f*(.34+.20*i),t*.6),(s*f*(.24+.21*i),t*.3),(s*f*(.10+.17*i),-.24)] for i in range(4)]; e0,e1=q[4],q[3]
    else:
        q=[(s*f*.20,t*.99),(s*f*1.02,t*.84),(-s*f*1.22,t*.16),(-s*f*1.16,t*.40)]
        def en(): k.move_to(*B(*q[0])); k.curve_to(*B(s*f*.6,t*.99),*B(s*f*.9,t*.94),*B(*q[1])); k.curve_to(*B(s*f*.95,t*.62),*B(s*f*.2,t*.20),*B(*q[2])); k.curve_to(*B(-s*f*1.30,t*.24),*B(-s*f*1.28,t*.34),*B(*q[3])); k.curve_to(*B(-s*f*.5,t*.50),*B(-s*f*.05,t*.72),*B(*q[0])); k.close_path()
        folds=[[(s*f*(.35+.16*i),t*.95),(s*f*(.18+.18*i),t*(.72-.05*i)),(-s*f*.4,t*(.44-.06*i)),(-s*f*1.25,t*(.38-.05*i))] for i in range(4)]; e0=e1=None
    en(); p.soft(c,*B(-f,-.1),*B(f,t),.90,1.24); k.fill()
    def d2():
        weave(.12)
        for z in folds: wide(z,.022,.30); wide([(x+.016,y) for x,y in z],.014,.15,"e0b48a",3)
        if e0:
            for w,o in((.022,.036),(.007,.064),(.007,.084)): k.move_to(*B(e0[0]-s*.03,e0[1]+o)); k.curve_to(*B(s*f*.2,-.205+o),*B(s*f*.4,-.245+o),*B(e1[0]+s*.03,e1[1]+o)); p.ink(w,hem,.70)
    clipd(p,en,d2); en(); p.ink(O*.72)
    if e0:
        for i in range(13): u=i/12; x,y=e0[0]*(1-u)+e1[0]*u,e0[1]*(1-u)+e1[1]*u-.012*sin(pi*u); k.move_to(*B(x,y)); k.line_to(*B(x+.004*sin(i*9),y-.040)); p.ink(.011); k.move_to(*B(x,y)); k.line_to(*B(x+.004*sin(i*9),y-.036)); p.ink(.005,hem)
    q=[B(-.150,t*.985),B(-.09,t*.90),B(m*.4,t*.875),B(.09,t*.90),B(.150,t*.985)]; tube(p,q,.060,c,.016,1.10); p.curve([(x,y+.010) for x,y in q]); p.ink(.007,INK,.35)

# ---- heads --------------------------------------------------------------------------------------------------------
RX,RY=.300,.288
def skull(p):
    p.curve([(0,RY),(RX*.74,RY*.75),(RX,RY*.02),(RX*.80,-RY*.70),(0,-RY),(-RX*.80,-RY*.70),(-RX,RY*.02),(-RX*.74,RY*.75)],True)

def strands(p,shape,n,seed,c,a,lo,hi,flow):
    k=p.k; r=np.random.default_rng(seed)
    def f():
        for _ in range(n):
            x=r.uniform(-.36,.36); y=r.uniform(lo,hi); d=flow(x,y); l=r.uniform(.05,.12); k.move_to(x,y); k.curve_to(x+d[0]*l*.4,y+d[1]*l*.4,x+d[0]*l*.8,y+d[1]*l*.7,x+d[0]*l,y+d[1]*l*.9); p.ink(r.uniform(.003,.0065),c,a*r.uniform(.4,1))
    clipd(p,shape,f)

SAJIB=([(-.302,-.030),(-.345,.10),(-.325,.25),(-.235,.315),(-.15,.395),(.06,.415),(.18,.365),(.29,.33),(.345,.22),(.312,.050)],
 [(.312,.050),(.298,.095),(.285,.125),(.262,.150),(.225,.135),(.20,.165),(.165,.205),(.13,.150),(.075,.165),(.045,.190),(.0,.140),(-.06,.150),(-.095,.180),(-.135,.135),(-.185,.140),(-.215,.150),(-.245,.095),(-.258,.03),(-.262,-.035)])
BABA=([(-.300,-.045),(-.338,.08),(-.315,.21),(-.235,.275),(-.13,.345),(.10,.350),(.20,.300),(.30,.25),(.335,.13),(.304,-.005)],
 [(.304,-.005),(.292,.06),(.275,.105),(.250,.130),(.235,.185),(.200,.225),(.150,.232),(.10,.205),(.03,.200),(-.03,.222),(-.10,.240),(-.175,.225),(-.215,.165),(-.245,.10),(-.258,.03),(-.264,-.045)])
def rolling(p,W,P):
    """The same hair on a head that turns: its outline goes over from one side to the other instead of being mirrored in one picture."""
    k=p.k; L=W.look; g=max(-1.0,min(1.0,P.turn/.40)); g=g*(1.5-.5*g*g); u=(1+g)/2; sj=W.hair in("sajib","kid"); A,B=SAJIB if sj else BABA; mir=lambda q:[(-x,y) for x,y in reversed(q)]; mix=lambda a,b:[(x0*(1-u)+x1*u,y0*(1-u)+y1*u) for (x0,y0),(x1,y1) in zip(a,b)]; O_,I_=mix(mir(A),A),mix(mir(B),B)
    def h():
        k.move_to(*O_[0]); [k.curve_to(*O_[i],*O_[i+1],*O_[i+2]) for i in range(1,len(O_),3)]; k.line_to(*I_[0]); [k.curve_to(*I_[i],*I_[i+1],*I_[i+2]) for i in range(1,len(I_),3)]; k.close_path()
    h()
    if sj: p.soft(L.hair,-.2*g,.05,.15*g,.40,.75,2.1)
    else: p.soft(L.hair,-.2*g,.0,.1*g,.33,.85,1.7)
    k.fill()
    for s,a in((1,u),(-1,1-u)):   # the strands of one side fade as those of the other come
        if a<.02: continue
        k.save(); k.scale(s,1); clip_=lambda:(k.save(),k.scale(s,1),h(),k.restore())
        if sj: f=lambda x,y:(.9,-.25-(x+.1)*1.6); strands(p,clip_,170,4,"7d675c",.42*a,.10,.36,f); strands(p,clip_,120,9,"120b0a",.55*a,.08,.36,f)
        else: f=lambda x,y:(.85,-.25-(x+.1)*1.3); strands(p,clip_,190,2,"d9d2ca" if W.age else "6b574c",.55*a,-.05,.32,f); strands(p,clip_,110,7,"3a322f" if W.age else "120b0a",.5*a,-.05,.32,f)
        k.restore()
    h(); p.ink(.022 if sj else .020)
    if sj:
        for (x1,y1,a1,b1),(x0,y0,a0,b0) in zip(((.02,.385,.05,.045),(-.10,.375,-.03,.05),(.13,.375,.08,.03)),((-.02,.385,-.05,.045),(-.13,.375,-.08,.03),(.10,.375,.03,.05))):
            x,y,a,b=(q*(1-u)+r*u for q,r in zip((x0,y0,a0,b0),(x1,y1,a1,b1))); k.move_to(x-.02*g-.012*(1-abs(g)),y-.01); k.curve_to(x,y+b*.6,x+a*.5,y+b,x+a,y+b); k.curve_to(x+a*.6,y+b*.5,x+.03*g+.012*(1-abs(g)),y,x+.03*g+.012*(1-abs(g)),y-.012); k.set_source_rgb(*RGB(L.hair)); k.fill_preserve(); p.ink(.012)

def hair(p,W,P,back):
    if getattr(P,"glide",False) and not back and W.hair in("sajib","kid","baba"): return rolling(p,W,P)
    k=p.k; L=W.look; s=1 if P.turn>=0 else -1; T=0 if back else P.turn; kind=W.hair; k.save()
    if getattr(P,"glide",False) and kind=="muffler": s=max(-1.0,min(1.0,P.turn/.40))
    if kind in("sajib","kid"):
        k.scale(s,1); t=abs(T)
        def h():
            if back: p.curve([(-.312,-.10),(-.325,.06),(-.29,.24),(-.17,.355),(.02,.385),(.20,.345),(.305,.22),(.325,.05),(.312,-.10),(.262,-.20),(.19,-.215),(.13,-.262),(.05,-.240),(0,-.272),(-.06,-.240),(-.13,-.262),(-.19,-.215),(-.262,-.20)],True); return
            k.move_to(-.302,-.030); k.curve_to(-.345,.10,-.325,.25,-.235,.315); k.curve_to(-.15,.395,.06,.415,.18,.365); k.curve_to(.29,.33,.345,.22,.312,.050)
            k.curve_to(.298,.095,.285,.125,.262,.150); k.curve_to(.225,.135,.20,.165,.165,.205); k.curve_to(.13,.150,.075,.165,.045,.190); k.curve_to(.0,.140,-.06,.150,-.095,.180); k.curve_to(-.135,.135,-.185,.140,-.215,.150); k.curve_to(-.245,.095,-.258,.03,-.262,-.035); k.close_path()
        h(); p.soft(L.hair,-.2,.05,.15,.40,.75,2.1); k.fill()
        strands(p,h,170,4,"7d675c",.42,-.24 if back else .10,.36,(lambda x,y:(x*3.2,-.5-1.2*max(0,.25-y))) if back else (lambda x,y:(.9,-.25-(x+.1)*1.6))); strands(p,h,120,9,"120b0a",.55,-.24 if back else .08,.36,(lambda x,y:(x*3.2,-.5-1.2*max(0,.25-y))) if back else (lambda x,y:(.9,-.25-(x+.1)*1.6)))
        h(); p.ink(.022)
        if not back:
            for x,y,a,b in((.02,.385,.05,.045),(-.10,.375,-.03,.05),(.13,.375,.08,.03)): k.move_to(x-.02,y-.01); k.curve_to(x,y+b*.6,x+a*.5,y+b,x+a,y+b); k.curve_to(x+a*.6,y+b*.5,x+.03,y,x+.03,y-.012); k.set_source_rgb(*RGB(L.hair)); k.fill_preserve(); p.ink(.012)
    elif kind=="baba":
        k.scale(s,1)
        def h():
            if back: p.curve([(-.312,-.10),(-.325,.06),(-.285,.22),(-.15,.315),(.0,.325),(.15,.315),(.285,.22),(.325,.05),(.312,-.10),(.25,-.195),(.12,-.235),(0,-.24),(-.12,-.235),(-.25,-.195)],True); return
            k.move_to(-.300,-.045); k.curve_to(-.338,.08,-.315,.21,-.235,.275); k.curve_to(-.13,.345,.10,.350,.20,.300); k.curve_to(.30,.25,.335,.13,.304,-.005)
            k.curve_to(.292,.06,.275,.105,.250,.130); k.curve_to(.235,.185,.200,.225,.150,.232); k.curve_to(.10,.205,.03,.200,-.03,.222); k.curve_to(-.10,.240,-.175,.225,-.215,.165); k.curve_to(-.245,.10,-.258,.03,-.264,-.045); k.close_path()
        h(); p.soft(L.hair,-.2,.0,.1,.33,.85,1.7); k.fill(); strands(p,h,190,2,"d9d2ca" if W.age else "6b574c",.55,-.2 if back else -.05,.32,lambda x,y:(.85 if not back else x*3,-.25-(x+.1)*1.3 if not back else -.7)); strands(p,h,110,7,"3a322f" if W.age else "120b0a",.5,-.2 if back else -.05,.32,lambda x,y:(.85 if not back else x*3,-.25-(x+.1)*1.3 if not back else -.7)); h(); p.ink(.020)
    elif kind=="muffler":
        def h():
            p.curve([(-.355,-.02),(-.355,.14),(-.27,.30),(-.10,.385),(.10,.385),(.27,.30),(.355,.14),(.355,-.02),(.325,-.18),(.22,-.31),(0,-.345),(-.22,-.31),(-.325,-.18)],True)
            if not back: u=T*.085; k.new_sub_path(); p.curve([(u-.215,.0),(u-.205,.105),(u-.12,.165),(u+.12,.165),(u+.205,.105),(u+.215,.0),(u+.185,-.115),(u+.10,-.185),(u,-.198),(u-.10,-.185),(u-.185,-.115)],True); k.set_fill_rule(cr.FILL_RULE_EVEN_ODD)
        c="50606b"; h(); p.soft(c,-.25,-.2,.2,.36,.80,1.22); k.fill()
        def d():
            k.set_fill_rule(cr.FILL_RULE_WINDING)
            for i in range(26): y=-.35+i*.030; k.move_to(-.4,y); k.curve_to(-.1,y+.045,.1,y+.045,.4,y); p.ink(.006,INK,.30)
            for y,q in((.235,"d9a441"),(.275,"8f3b34"),(.312,"d9a441"),(-.245,"d9a441"),(-.28,"8f3b34")): z=.05 if y>0 else -.05; k.move_to(-.42,y-z); k.curve_to(-.15,y+z*.7,.15,y+z*.7,.42,y-z); p.ink(.017,q,.95)
        k.save(); h(); k.clip(); d(); k.restore(); h(); p.ink(.022); k.set_fill_rule(cr.FILL_RULE_WINDING)
        if not back:
            k.set_line_cap(cr.LINE_CAP_BUTT); q=[(s*.13,-.30),(s*.165,-.45),(s*.150,-.66)]; p.curve(q); p.ink(.150); p.curve([(s*.13,-.30),(s*.165,-.45),(s*.151,-.645)]); p.ink(.118,c)
            for y,z in((-.585,"d9a441"),(-.615,"8f3b34"),(-.55,"8f3b34")): k.move_to(s*.155-.059,y); k.line_to(s*.155+.059,y); p.ink(.014,z)
            for i in range(-3,4): k.move_to(s*.158+i*.020,-.40); k.line_to(s*.151+i*.020,-.64); p.ink(.004,INK,.35); k.move_to(s*.150+i*.020,-.66); k.line_to(s*.150+i*.021,-.705); p.ink(.010,"b9b4a2")
            k.set_line_cap(cr.LINE_CAP_ROUND)
    elif kind=="monkey":  # the knitted monkey cap of every Bengali winter
        c="b23a2e"
        def h():
            p.curve([(-.352,-.05),(-.352,.13),(-.262,.305),(-.09,.392),(.09,.392),(.262,.305),(.352,.13),(.352,-.05),(.29,-.21),(.17,-.325),(0,-.352),(-.17,-.325),(-.29,-.21)],True)
            if not back: u=T*.105; k.new_sub_path(); p.curve([(u-.200,.02),(u-.180,.125),(u-.10,.178),(u+.10,.178),(u+.180,.125),(u+.200,.02),(u+.180,-.100),(u+.105,-.178),(u,-.196),(u-.105,-.178),(u-.180,-.100)],True); k.set_fill_rule(cr.FILL_RULE_EVEN_ODD)
        h(); p.soft(c,-.25,-.25,.2,.36,.80,1.22); k.fill(); k.save(); h(); k.clip(); k.set_fill_rule(cr.FILL_RULE_WINDING)
        for i in range(30): y=-.37+i*.027; k.move_to(-.4,y); k.curve_to(-.1,y+.03*(1 if y>0 else -1),.1,y+.03*(1 if y>0 else -1),.4,y); p.ink(.005,INK,.30)
        for y,q in((.225,"f3e6c8"),(.262,"27506b"),(.298,"f3e6c8")): k.move_to(-.4,y-.05); k.curve_to(-.1,y+.03,.1,y+.03,.4,y-.05); p.ink(.022,q)
        k.restore(); h(); p.ink(.022); k.set_fill_rule(cr.FILL_RULE_WINDING)
        if not back: u=T*.105; p.oval(u,-.008,.205,.196); p.ink(.022,"7e241c",.55)
        for i in range(12): a=i*pi/6; k.move_to(0,.415); k.line_to(.066*cos(a),.415+.058*sin(a)); p.ink(.036)
        for i in range(24): a=i*pi/12; k.move_to(0,.415); k.line_to(.060*cos(a),.415+.052*sin(a)); p.ink(.014,"f3e6c8" if i%2 else "e2c99a")
    elif kind=="dadi":
        if not back:
            def h():
                k.move_to(-.285,-.02); k.curve_to(-.29,.14,-.20,.235,T*.09,.248); k.curve_to(.20,.235,.29,.14,.285,-.02); k.curve_to(.26,.085,.17,.135,T*.10,.205); k.curve_to(-.17,.135,-.26,.085,-.285,-.02); k.close_path()
            h(); p.soft("d9d6d0",-.2,.0,.1,.25,.82,1.06); k.fill(); strands(p,h,50,5,"8b8680",.7,0,.25,lambda x,y:(.7*(1 if x>0 else -1),-.7)); h(); p.ink(.014)
        def v():
            if back: p.curve([(-.315,-.30),(-.375,-.10),(-.372,.12),(-.285,.305),(-.10,.395),(.10,.395),(.285,.305),(.372,.12),(.375,-.10),(.315,-.30),(.18,-.40),(0,-.42),(-.18,-.40)],True); return
            u=T*.080; o=[(-.175,-.475),(-.300,-.40),(-.352,-.25),(-.375,-.08),(-.372,.12),(-.285,.305),(-.10,.395),(.10,.395),(.285,.305),(.372,.12),(.375,-.08),(.352,-.25),(.300,-.40),(.175,-.475)]
            q=[(u+.150,-.36),(u+.232,-.21),(u+.262,-.02),(u+.235,.13),(u+.12,.228),(u-.12,.228),(u-.235,.13),(u-.262,-.02),(u-.232,-.21),(u-.150,-.36)]; p.curve(o+q,True)
        v(); p.soft(L.low_color,-.3,-.3,.2,.4,.84,1.05); k.fill(); k.save(); v(); k.clip(); k.set_fill_rule(cr.FILL_RULE_WINDING)
        for q in(-1,1):
            for x,a in((.12,.30),(.21,.38),(.30,.30)): k.move_to(q*x*.5,.40); k.curve_to(q*(x+.10),.33,q*(x+.10),.0,q*(x+.02),-.40); p.ink(.008,INK,a)
        k.restore(); v(); p.ink(.022); k.set_fill_rule(cr.FILL_RULE_WINDING)
        if not back:
            u=T*.080; k.save(); k.translate(u,-.01); k.scale(1.055,1.055); p.curve([(-.150,-.345),(-.226,-.21),(-.256,-.02),(-.230,.125),(-.12,.222),(.12,.222),(.230,.125),(.256,-.02),(.226,-.21),(.150,-.345)]); p.ink(.028,L.trim); k.restore()
    k.restore()

GAMCHA="c2282a"
def checks(p,sh,x0,x1,y0,y1,step=.030):
    """The woven checks of a village gamcha."""
    def f():
        for i,x in enumerate(np.arange(x0,x1,step)): p.k.move_to(x,y0); p.k.line_to(x+.01,y1); p.ink(.0085 if i%3 else .0045,"f6e3c2" if i%3 else "7d1417",.62)
        for i,y in enumerate(np.arange(y0,y1,step)): p.k.move_to(x0,y); p.k.curve_to(x0*.4,y-.012,x1*.4,y-.012,x1,y); p.ink(.0085 if i%3 else .0045,"f6e3c2" if i%3 else "7d1417",.55)
    clipd(p,sh,f)
def gamcha(p,W,P,fx,ey):
    """The cloth across the eyes, tight round the skull."""
    k=p.k; y=ey+.026+W.blind; h=.096-.034*min(1.0,max(0.0,W.blind/.10)); b=-.018
    def sh():
        k.move_to(-.318,y+h*.62); k.curve_to(-.16,y+h+b,.16,y+h+b,.318,y+h*.62); k.line_to(.318,y-h*.72); k.curve_to(.16,y-h*1.15+b,-.16,y-h*1.15+b,-.318,y-h*.72); k.close_path()
    sh(); p.soft(GAMCHA,-.3,y-h,.3,y+h,.72,1.14); k.fill(); checks(p,sh,-.33,.33,y-.12,y+.11)
    for a,c in((.35,.020),(-.10,.026),(-.55,.016)): k.move_to(-.31,y+h*a); k.curve_to(-.12,y+h*a-c,.10,y+h*a-c*.4,.31,y+h*a+.012); p.ink(.009,INK,.34)
    sh(); p.ink(O)
def tails(R):
    W,L,P=R.W,R.L,R.P; p=R.layer(.05); k=p.k; k.translate(*R.head); k.rotate(-P.lean*.6-P.roll); k.scale(HEAD,HEAD); y=P.nod*.065+.024+W.blind; s=-1 if P.turn>=0 else 1
    def piece(q,x0,x1,y0,y1): f=lambda:p.curve(q,True); f(); p.soft(GAMCHA,x0,y0,x1,y1,.70,1.12); k.fill(); checks(p,f,x0,x1,y0,y1); f(); p.ink(O)
    if W.held:
        for q in(-1,1): piece([(q*.20,y+.060),(q*.36,y+.050),(q*.52,y+.034),(q*.72,y+.040),(q*.73,y-.030),(q*.52,y-.020),(q*.36,y-.052),(q*.20,y-.062)],min(q*.18,q*.76),max(q*.18,q*.76),y-.1,y+.1)
        return
    for d,l,w in((-.10,.30,.050),(-.26,.25,.046)): x=s*.27; piece([(x,y+.035),(x+s*l*.45,y+.045+d*.25),(x+s*l,y+d+w*.6),(x+s*l*1.04,y+d-w),(x+s*l*.5,y-.055+d*.45),(x,y-.040)],min(x,x+s*l*1.15),max(x,x+s*l*1.15),y+d-.1,y+.1)
    p.oval(s*.292,y,.038,.046); p.soft(GAMCHA,s*.29-.04,y-.05,s*.29+.04,y+.05,.75,1.2); k.fill_preserve(); p.ink(O*.9)

def head(R):
    W,L,P=R.W,R.L,R.P
    if W.blind is not None and not R.back: tails(R)
    p=R.layer(.30*HEAD); k=p.k; k.translate(*R.head); k.rotate(-P.lean*.6-P.roll); k.scale(HEAD,HEAD)
    if R.back:
        for s in(-1,1): p.oval(s*RX*.99,-.015,.044,.060); k.set_source_rgb(*SH(L.skin,.9)); k.fill_preserve(); p.ink(.022)
        p.oval(0,-.285,.085,.055); k.set_source_rgb(*SH(L.skin,.80)); k.fill(); skull(p); k.set_source_rgb(*RGB(L.skin)); k.fill(); skull(p); p.ink(O); hair(p,W,P,True); return
    if W.blind is not None and W.blind<.05: P=replace(P,eyes="shut",brow=0.0,lift=0.0)
    stick.face(p,replace(L,style="none" if W.hair else L.style,extra=()),P,O)
    T,N=P.turn,P.nod; fx,fy=T*.118,N*.065-.012; w=1-.16*abs(T); ex,ey=.094*w,fy+.030
    if W.age:
        g=W.age; soft="6b4030"
        for s in(-1,1):
            x=fx+s*ex
            k.move_to(x-.040,ey-.062); k.curve_to(x-.015,ey-.080,x+.020,ey-.080,x+.042,ey-.060); p.ink(.0085,soft,.65*g)
            if g>.6:
                for q in(.012,-.010): k.move_to(x+s*.062,ey+q); k.line_to(x+s*.090,ey+q*2.1); p.ink(.0075,soft,.60*g)
            k.move_to(fx+s*.060+T*.02,fy-.062); k.curve_to(fx+s*.092+T*.02,fy-.085,fx+s*.098+T*.02,fy-.115,fx+s*.090+T*.02,fy-.140); p.ink(.0090,soft,.70*g)
        for i in range(2 if g<.9 else 3): y=fy+.158+.026*i+.02*P.lift; k.move_to(fx-.080+.012*i,y); k.curve_to(fx-.03,y+.010,fx+.03,y+.010,fx+.080-.012*i,y); p.ink(.0080,soft,.55*g)
    if W.cold:  # a red nose and breath-cold ears
        g=cr.RadialGradient(fx+T*.04,fy-.05,0,fx+T*.04,fy-.05,.055); g.add_color_stop_rgba(0,.90,.25,.20,.50*W.cold); g.add_color_stop_rgba(1,.90,.25,.20,0); k.set_source(g); p.oval(fx+T*.04,fy-.05,.055,.055); k.fill()
    if L.beard=="thin":   # the first moustache of a young man
        for q in(-1,1): x=fx+T*.02; k.move_to(x+q*.006,fy-.098); k.curve_to(x+q*.028,fy-.092,x+q*.046,fy-.098,x+q*.060,fy-.110); p.ink(.0125,L.beard_color,.85)
    if W.blind is not None: gamcha(p,W,P,fx,ey)
    if W.hair: hair(p,W,P,False)

def relight(im,r,L,px):
    """Rounded shape from the outline of a layer, then key, ambient and rim light."""
    a=im[...,3]
    ys,xs=np.nonzero(a>8)
    if not len(ys): return im.astype(np.float32),None
    y0,y1,x0,x1=max(ys.min()-3,0),ys.max()+4,max(xs.min()-3,0),xs.max()+4; c=im[y0:y1,x0:x1].astype(np.float32)/255; al=a[y0:y1,x0:x1]
    d=cv2.distanceTransform((np.pad(al,1)>110).astype("u1"),cv2.DIST_L2,5)[1:-1,1:-1]; R=max(4.0,r*px/TALL)
    u=np.minimum(d/R,1); h=np.sqrt(np.maximum(0,1-(1-u)**2))*R; h=cv2.GaussianBlur(h,(0,0),max(1.2,R*.085))
    gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8; gy=-cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8
    n=1/np.sqrt(1+gx*gx+gy*gy); nx,ny,nz=-gx*n,-gy*n,n
    K=np.array(L.key,float); K/=np.linalg.norm(K); q=np.clip((nx*K[0]+ny*K[1]+nz*K[2]+.18)/1.18,0,1)
    li=np.array(L.amb,np.float32)[None,None]+q[...,None]*np.array(L.key_c,np.float32)*.78
    rd=np.array(L.rim,float); rd/=np.linalg.norm(rd); rm=np.clip(nx*rd[0]+ny*rd[1],0,1)**1.4*np.clip(1-nz,0,1)**1.1*L.rim_k*1.9
    rgb=c[...,:3]; lum=rgb.max(-1,keepdims=True); A=c[...,3:4]
    out=rgb*li+rm[...,None]*np.array(L.rim_c,np.float32)*A*(.30+.70*np.minimum(lum*1.6,1))
    c[...,:3]=np.minimum(out,A); return c,(y0,y1,x0,x1)

import os; from stickman.cinema import compose as fastc
FAST=[os.environ.get("FRAMEFORGE_COMPOSE")!="old"]   # compose.c; the sums below are the reference it is tested against

@lru_cache(256)
def draw(who,pose=Pose(),px=1000,light=STUDIO,back=False):
    W=PEOPLE[who]; R=Rig(W,pose,px,back); prop=pose.prop
    if not W.shawl: arm(R,pose.hl,pose.el,-1)
    legs(R)
    if W.low: skirt(R,W.low)
    torso(R)
    if W.shawl: shawl(R)
    elif pose.front: arm(R,pose.hr,pose.er,1,prop)
    if W.wrap: wrap(R)
    head(R)
    if not W.shawl and not pose.front: arm(R,pose.hr,pose.er,1,prop)
    return compose(R.layers,px,light)

def compose(layers,px,light):
    if FAST[0] and fastc.lib(): return fastc.compose(layers,px,light,TALL)
    H,Wd=layers[0][0].H,layers[0][0].W; out=np.zeros((H,Wd,4),np.float32); m=px/TALL
    for p,r,sd in layers:
        im=p.image(); c,b=relight(im,r,light,px)
        if b is None: continue
        y0,y1,x0,x1=b; al=np.zeros((H,Wd),np.float32); al[y0:y1,x0:x1]=c[...,3]
        s=cv2.GaussianBlur(al,(0,0),.022*m); s=np.roll(np.roll(s,int(.024*m),0),int(-.014*m*np.sign(light.key[0] or 1)),1)  # shade on what lies behind
        out[...,:3]*=(1-.36*s)[...,None]
        o=out[y0:y1,x0:x1]; out[y0:y1,x0:x1]=c+o*(1-c[...,3:4])
    return (np.clip(out,0,1)*255+.5).astype("u1")

@stick.hold("torch")
def torch(p,x,y,Q):
    k=p.k; k.translate(x,y); k.rotate(-.12 if Q.turn>=0 else pi+.12)
    k.rectangle(-.095,-.026,.155,.052); p.soft("aeb6bd",0,-.03,0,.03,.70,1.18); k.fill_preserve(); p.ink(.015)
    for i in range(7): k.move_to(-.080+i*.018,-.022); k.line_to(-.080+i*.018,.022); p.ink(.005,INK,.55)
    k.move_to(.060,-.028); k.line_to(.100,-.047); k.line_to(.122,-.047); k.line_to(.122,.047); k.line_to(.100,.047); k.line_to(.060,.028); k.close_path(); p.soft("cdd4d9",0,-.05,0,.05,.70,1.15); k.fill_preserve(); p.ink(.015)
    p.oval(.124,0,.012,.042); k.set_source_rgb(1,.93,.62); k.fill_preserve(); p.ink(.010); k.rectangle(-.018,.024,.030,.011); k.set_source_rgb(*RGB("b23a2e")); k.fill_preserve(); p.ink(.007)
@stick.hold("notes")
def notes(p,x,y,Q):
    k=p.k; k.translate(x,y+.03)
    for i,c in enumerate(("9cc0a0","d9b48a","a9b8d8","c99aa8")): k.save(); k.rotate(-.5+i*.33); k.rectangle(-.020,0,.040,.125); k.set_source_rgb(*RGB(c)); k.fill_preserve(); p.ink(.010); k.restore()
@stick.hold("stick")
def walkstick(p,x,y,Q):
    k=p.k
    for w,c in((.040,INK),(.020,"8a5a30")): k.move_to(x+.02,y-.46); k.curve_to(x,y-.2,x+.01,y-.05,x,y+.08); p.ink(w,c)

PEOPLE={}  # name: Who; a film adds its own cast

@lru_cache(32)
def scarecrow(px=1000,light=STUDIO,tilt=-.10,shirt=""):
    """A broken scarecrow: bamboo cross, a chalk face on a cracked clay pot, a torn panjabi, straw."""
    Ls=[]; r=np.random.default_rng(8)
    def L(rad): p=Pen(px); p.k.rotate(tilt); Ls.append((p,rad,1)); return p
    def bamboo(p,pts,w):
        tube(p,pts,w,"a88a4e",.013); a,b=map(np.array,(pts[0],pts[-1])); n=6
        for i in range(1,n): c=a+(b-a)*i/n; d=(b-a)/hypot(*(b-a)); z=np.array([-d[1],d[0]])*w*.62; p.k.move_to(*(c+z)); p.k.line_to(*(c-z)); p.ink(.012)
    p=L(.03); bamboo(p,[(0,-.10),(0,1.42)],.044); p=L(.03); bamboo(p,[(-.60,1.10),(.58,1.17)],.036)
    def straw(p,x,y,ang,n,l):
        for _ in range(n): a=ang+r.normal(0,.42); q=l*r.uniform(.6,1.1); e=(x+q*sin(a),y-q*cos(a)); p.k.move_to(x+r.uniform(-.02,.02),y); p.k.curve_to(x+q*.4*sin(a),y-q*.4*cos(a),e[0]+r.uniform(-.02,.02),e[1]+.03,*e); p.ink(.013); p.k.move_to(x,y); p.k.curve_to(x+q*.4*sin(a),y-q*.4*cos(a),e[0],e[1]+.03,*e); p.ink(.006,("d9b45a","c49a42","ecd08a")[r.integers(3)])
    p=L(.03); straw(p,-.52,1.09,-1.1,16,.17); straw(p,.52,1.15,1.1,14,.16); straw(p,0,.50,0,26,.22)
    p=L(.12); k=p.k
    def cloth():
        k.move_to(-.12,1.20); k.line_to(-.50,1.155); k.line_to(-.535,1.02); k.line_to(-.46,.985); k.line_to(-.43,1.01); k.line_to(-.385,.965); k.line_to(-.24,.985); k.curve_to(-.23,.80,-.25,.62,-.285,.45)
        for x,y in((-.23,.40),(-.21,.47),(-.15,.36),(-.10,.43),(-.04,.33),(.0,.45),(.05,.38),(.12,.42),(.17,.34),(.22,.47),(.28,.44)): k.line_to(x,y)
        k.curve_to(.25,.62,.23,.80,.24,1.0); k.line_to(.36,1.01); k.line_to(.40,.96); k.line_to(.44,1.03); k.line_to(.50,1.0); k.line_to(.49,1.20); k.line_to(.12,1.225); k.curve_to(.05,1.17,-.05,1.165,-.12,1.20); k.close_path()
    if shirt:   # somebody's old checked shirt, whole, with sleeves over the bamboo
        def cloth():
            k.move_to(-.13,1.215); k.line_to(-.40,1.165); k.curve_to(-.44,1.10,-.43,1.02,-.41,.965); k.line_to(-.245,.985); k.curve_to(-.235,.80,-.245,.62,-.255,.455); k.curve_to(-.10,.425,.10,.425,.255,.46); k.curve_to(.245,.62,.235,.80,.245,1.0); k.line_to(.40,1.005); k.curve_to(.43,1.06,.44,1.13,.41,1.205); k.line_to(.13,1.235); k.curve_to(.05,1.175,-.05,1.17,-.13,1.215); k.close_path()
    cloth(); p.soft(shirt or "8f8b78",-.3,.4,.2,1.2,.74,1.12); k.fill()
    def ds():
        for i in range(-9,10): k.move_to(i*.052,1.3); k.curve_to(i*.052+.01,.9,i*.053-.008,.7,i*.055,.4); p.ink(.010 if i%2 else .005,"e8f0fa",.52)
        for i in range(18): k.move_to(-.5,.43+i*.050); k.curve_to(-.2,.42+i*.050,.2,.44+i*.050,.5,.45+i*.050); p.ink(.010 if i%2 else .005,"e8f0fa",.52)
        for x,g in((-.17,.03),(.12,-.02),(.19,.02)): k.move_to(x*.8,1.15); k.curve_to(x+g,.9,x-g,.65,x*1.1,.44); p.ink(.010,INK,.40)
        k.move_to(0,1.19); k.line_to(.0,.44); p.ink(.012,INK,.85); [(p.oval(.022,y,.011,.011),k.set_source_rgb(*RGB("e9eef4")),k.fill_preserve(),p.ink(.006)) for y in(1.10,.98,.86,.74,.62)]
        for q in(-1,1): k.move_to(q*.01,1.13); k.line_to(q*.12,1.12); k.line_to(q*.14,1.24); k.line_to(q*.03,1.21); k.close_path(); k.set_source_rgb(*SH(shirt,1.12)); k.fill_preserve(); p.ink(.012)
    def d():
        if shirt: return ds()
        for x,g in((-.17,.03),(-.08,-.03),(.03,.03),(.12,-.02),(.19,.02)): k.move_to(x*.8,1.15); k.curve_to(x+g,.9,x-g,.65,x*1.2,.36); p.ink(.010,INK,.32); k.move_to(x*.8+.014,1.15); k.curve_to(x+g+.014,.9,x-g+.014,.65,x*1.2+.014,.36); p.ink(.012,"ffffff",.12)
        for _ in range(26): x,y=r.uniform(-.5,.5),r.uniform(.36,1.2); p.oval(x,y,*r.uniform(.012,.05,2)); k.set_source_rgba(.20,.16,.10,.16); k.fill()
        k.move_to(0,1.17); k.line_to(.0,.90); p.ink(.010,INK,.8); [ (p.oval(.02,y,.010,.010),k.set_source_rgb(*RGB("3a2a20")),k.fill()) for y in(1.10,1.02,.94)]
        k.move_to(-.19,.72); k.line_to(-.09,.73); k.line_to(-.08,.60); k.line_to(-.18,.59); k.close_path(); k.set_source_rgb(*RGB("7a4038")); k.fill_preserve(); p.ink(.009)
        for i in range(5): k.move_to(-.19+.024*i,.735); k.line_to(-.19+.024*i,.71); p.ink(.007,"e6dcc0")
    clipd(p,cloth,d); cloth(); p.ink(.024)
    if not shirt: k.move_to(.10,.82); k.curve_to(.13,.76,.15,.68,.12,.60); k.curve_to(.09,.67,.08,.75,.10,.82); k.set_source_rgb(*RGB("1b1512")); k.fill_preserve(); p.ink(.012)
    p=L(.03); straw(p,0,1.24,-.6,12,.13); straw(p,0,1.24,.6,12,.13)
    p=L(.24); k=p.k; k.translate(.02,1.45); k.rotate(-.16)
    def pot(): p.curve([(-.085,-.215),(-.215,-.15),(-.275,.0),(-.235,.145),(-.135,.215),(.135,.215),(.235,.145),(.275,.0),(.215,-.15),(.085,-.215)],True)
    pot(); p.soft("6b4335",-.2,-.2,.15,.2,.66,1.16); k.fill()
    def f():
        for y in(.11,.13): k.move_to(-.3,y); k.curve_to(-.1,y+.03,.1,y+.03,.3,y); p.ink(.006,INK,.35)
        g=cr.RadialGradient(.05,-.25,0,.05,-.25,.34); g.add_color_stop_rgba(0,.06,.04,.04,.65); g.add_color_stop_rgba(1,.06,.04,.04,0); k.set_source(g); k.paint()  # soot
        for s in(-1,1):
            p.oval(s*.100,.015,.058,.066); p.ink(.014,"efe8d6",.95); p.oval(s*.100+.012,.004,.017,.020); k.set_source_rgba(*RGB("efe8d6"),.95); k.fill()
        k.move_to(-.115,-.105)
        for i in range(1,11): k.line_to(-.115+.023*i,-.105+(.030 if i%2 else 0)-.006*sin(i*.6))
        p.ink(.012,"efe8d6",.95)
        k.move_to(.18,.23); k.line_to(.150,.15); k.line_to(.185,.10); k.line_to(.160,.05); k.line_to(.205,-.01); p.ink(.012); k.move_to(.160,.05); k.line_to(.125,.09); p.ink(.008)
    clipd(p,pot,f); pot(); p.ink(.024)
    def rim(): k.move_to(-.135,.205); k.line_to(-.165,.265); k.line_to(.04,.272); k.line_to(.07,.235); k.line_to(.10,.268); k.line_to(.165,.262); k.line_to(.135,.205); k.close_path()
    rim(); p.soft("5c3a2e",-.1,.2,.1,.27,.75,1.2); k.fill_preserve(); p.ink(.020)
    return compose(Ls,px,light)

@lru_cache(32)
def huddle(who,face=Pose(),px=1500,light=STUDIO,hands=1.0,cloth="5b3a2a",hem="b08a5a"):
    """Sits on the ground as people do: seat and feet down, knees drawn up, the shawl over the shoulders and open in front,
    palms flat on the ears. hands 0: the arms lie round the knees."""
    W=replace(PEOPLE[who],bag=False,shawl=False); R=Rig(W,replace(face,x=-.03,y=.135-HIP,lean=0),px,False); L=W.look; R.head=np.array((face.turn*.03-.02,.862)); hx,hy=R.head
    def weave(k,p):
        for i in range(48): y=-.02+i*.016; k.move_to(-.6,y); k.curve_to(-.15,y-.016,.15,y-.016,.6,y); p.ink(.0032,INK,.16)
    def fold(p,pts,w,al,c=INK,n=4):
        for z in range(n): p.k.move_to(*pts[0]); p.k.curve_to(*pts[1],*pts[2],*pts[3]); p.ink(w*(1-z/n*.8),c,al/n*1.5)
    # the part of the shawl behind the back
    p=R.layer(.10); k=p.k
    def bk(): p.curve([(-.12,.70),(-.27,.62),(-.33,.40),(-.37,.16),(-.40,.015),(-.20,-.004),(.05,.0),(.26,.0),(.335,.02),(.31,.20),(.285,.42),(.22,.62),(.08,.70)],True)
    bk(); p.soft(cloth,-.3,0,.25,.7,.50,.80); k.fill(); clipd(p,bk,lambda:weave(k,p)); bk(); p.ink(O)
    torso(R); CREASE[0]=False
    E=((-1,(-.185,.600),(-.450,.500),(hx-.300,hy-.118)),(1,(.135,.600),(.410,.500),(hx+.300,hy-.118))); H=[]
    for q,a,e,w in E:
        a,e,w=(np.array(z,float) for z in(a,e,w))
        if hands<=0: w=np.array((.02+q*.06,.33)); e=np.array((q*.30-.02,.40))
        d=(w-e)/hypot(*(w-e)); g=(w-e)/hypot(*(w-e)) if hands>0 else np.array((-q*.9,-.2)); H.append((q,w,d,g/hypot(*g))); arm(R,None,0,q,at=(a,e,w,g/hypot(*g)))
    for q in(-1,1):   # its two sides hang from the shoulders, over the upper arms, to the ground
        p=R.layer(.075); k=p.k; X=lambda x:q*x-.03
        def sd(X=X,p=p): p.curve([(X(.055),.665),(X(.120),.700),(X(.205),.655),(X(.285),.560),(X(.330),.440),(X(.345),.250),(X(.375),.060),(X(.350),.004),(X(.240),.000),(X(.175),.020),(X(.180),.200),(X(.165),.380),(X(.120),.540)],True)
        sd(); p.soft(cloth,X(.1),0,X(.35),.7,.80,1.18); k.fill()
        def dd(X=X,p=p,k=k):
            weave(k,p)
            for x0,x1,x2 in((.115,.215,.225),(.165,.270,.275),(.215,.315,.325)): fold(p,[(X(x0),.68),(X(x0+.09),.56),(X(x1),.36),(X(x2),.0)],.024,.40); fold(p,[(X(x0+.014),.68),(X(x0+.104),.56),(X(x1+.014),.36),(X(x2+.014),.0)],.011,.20,"e0b48a",3)
            for y,w in((.032,.016),(.058,.005)): k.move_to(X(.14),y+.012); k.line_to(X(.40),y); p.ink(w,hem,.8)
            fold(p,[(X(.070),.665),(X(.135),.54),(X(.182),.38),(X(.192),.02)],.010,.55,hem,2)
        clipd(p,sd,dd); sd(); p.ink(O)
        for i in range(8): x=.195+i*.022; k.move_to(X(x),.004); k.line_to(X(x+.003),-.020); p.ink(.009); k.move_to(X(x),.004); k.line_to(X(x+.003),-.018); p.ink(.004,hem)
    for a_,j,e,dx in(((-.235,.150),(-.140,.440),(-.105,.052),-1),((.200,.150),(.112,.446),(.082,.052),1)): _leg(R,a_,j,e,1,.72,0,dx)   # knees up, feet on the ground
    p=R.layer(.03); k=p.k
    for x0,x1 in((-.158,-.150),(.136,.124)): k.move_to(x0,.215); k.curve_to(x0,.27,x1,.31,x1+.004,.375); p.ink(.011,INK,.75)   # the shin before the thigh
    q_=[(-.160,.680),(-.105,.628),(-.02,.606),(.060,.628),(.115,.680)]; p=R.layer(.05); tube(p,q_,.060,cloth,.016,1.10); p.curve([(x,y+.010) for x,y in q_]); p.ink(.007,INK,.35)
    CREASE[0]=True
    head(R)
    if hands>0:
        for q,w,d,g in H: p=R.layer(.045); earhand(R,p,w+d*.004,q)
    return compose(R.layers,px,light)

@lru_cache(32)
def crossed(who,face=Pose(),px=1500,light=STUDIO,right=(.150,.215),left=(-.215,.235),cloth=None):
    """Cross-legged on a mat, drawn after photographs of people who eat on the floor: the knees lie low and wider than the
    shoulders, the shins cross in front, each foot under the other knee. right, left: where the wrists are. cloth: something over a shoulder."""
    W=replace(PEOPLE[who],bag=False,shawl=False); R=Rig(W,replace(face,x=0,y=.150-HIP,lean=0),px,False); L=W.look; R.head=np.array((face.turn*.05,.905)); low=bool(W.low); c=L.skin if low else W.legs[-6:]; s=1 if face.turn>=0 else -1
    A=[]
    for q,a,w in((1,(.150,.625),right),(-1,(-.150,.625),left)):
        a,w=np.array(a),np.array(w,float); j=a+np.array((q*.095,-.262)); g=(w-j)/hypot(*(w-j)); dh=g*.55+np.array((0,-1))*.45; A.append((q,a,j,w,dh/hypot(*dh)))
    def foot(q,x,y):
        p=R.layer(.04); k=p.k; k.save(); k.translate(x,y); k.scale(-q,1)
        k.move_to(-.03,.034); k.curve_to(.02,.046,.07,.040,.112,.026); k.curve_to(.140,.014,.132,-.022,.104,-.026); k.line_to(-.03,-.028); k.close_path(); k.set_source_rgb(*RGB(L.skin)); k.fill_preserve(); p.ink(.018)
        for i in range(3): k.move_to(.104+.009*i,-.016+.012*i); k.line_to(.122+.004*i,-.012+.012*i); p.ink(.006,INK,.6)
        k.restore()
    torso(R)
    def thigh(q): p=R.layer(.06); tube(p,[(q*.075,.165),(q*.200,.172),(q*.315,.128)],.128,c)
    def shin(q): p=R.layer(.055); tube(p,[(q*.322,.092),(q*.190,.088),(q*.020,.052)],.092,c)
    if not low:
        for q in(-s,s): thigh(q)
        foot(-s,s*.045,.044); shin(-s); foot(s,-s*.045,.036); shin(s)
    else:   # a lungi: one cloth over both thighs, tight from knee to knee, falling between them; the feet look out below
        foot(-s,-s*.010,.050); foot(s,s*.010,.030); p=R.layer(.075); k=p.k
        def sh():
            k.move_to(-.150,.255); k.curve_to(-.250,.250,-.370,.205,-.385,.130); k.curve_to(-.392,.070,-.330,.042,-.250,.052); k.curve_to(-.150,.062,-.090,.085,0,.082); k.curve_to(.090,.085,.150,.062,.250,.052); k.curve_to(.330,.042,.392,.070,.385,.130); k.curve_to(.370,.205,.250,.250,.150,.255); k.curve_to(.05,.262,-.05,.262,-.150,.255); k.close_path()
        sh(); p.soft(L.low_color,-.35,.04,.30,.26,.80,1.10); k.fill()
        def deco():
            for i in range(-11,12):
                j=i%4==0; k.move_to(i*.022,.275); k.curve_to(i*.030,.20,i*.040,.13,i*.043,.03); p.ink(.012 if j else .005,L.low_line,.60 if j else .42)
            for i in range(7): y=.255-i*.034; k.move_to(-.42,y-.085); k.curve_to(-.20,y+.012,.20,y+.012,.42,y-.085); p.ink(.012 if i%3==1 else .005,L.low_line,.60 if i%3==1 else .42)
            for q in(-1,1): k.move_to(q*.090,.235); k.curve_to(q*.16,.20,q*.25,.165,q*.335,.120); p.ink(.012,INK,.34); k.move_to(q*.030,.215); k.curve_to(q*.050,.16,q*.085,.12,q*.150,.075); p.ink(.012,INK,.34)
        clipd(p,sh,deco); sh(); p.ink(O)
    for q,a,j,w,g in sorted(A,key=lambda z:z[0]*s): arm(R,None,0,q,at=(a,j,w,g))
    if cloth: cloth(R,-s)
    head(R); return compose(R.layers,px,light)

# ---- movement -----------------------------------------------------------------------------------------------------
REST=dict(hl=(-.205,-.573),hr=(.205,-.573),lids=.17)

def gait(phase,turn=.9,stride=.27,lift=.09,lean=.05,swing=.20,run=False,**kw):
    """One moment of a walk or run. phase grows by 1 for two steps. The standing foot moves back at one even speed, so it
    does not slide when the person is moved by travel(phase) metres; the hips ride highest over the standing leg."""
    s=1 if turn>=0 else -1; duty=.38 if run else .60
    def foot(q):
        q%=1.0
        if q<duty: u=q/duty; return (stride*(1-2*u),0.0),max(0,(u-.62)/.38)*(.75 if run else .55)-max(0,(.12-u)/.12)*.18
        u=(q-duty)/(1-duty); e=u*u*(3-2*u); return (stride*(-1+2*e),(lift*sin(pi*min(1,u*1.05))*(1.25-.5*u))),(1-u)*(1.0 if run else .55)-u*.18
    (fa,ta),(fb,tb)=foot(phase),foot(phase+.5); c=cos(2*pi*2*(phase-duty/2)); y=(.020 if not run else -.030)*c-(.022 if not run else .055); g=sin(2*pi*(phase+.25))
    el=1 if run else 0; ar=lambda z:(s*(.03+swing*z)*(1.25 if run else 1),-(max(.1,.560**2-(.03+swing*z)**2))**.5+.035*max(0,z) if not run else (-.30+.10*z))
    return Act(turn=turn,y=y,lean=s*lean,roll=.010*g,fl=(s*fa[0]-.012,fa[1]),fr=(s*fb[0]+.012,fb[1]),pl=ta,pr=tb,kl=-s*.9,kr=-s*.9,hl=(-.10+ar(-g)[0],ar(-g)[1]),hr=(.10+ar(g)[0],ar(g)[1]),el=s*1.0,er=s*1.0,**kw)

def travel(phase,stride=.27,run=False): return phase*2*stride/(.38 if run else .60)

def ease(a,b,u):
    """Between two poses with a slow start and end; feet that stand in both stay where they are."""
    u=min(1,max(0,u)); u=u*u*u*(u*(6*u-15)+10); d={}
    for f in Act.__dataclass_fields__:
        p,q=getattr(a,f,0),getattr(b,f,0)
        d[f]=(p if u<.5 else q) if isinstance(p,(bool,str)) else tuple(i+(j-i)*u for i,j in zip(p,q)) if isinstance(p,tuple) else p+(q-p)*u
    return Act(**d)

# ---- a recorded person --------------------------------------------------------------------------------------------
@dataclass(frozen=True)
class Skel:
    """Joints of one moment, made by motion.play(). far and near: limbs behind and before the body."""
    pel: tuple; mid: tuple; neck: tuple; wide: float
    hipf: tuple; kneef: tuple; ankf: tuple; tiltf: float; sf: float; nf: float
    hipn: tuple; kneen: tuple; ankn: tuple; tiltn: float; sn: float; nn: float
    shf: tuple; elf: tuple; wrf: tuple; hdf: tuple
    shn: tuple; eln: tuple; wrn: tuple; hdn: tuple
    turn: float; nod: float; roll: float; back: bool; sway: float; swing: float

def skel_layers(who,S,face,px):
    W=PEOPLE[who]; P=replace(face,x=0.0,y=S.pel[1]-HIP,turn=S.turn,nod=S.nod,roll=S.roll,lean=0.0)
    R=Rig(W,P,px,S.back); R.fat=.190*W.look.belly*S.wide; a,m,b=(np.array(q,float) for q in(S.pel,S.mid,S.neck)); c=2*m-(a+b)/2; T=R.tall
    def B(x,y):
        u=y/T; v=min(1.0,max(0.0,u)); q=a*(1-v)**2+2*v*(1-v)*c+b*v*v; t=2*(1-v)*(c-a)+2*v*(b-c); t=t/max(hypot(*t),1e-6); q=q+t*(u-v)*T; return (q[0]+t[1]*x,q[1]-t[0]*x)
    R.B=B; R.head=np.array(B(S.turn*.03*(0 if S.back else 1),T+.190)); R.sk=dict(ank=(S.ankf[0],S.ankn[0]),knee=(S.kneef[0],S.kneen[0]),up=max(S.ankf[1],S.ankn[1])-.051,sway=S.sway,swing=S.swing,kp=(S.kneef,S.kneen))
    kd=max((S.kneef[0],S.kneen[0]),key=abs); R.sk["sit"]=(1 if kd>0 else -1) if S.pel[1]<HIP-.18 and abs(kd)>.12 else 0
    far=lambda:arm(R,None,0,-1 if S.shf[0]<S.shn[0] else 1,at=(S.shf,S.elf,S.wrf,S.hdf)); near=lambda:arm(R,None,0,1 if S.shf[0]<S.shn[0] else -1,face.prop,at=(S.shn,S.eln,S.wrn,S.hdn))
    if not W.shawl: far()
    _leg(R,S.hipf,S.kneef,S.ankf,S.sf,S.nf,S.tiltf,-1); _leg(R,S.hipn,S.kneen,S.ankn,S.sn,S.nn,S.tiltn,1)
    if W.low: skirt(R,W.low)
    torso(R)
    if W.shawl: shawl(R)
    raised=S.wrn[1]>R.head[1]-.22
    if not W.shawl and not raised: near()
    if W.wrap: wrap(R)
    head(R)
    if not W.shawl and raised: near()
    return R.layers

@lru_cache(64)
def draw_skel(who,S,face=Pose(),px=1000,light=STUDIO): return compose(skel_layers(who,S,face,px),px,light)
