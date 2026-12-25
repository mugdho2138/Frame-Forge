"""Block story kit: people, drawn faces, lanterns, houses and rooms made of rounded blocks. Units: a person is 5.4 high.

A film module describes the picture once; ff.py (FrameForge) and cpp.py (slower, real lamp shadows) both draw it.
"""
import numpy as np
try: import cairocffi as cairo
except ImportError: import cairo
from pathlib import Path
from functools import lru_cache
from math import *
def T(x=0,y=0,z=0,rx=0,ry=0,rz=0):
    a,b,c,d,e,f=cos(rx),sin(rx),cos(ry),sin(ry),cos(rz),sin(rz)
    return np.array([[e*c,e*d*b-f*a,e*d*a+f*b,x],[f*c,f*d*b+e*a,f*d*a-e*b,y],[-d,c*b,c*a,z],[0,0,0,1.]])
rgb=lambda h:tuple((np.array(list(bytes.fromhex(h)))/255)**2.2)
sat=lambda x:max(0.,min(1.,x))
def E(t,a,b): x=sat((t-a)/(b-a)); return x*x*(3-2*x)
WOOD,KNIT,PAPER,SKIN,HAIR,FLAME,GROUND,SHINGLE,SIDING=1,2,3,5,6,7,8,9,10
# ---------------------------------------------------------------- drawn faces and tags
def canvas(n=512):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,n,n);c=cairo.Context(s);c.scale(n,n);c.set_line_cap(1);c.set_line_join(1);return s,c
def arr(s,n=512):
    a=np.ndarray((n,n,4),'u1',bytes(s.get_data())).astype('f4')/255;al=a[...,3:]
    return np.concatenate([(a[...,2::-1]/np.maximum(al,1e-4))**2.2,al],2).astype('f4')
def face(look=(0,0),pupil=1.,lid=0.,brow=0.,mouth='flat',iris=(.12,.36,.40),browc=(.17,.08,.04),lash=False,old=False,wide=1.,tear=False):
    """brow: + inner ends up (worry), - inner ends down. lid 0 open .. 1 shut."""
    s,c=canvas()
    def el(x,y,a,b,col):
        c.save();c.translate(x,y);c.scale(a,b);c.arc(0,0,1,0,2*pi);c.restore();c.set_source_rgba(*col);c.fill()
    for sx in(-1,1):
        x=.5+sx*.185;y=.50;a,b=.078*wide,.100*wide
        if lid>.9:
            c.set_source_rgb(.10,.05,.04);c.set_line_width(.022);c.arc(x,y-.02,.07,pi*.15,pi*.85);c.stroke()
        else:
            c.save();c.translate(x,y);c.scale(a,b);c.arc(0,0,1,0,2*pi);c.restore();c.save();c.clip();c.set_source_rgb(.97,.97,.95);c.paint()
            px,py=x+look[0]*.030,y+.008+look[1]*.034;q=pupil
            el(px,py,.052*q,.066*q,(*iris,1));el(px,py+.012,.040*q,.046*q,(iris[0]*1.6,iris[1]*1.5,iris[2]*1.5,1));el(px,py,.030*q,.041*q,(.02,.02,.03,1))
            el(px-.018,py-.028,.017,.021,(1,1,1,1));el(px+.020,py+.026,.008,.010,(1,1,1,.8))
            c.rectangle(x-.12,y-b-.02,.24,.045);c.set_source_rgba(.25,.12,.10,.30);c.fill()
            if lid>0:c.rectangle(x-.12,y-b-.02,.24,.02+2*b*lid);c.set_source_rgb(*( (.80,.60,.50) if old else (.83,.58,.43)));c.fill()
            c.restore();c.set_source_rgb(.09,.04,.03);c.set_line_width(.020);yy=y-b+2*b*lid
            if lid>.05:c.move_to(x-a*.98,yy+.012);c.curve_to(x-a*.4,yy-.006,x+a*.4,yy-.006,x+a*.98,yy+.012);c.stroke()
            else:c.save();c.translate(x,y);c.scale(a*1.03,b*1.03);c.arc(0,0,1,pi*1.08,pi*1.92);c.restore();c.stroke()
            if lash:
                c.set_line_width(.013)
                for k in(0,1):c.move_to(x+sx*a*(.75+.2*k),y-b*(.75-.3*k));c.rel_line_to(sx*.032,-.022+.008*k);c.stroke()
        by=y-.165-.02*(wide-1)*5;c.set_source_rgb(*browc);c.set_line_width(.040 if old else .031)
        inn=(x-sx*.066,by-.040*brow);out=(x+sx*.080,by+.030*brow+.008);c.move_to(*inn);c.curve_to(x-sx*.02,by-.030-.02*brow,x+sx*.04,by-.024,*out);c.stroke()
        el(x+sx*.045,.655,.052,.028,(.93,.30,.22,.22))
        if old:
            c.set_source_rgba(.45,.22,.15,.45);c.set_line_width(.009);c.arc(x,y+.075,.075,pi*.2,pi*.8);c.stroke();c.arc(x+sx*.02,y+.095,.07,pi*.25,pi*.7);c.stroke()
        if tear:
            el(x+sx*.03,y+.115,.016,.024,(.62,.84,1,.9));el(x+sx*.026,y+.108,.005,.008,(1,1,1,.9))
    c.set_source_rgb(.24,.07,.05);c.set_line_width(.018);m=.745
    if mouth=='smile':c.arc(.5,m-.045,.07,pi*.18,pi*.82);c.stroke()
    if mouth=='sad':c.move_to(.44,m+.014);c.curve_to(.47,m-.016,.53,m-.016,.56,m+.014);c.stroke()
    if mouth=='flat':c.move_to(.455,m);c.line_to(.545,m);c.stroke()
    if mouth=='wobble':c.move_to(.435,m+.010);c.curve_to(.462,m-.022,.482,m+.018,.5,m-.002);c.curve_to(.518,m-.022,.538,m+.016,.565,m+.006);c.stroke()
    if mouth=='o':el(.5,m,.032,.038,(.20,.04,.04,1));el(.5,m+.017,.019,.013,(.75,.28,.25,1))
    if old:
        c.set_source_rgb(.90,.89,.86)
        for sx in(-1,1):c.move_to(.5,m-.085);c.curve_to(.5+sx*.06,m-.105,.5+sx*.15,m-.075,.5+sx*.185,m+.035);c.curve_to(.5+sx*.12,m-.005,.5+sx*.05,m-.015,.5,m-.035);c.fill()
    return arr(s)
