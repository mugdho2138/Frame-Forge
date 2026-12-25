"""Lantern Town: the 5-second opening that was made to compare the two renderers. Copy this file for a new film.

A film module needs DUR, CUTS (start of each shot, then the end), WORDS (start, word), HOT (yellow words), SHOTS and PLACES.
Shots with the same PLACES number share their still things.
"""
from blockstory.kit import *
DUR=5.0; CUTS=(0,1.52,3.02,4.12,DUR)
WORDS=[(0,'in'),(.14,'this'),(.34,'town'),(.72,'everyone\'s'),(1.16,'lantern'),(1.55,'shows'),(1.80,'how'),(1.97,'long'),(2.20,'they'),(2.36,'have'),(2.56,'left'),(3.05,'mine'),(3.30,'went'),(3.54,'out'),(4.16,'yesterday')]
HOT={'lantern','left','out','yesterday'}
W=dict(look=(.55,.45),brow=.8,mouth='sad')
add(smile=face(mouth='smile'),smile_b=face(mouth='smile',lid=1),lady=face(mouth='smile',lash=True,iris=(.30,.20,.10),browc=(.20,.09,.05)),man=face(iris=(.20,.14,.08),browc=(.08,.05,.04),mouth='smile',look=(-.4,0)),
 old=face(look=(-.75,.75),brow=1.,lid=.24,old=True,browc=(.86,.85,.82),iris=(.25,.38,.50),mouth='none'),old_b=face(look=(-.75,.75),brow=1.,lid=1,old=True,browc=(.86,.85,.82),mouth='none'),
 worry=face(**W),worry_b=face(**{**W,'lid':1}),gasp=face(look=(.65,.5),brow=1.,mouth='o',wide=1.13,pupil=.86),
 stare=face(look=(0,.05),brow=1.15,mouth='wobble',wide=1.12,pupil=.80,tear=True),stare_b=face(brow=1.15,mouth='wobble',lid=1,tear=True),
 t41=tag('41','YEARS'),t68=tag('68','YEARS'),t12=tag('12','YEARS'),t3=tag('3','DAYS',True),t0=tag('0','DAYS',True))