def tag(a,b,red=False):
    s,c=canvas();c.set_source_rgb(.95,.88,.70);c.paint();c.set_source_rgb(.35,.20,.09);c.set_line_width(.028);c.rectangle(.04,.04,.92,.92);c.stroke()
    c.select_font_face('Montserrat',0,1);col=(.72,.08,.04) if red else (.17,.09,.05)
    for txt,y,sz in((a,.56,.56),(b,.86,.27)):
        c.set_font_size(sz);x=c.text_extents(txt);c.save();c.translate(.5,y);k=min(1,.84/x[2]);c.scale(k,1);c.move_to(-x[2]/2-x[0],0);c.set_source_rgb(*col);c.show_text(txt);c.restore()
    return arr(s)
FACES={}
def add(**faces):
    """Register drawings by name before the first frame: add(boy=face(mouth='smile'), sign=tag('12','YEARS'))."""
    FACES.update(faces);_stack.cache_clear()
@lru_cache(1)
def _stack(): return {k:i for i,k in enumerate(FACES)},np.stack(list(FACES.values())).copy(order='C')
# ---------------------------------------------------------------- parts
class Scene:
    def __init__(s): s.P=[];s.G=[];s.L=[];s.still=False;s.flames=[]
    def grp(s): s.G.append([len(s.P)]*2)
    def B(s,m,p,d,c,r=.04,ro=.6,e=0,cyl=0,mat=0,rot=(0,0,0),tex=None):
        w=m@T(*p,*rot);h=np.array(d,float)/2
        s.P.append((w,h,min(r,min(h)*.999),rgb(c) if isinstance(c,str) else c,ro,e,cyl,mat,-1 if tex is None else _stack()[0][tex],s.still));s.G[-1][1]=len(s.P);return w
    def lamp(s,p,rad,c,k): s.L.append((np.array(p,float),rad,np.array(c,float)*k))
I=np.eye(4)
def lantern(s,M,life,t,tg=None,k=7.,seed=0,ty=-1.62):
    """life 0..1 is the size of the flame. Origin: the ring in the hand."""
    B=s.B;br='9a6420';s.grp()
    B(M,(0,-.10,0),(.30,.05,.05),br,.024,.28);B(M,(-.15,-.22,0),(.045,.28,.045),br,.02,.28);B(M,(.15,-.22,0),(.045,.28,.045),br,.02,.28)
    B(M,(0,-.40,0),(.40,.16,.40),br,.07,.25,cyl=1);B(M,(0,-.52,0),(.84,.12,.84),br,.05,.25,cyl=1)
    for i in range(4):a=i*pi/2+pi/4;B(M,(.34*cos(a),-.98,.34*sin(a)),(.055,.84,.055),br,.025,.28,cyl=1)
    B(M,(0,-1.44,0),(.88,.14,.88),br,.05,.25,cyl=1);B(M,(0,-1.60,0),(.74,.22,.74),br,.06,.25,cyl=1);B(M,(0,-1.32,0),(.26,.14,.26),'e8dcc0',.05,.5,cyl=1)
    if tg:B(M,(0,ty,.45),(.66,.50,.05),'e8dcc0',.02,.6,tex=tg)
    f=life*(1+.07*sin(t*23+seed)+.05*sin(t*37+seed*2))
    if f>.03:
        sway=.03*sin(t*9+seed);h=.16+.44*f;w=.13+.20*f
        for k,(y,q,l) in enumerate(((.26,1.,.52),(.42,.90,.56),(.62,.66,.54),(.82,.40,.44),(.98,.20,.30))):B(M,(sway*y*y,-1.25+h*y,0),(w*q,h*l,w*q),(1.,.56,.16),w*q/2,.5,e=4.4,cyl=1,mat=FLAME)
        p=(M@np.array([0,-1.0,0,1]))[:3];s.lamp(p,.13,(1,.50,.15),k*f);s.flames.append((p,f))
    else:B(M,(0,-1.20,0),(.05,.12,.05),(1,.12,.02) if life>-.5 else '1a1210',.02,.6,e=1.6*sat(1+life*2) if life>-.5 else 0)
def person(s,M,skin,top,leg,fc,hair,look=(0,0,0),armL=(.1,0,.06),armR=(.1,0,-.06),legs=(0,0),lean=0,mat=KNIT,coat=False,scarf=None):
    """Block body. M stands on the ground between the feet. Returns hand matrices (left, right on screen)."""
    B=s.B;s.grp()
    for i,x in enumerate((-.5,.5)):
        A=M@T(x,2.02,0,legs[i],0,0);B(A,(0,-.90,0),(.94,1.86,.94),leg,.10,.8);B(A,(0,-1.86,.10),(.98,.34,1.16),'2c2320',.10,.45)
    C=M@T(0,2.0,0,lean,0,0)
    B(C,(0,1.0,0),(2.0,2.0,1.0),top,.13,.85,mat=mat);B(C,(0,1.98,.0),(1.25,.26,1.02),scarf or top,.12,.85,mat=KNIT)
    if coat:
        B(C,(0,.55,.0),(2.08,.16,1.08),'3a2415',.04,.5);B(C,(0,.55,.56),(.30,.24,.06),'c79a3a',.03,.25)
        for y in(.95,1.3,1.62):B(C,(0,y,.52),(.13,.13,.08),'c79a3a',.05,.3)
    hands=[]
    for sx,a in((-1,armL),(1,armR)):
        A=C@T(sx*1.0,1.80,0)@T(0,0,0,*a)@T(sx*.48,0,0);B(A,(0,-.62,0),(.92,1.52,.94),top,.12,.85,mat=mat);B(A,(0,-1.36,0),(.97,.18,.99),scarf or top,.07,.85,mat=KNIT);B(A,(0,-1.66,0),(.80,.50,.82),skin,.15,.5);hands.append(A@T(0,-1.72,.10))
    s.grp();H=C@T(0,2.06,.02,*look);B(H,(0,.67,0),(1.46,1.34,1.32),skin,.24,.5,mat=SKIN,tex=fc)
    for sx in(-1,1):B(H,(sx*.75,.62,-.02),(.16,.32,.26),skin,.075,.5)
    hair(s,H);return hands