def street(s,t):
    s.still=True;s.grp();B=s.B
    B(I,(0,-.5,-60),(400,.7,260),'5b5a3a',.01,.9,mat=GROUND);B(I,(0,-.27,-40),(8.4,.4,120),'57504f',.02,.75,mat=GROUND)
    for q in(-1,1):B(I,(q*5.2,-.14,-40),(2.1,.42,120),'8c8078',.05,.8,mat=GROUND)
    s.grp();r=np.random.default_rng(3)
    for i in range(16):
        for q in(-1,1):
            z=6-i*3.4;B(I,(q*4.25,.0,z),(.16,.24,3.3),'a3978c',.05,.8)
    for i,(z,wl,rf,wr,rr) in enumerate(((-3,'c58d4e','4d3440','5f7f86','5a2f2a'),(-12,'a65d49','3a3f4c','c9a873','4a3a36'),(-21,'6d8069','5a2f2a','b57a4a','3a3f4c'),(-30,'c9a873','4a3a36','8a5a5e','4d3440'),(-39,'5f7f86','4d3440','c58d4e','5a2f2a'))):
        house(s,-7.6,z,1,wl,rf,5.4+.5*(i%2),lit=(1,i%2,1));house(s,7.6,z-3,-1,wr,rr,5.6-.4*(i%2),lit=(i%2==0,1,1))
    for x,z,k,sd in((-6.6,3.2,1.05,1),(6.7,1.6,1.0,2),(-6.5,-7.6,1.1,3),(6.6,-10.6,1.05,4),(-6.5,-16.5,1.1,5),(6.6,-19.5,1.1,6)):tree(s,x,z,k,['b8561f','c9791f','a63f1c'][sd%3],sd)
    # lantern tower at the end of the road
    s.grp();z=-52
    B(I,(0,9,z),(6.4,19,6.4),'7f6a62',.1,.8,mat=SHINGLE);B(I,(0,18.8,z),(7.6,.8,7.6),'5a4640',.1,.7);B(I,(0,21.4,z),(3.2,4.4,3.2),(1.,.55,.18),1.0,.5,e=2.6,cyl=1,mat=FLAME)
    for a in(-1,1):
        for b in(-1,1):B(I,(a*2.7,21.4,z+b*2.7),(.6,5.2,.6),'5a4640',.1,.7)
    for i in range(5):B(I,(0,24.3+i*.8,z),(7.8-i*1.5,.9,7.8-i*1.5),'3c3340',.08,.7)
    B(I,(0,3.2,z+3.2),(2.6,5,.3),(1.,.5,.18),.05,.5,e=1.2)
    s.grp()
    for i in range(9):B(I,(-70+i*17+4*sin(i*5),-2,-95-8*(i%3)),(34,18+7*sin(i*2.3)**2,24),'5b4a5a',4,.9,rot=(0,.4*sin(i),0))
    for z in(-7,-25):
        for q in(-1,1):B(I,(q*4.7,2.2,z),(.16,4.6,.16),'2a2626',.05,.4,cyl=1);B(I,(q*4.7,4.7,z),(.5,.6,.5),(1.,.6,.25),.1,.5,e=2.4);B(I,(q*4.7,5.1,z),(.72,.16,.72),'2a2626',.05,.4)
    s.still=False
    # people: walk toward the lens, one lantern each
    for i,(x,z,v,sk,top,leg,fc,hr,tg,ph,sc) in enumerate(((-1.75,-1.6,2.5,0,'2f6f7a','3a3550','smile' if not .62<t<.74 else 'smile_b',h_man,'t41',0.,None),(1.75,-4.4,2.4,3,'b8862c','4b2f2a','lady',h_lady,'t68',1.9,'e6dcc4'),(-.55,-8.6,2.3,1,'8c3b34','2f3a48','smile',h_girl,'t12',3.1,None),(2.5,-13,2.4,2,'4c6b46','3a2d28','man',h_boy,None,.8,None),(-2.7,-14.5,2.4,0,'5b4a78','2a2a35','man',h_old,None,2.4,None))):
        w=t*5.2+ph;small=.76 if hr is h_girl else 1;M=T(x,.07+.07*abs(cos(w)),z+v*t,0,.05*sin(w)-.06*x,.018*sin(w))@np.diag([small,small,small,1]) if small==1 else None
        if M is None:M=T(x,.07+.05*abs(cos(w)),z+v*t,0,.05*sin(w),0)
        a=.42*sin(w);side=1 if x<0 else 0
        up=(-1.22+.05*sin(w),0,(.10 if side else -.10));sw=(-a*.8,0,-.06 if side else .06)
        hd=person(s,M,SK[sk],top,leg,fc,hr,look=(.02*sin(2*w),.10*sin(t*1.3+i),0),armL=sw if side else up,armR=up if side else sw,legs=(a,-a),coat=i in(0,3),scarf=sc)
        g=hd[1 if side else 0][:3,3];lantern(s,T(g[0],g[1]-.18,g[2]+.05,.05*sin(w-.7),-.04*x,.07*sin(w-.5)),.95 if i!=2 else .8,t,tg,16,i*1.7)
    s.lamp((-46,16,-70),7,(1.,.46,.24),17000);s.lamp((14,26,34),6,(.55,.55,1.),2300)
    s.sky=((.10,.10,.30),(.80,.30,.17),(1.0,.36,.10),(-.52,.10,-.84),.0022);s.exp=1.0
    u=E(t,-.6,2.4);s.eye=(.55-.35*u,5.3-.5*u,10.4+1.95*t);s.at=(.05,4.3,-9);s.fov=.60;s.focus=10.6-.45*t;s.ap=.035;s.sun=((-46,16,-70),(1.,.50,.28));s.box=((0,2,-6),24.)
def oldman(s,t):
    B=s.B;s.still=True;wallroom(s,'6e3f35')
    s.grp()  # armchair
    B(I,(.55,2.9,-1.15),(3.5,4.6,.7),'3f5a4a',.28,.9,mat=KNIT);B(I,(.55,.95,-.1),(3.4,1.0,2.4),'3f5a4a',.2,.9,mat=KNIT)
    for q in(-1,1):B(I,(.55+q*1.95,1.6,-.0),(.62,1.9,2.6),'4a6856',.24,.9,mat=KNIT)
    s.grp();books(s,-6.0,-2.2,4.4,-5.35,2);books(s,-6.0,-2.2,6.4,-5.35,5)
    B(I,(4.0,5.6,-5.8),(2.5,3.1,.14),'9a6a2c',.05,.4);B(I,(4.0,5.6,-5.72),(2.1,2.7,.06),'33475a',.01,.6);B(I,(4.0,5.1,-5.68),(1.1,1.3,.03),'b98a62',.01,.7);B(I,(4.0,6.05,-5.68),(.7,.7,.03),'e2b48c',.01,.7)
    s.still=False;t0=t-CUTS[1];br=.012*sin(t0*3.4)
    f=.30+.05*sin(t*11)+(-.14*E(t0,.75,.85)+.14*E(t0,.95,1.15))
    fc='old_b' if .50<t0<.61 else 'old'
    hd=person(s,T(.55,-.35+br,.25,0,-.10,0),'eebd98','7a5c86','3a3550',fc,h_old,look=(.20+.02*sin(t0*2),-.26,.03),armL=(-1.42,-.22,.12),armR=(-.75,.25,-.1),legs=(-1.5,-1.5),lean=-.02,scarf='d8c7a4')
    g=hd[0][:3,3];lantern(s,T(g[0],g[1]-.20,g[2]+.12,0,.10,.05*sin(t0*3.1)*exp(-t0*.6)),f,t,'t3',52,.4)
    s.lamp((2.5,7.5,8.5),1.5,(1.,.62,.42),62);s.lamp((-4.6,7.2,-3.8),.7,(.30,.44,1.),24)
    s.sky=((.012,.014,.03),(.03,.022,.022),(0,0,0),(0,1,0),0.);s.exp=1.25
    u=E(t0,-.2,1.7);s.eye=(-1.15+.22*u,3.75+.12*u,8.35-.55*u);s.at=(-.28+.03*u,3.28+.18*u,.6);s.fov=.43;s.focus=6.75-.5*u;s.ap=.05;s.sun=None;s.box=((0,3,0),8.)