def h_boy(s,H):
    c='54290f';B=s.B;q=dict(ro=.55,mat=HAIR)
    B(H,(0,1.18,-.14),(1.62,.62,1.36),c,.27,**q);B(H,(0,.80,-.50),(1.60,1.0,.56),c,.22,**q)
    for x,y,w,l,z,r in((-.60,1.10,.34,.62,.60,.10),(-.33,1.20,.46,.42,.66,.42),(.02,1.24,.52,.40,.69,.46),(.36,1.22,.48,.40,.67,.40),(.64,1.08,.30,.60,.60,-.04)):B(H,(x,y,z),(w,l,.30),c,.13,rot=(-.10,0,r),**q)
    for x,z,a,b,l in((-.42,.22,.25,.55,.50),(-.05,.10,.10,.35,.56),(.34,.16,.2,-.30,.48),(.10,-.35,-.3,-.2,.5),(-.35,-.35,-.3,.3,.46)):B(H,(x,1.46,z),(.52,l,.46),c,.20,rot=(a,0,b),**q)
    for sx in(-1,1):B(H,(sx*.74,.96,.18),(.17,.56,.60),c,.08,**q)
def h_old(s,H):
    B=s.B;q=dict(ro=.7,mat=HAIR)
    for sx in(-1,1):B(H,(sx*.76,.86,-.12),(.20,.62,.86),'d9d6cf',.09,**q)
    B(H,(0,.80,-.62),(1.5,.8,.30),'d9d6cf',.13,**q);B(H,(0,1.37,-.04),(1.66,.34,1.52),'4d5a52',.15,.9,mat=KNIT);B(H,(0,1.24,.72),(1.30,.12,.56),'46524a',.055,.9,rot=(.16,0,0),mat=KNIT)
def h_lady(s,H):
    B=s.B;q=dict(ro=.5,mat=HAIR);c='6e2413'
    B(H,(0,1.18,-.12),(1.62,.60,1.42),c,.26,**q);B(H,(0,.35,-.52),(1.66,2.1,.52),c,.22,**q)
    for sx in(-1,1):B(H,(sx*.76,.50,.12),(.22,1.55,.62),c,.10,**q);B(H,(sx*.36,1.18,.66),(.80,.32,.26),c,.12,rot=(-.1,0,-sx*.30),**q)
    B(H,(0,1.62,-.35),(.62,.55,.62),c,.26,**q)
def h_man(s,H):
    B=s.B;B(H,(0,1.32,-.02),(1.60,.62,1.46),'8f2f24',.24,.9,mat=KNIT);B(H,(0,1.13,-.0),(1.66,.24,1.52),'e6dcc4',.11,.9,mat=KNIT);B(H,(0,1.68,-.02),(.38,.38,.38),'e6dcc4',.18,.9,mat=KNIT);B(H,(0,.72,-.58),(1.5,.6,.3),'23160f',.1,.5)
def h_girl(s,H):
    q=dict(ro=.5,mat=HAIR);c='1d1412'
    s.B(H,(0,1.18,-.12),(1.62,.60,1.42),c,.26,**q);s.B(H,(0,.72,-.52),(1.62,1.1,.5),c,.2,**q);s.B(H,(0,1.10,.66),(1.42,.34,.26),c,.11,**q)
    for sx in(-1,1):s.B(H,(sx*1.0,.62,-.10),(.42,.95,.42),c,.19,rot=(0,0,sx*.18),**q);s.B(H,(sx*.86,1.02,-.10),(.20,.20,.46),'d9483a',.08,.6)
# ---------------------------------------------------------------- places
def house(s,x,z,side,wall,roof,h=5.6,w=6.4,dep=6.2,lit=(1,1,1)):
    """side +1: stands left of the road, front to +x."""
    B=s.B;M=T(x,0,z,0,side*pi/2,0);s.grp()
    B(M,(0,h/2,-dep/2),(w,h,dep),wall,.05,.8,mat=SIDING);B(M,(0,.2,-dep/2),(w+.3,.5,dep+.3),'6b625c',.06,.8,mat=GROUND)
    a=.80;L=(w/2+.7)/cos(a)
    for q in(-1,1):B(M,(q*(w/4+.17),h+(w/4+.02)*tan(a)-.12,-dep/2),(L,.24,dep+1.0),roof,.05,.7,rot=(0,0,-q*a),mat=SHINGLE)
    for i in range(6):y=h+i*.52;ww=w-2*(i*.52+.1)/tan(a);B(M,(0,y+.26,-dep/2),(max(ww,.3),.53,dep-.1),wall,.02,.8,mat=SIDING)
    B(M,(w*.28,h+2.6,-dep*.6),(.8,2.6,.8),'7c3f30',.05,.8,mat=SHINGLE)
    s.grp();tr='e9dcc0'
    B(M,(0,1.45,.03),(1.5,2.7,.16),tr,.04,.5);B(M,(0,1.40,.10),(1.18,2.4,.14),'3f6a5a',.04,.45);B(M,(.40,1.35,.20),(.12,.12,.12),'d2a23c',.055,.25);B(M,(0,.18,.6),(1.9,.34,1.1),'7a6d64',.05,.8)
    for i,(wx,wy) in enumerate(((-2.1,2.1),(2.1,2.1),(0,h-.9))):
        on=lit[i];B(M,(wx,wy,.03),(1.5,1.6,.14),tr,.04,.5);B(M,(wx,wy,.07),(1.2,1.3,.12),(1.,.55,.20) if on else (.05,.07,.13),.01,.3,e=1.5 if on else 0)
        B(M,(wx,wy,.14),(.08,1.3,.07),tr,.02,.5);B(M,(wx,wy,.14),(1.2,.08,.07),tr,.02,.5);B(M,(wx,wy-.88,.14),(1.7,.13,.32),tr,.03,.5)