def boyroom(s,t,close):
    B=s.B;s.still=True;wallroom(s,'2f5b4c');OUT=3.56;life=1-E(t,3.36,OUT);night=E(t,3.42,3.72)
    s.grp();wx,wy=2.95,5.1
    B(I,(wx,wy,-5.90),(2.7,3.3,.06),(.03,.055,.16),.01,.3,e=1.)
    for a,b,w,h in((-1.4,0,.22,3.6),(1.4,0,.22,3.6),(0,-1.75,3.1,.26),(0,1.75,3.1,.22),(0,0,.1,3.4),(0,.1,2.8,.1)):B(I,(wx+a,wy+b,-5.72),(w,h,.3),'cdbd9a',.04,.5)
    s.grp();books(s,-6.2,-1.6,3.9,-5.35,2);books(s,-6.2,-1.6,5.8,-5.35,7)
    s.grp();B(I,(0,2.0,1.35),(7.2,.22,3.0),'9a5626',.06,.32,mat=WOOD)
    for x in(-3.3,3.3):
        for z in(.2,2.5):B(I,(x,.95,z),(.3,1.9,.3),'7a401c',.05,.4)
    B(I,(-2.05,2.42,1.55),(.62,.64,.62),'c9d6d2',.08,.25,cyl=1);B(I,(-2.42,2.42,1.55),(.24,.36,.1),'c9d6d2',.045,.25)
    B(I,(-.25,2.125,2.25),(1.5,.02,1.0),'f3e6c4',.008,.8,rot=(0,.12,0))
    for i,(z,q) in enumerate(((1.95,1),(2.12,0),(2.29,1),(2.46,0))):B(I,(-.27,2.137,z),(.85+.25*q,.008,.03),'5b4a3a',.002,.8,rot=(0,.12,0))
    s.grp();B(I,(0,2.6,-1.25),(2.3,4.4,.25),'6a3818',.08,.4,mat=WOOD);s.still=False
    if close:t0=t-CUTS[3];fc='stare_b' if .36<t0<.44 else 'stare';lk=(-.02,.10-.08*E(t0,0,.3),-.03);jump=0
    else:
        t0=t-CUTS[2];g=E(t,OUT,OUT+.10);fc='gasp' if g>.5 else 'worry_b' if .16<t0<.24 else 'worry';lk=(.16-.10*g,.34,-.05+.02*g);jump=.10*sin(pi*sat((t-OUT)/.22))
    person(s,T(-.10,-1.02+.015*sin(t*3.2)+jump,-.25,0,.04,0),'e8a877','dc961c','3a3550',fc,h_boy,look=lk,armL=(-1.26,-.34,0),armR=(-1.26,.34,0),legs=(-1.5,-1.5),lean=.05,scarf='c4800e')
    lantern(s,T(1.42,3.83,2.15,0,-.20,0),life if life>.03 else -.9*sat((t-OUT)/.9)*.55,t,'t0',34,.9,ty=-1.45)
    s.lamp((3.0,7.4,-3.2),.6,(.30,.50,1.),34+20*night)
    s.lamp((-5,6.5,8),1.5,(.30,.46,1.),6+84*night);s.lamp((-3.5,7,7),1.5,(1.,.66,.45),26*(1-night)+.01)
    s.sky=((.010,.014,.035),(.012,.016,.035),(0,0,0),(0,1,0),0.);s.exp=1.25+.45*night;s.sun=None;s.box=((0,3,0),8.)
    if close:u=E(t0,-.1,1.2);s.eye=(-.55+.10*u,3.55,6.3-.45*u);s.at=(-.02,3.50,0);s.fov=.40;s.focus=5.55-.45*u;s.ap=.06
    else:u=E(t0,-.2,1.4);s.eye=(-1.05+.12*u,4.2,8.9-.35*u);s.at=(.50,3.42,0);s.fov=.43;s.focus=8.25-.35*u;s.ap=.06
SHOTS=(street,oldman,lambda s,t:boyroom(s,t,False),lambda s,t:boyroom(s,t,True));PLACES=(0,1,2,2)