def tree(s,x,z,k,c,seed):
    r=np.random.default_rng(seed);M=T(x,0,z,0,seed,0);s.grp();s.B(M,(0,1.3*k,0),(.42*k,2.8*k,.42*k),'4b3020',.1,.8,cyl=1,mat=WOOD)
    for i in range(9):a=i*2.4;q=.35+.75*r.random();s.B(M,(q*cos(a)*k,(2.9+1.6*r.random())*k,q*sin(a)*k),(1.35*k,1.15*k,1.35*k),tuple(np.array(rgb(c))*(.75+.5*r.random())),.36*k,.8,rot=(r.uniform(-.4,.4),r.uniform(0,3),r.uniform(-.4,.4)))
SK=['f0b48a','c98457','8a5232','f3c39d']
def wallroom(s,wall,trim='d8c39c'):
    B=s.B;s.grp();B(I,(0,-.1,0),(26,.2,26),'5a3218',.01,.38,mat=WOOD);B(I,(0,6,-6),(26,14,.3),wall,.01,.85,mat=PAPER);B(I,(-7.2,6,0),(.3,14,26),wall,.01,.85,mat=PAPER);B(I,(0,.55,-5.8),(26,1.1,.12),trim,.04,.5);B(I,(0,1.15,-5.76),(26,.12,.22),trim,.05,.5)
def books(s,x0,x1,y,z,seed):
    B=s.B;r=np.random.default_rng(seed);B(I,((x0+x1)/2,y,z),(x1-x0+.3,.16,1.0),'7a4522',.03,.45,mat=WOOD);x=x0
    while x<x1-.3:
        w,h=r.uniform(.16,.34),r.uniform(.8,1.3);B(I,(x+w/2,y+.08+h/2,z+.05),(w,h,.7),str(r.choice(['a63a2a','c98a2b','2d6a72','e0cfa6','5b3a72','3c6b3a'])),.03,.6);x+=w+.03
def at(film,t):
    """The scene of a film module at time t, with its camera worked out."""
    s=Scene();k=max(i for i,c in enumerate(film.CUTS[:-1]) if t>=c-1e-6);film.SHOTS[k](s,t);s.shot=k;s.place=getattr(film,'PLACES',range(99))[k]
    e,a=np.array(s.eye,float),np.array(s.at,float);z=a-e;z/=np.linalg.norm(z);x=np.cross(z,(0,1,0));x/=np.linalg.norm(x);s.axes=x,np.cross(x,z),z;s.eye,s.at=e,a;return s
# ---------------------------------------------------------------- captions: one word at a time
from PIL import Image,ImageDraw,ImageFont
FONT=Path(__file__).resolve().parents[1]/'fonts'/'Montserrat_700Bold.ttf'
@lru_cache(64)
def cap(w,px,hot):
    f=ImageFont.truetype(str(FONT),px);b=f.getbbox(w,stroke_width=px//8);im=Image.new('RGBA',(b[2]-b[0]+8,b[3]-b[1]+8));ImageDraw.Draw(im).text((4-b[0],4-b[1]),w,font=f,fill=(255,214,74) if hot else (255,255,255),stroke_width=px//8,stroke_fill=(16,10,12));return im
def caption(im,t,film):
    q=[(a,w) for a,w in film.WORDS if a<=t+1e-6]
    if not q:return im
    a,w=q[-1];H=im.height;k=1+.16*max(0,1-(t-a)/.09);c=cap(w,int(H*.040*k),w in film.HOT);im.paste(c,((im.width-c.width)//2,int(H*.825-c.height/2)),c);return im
