"""The rest of the film as pictures, scenes 3 to 14: python rest.py [16 17 ...] [--small]
Who speaks moves the lips; faces stay in sight; whoever stands is built upright; one night keeps one fog and one darkness."""
import sys, time, cast; from cast import _P
import opening as OPN; from opening import *
from figs import *
from shots import CABIN, torchlight, who, TORCH as _T
RS=_P(__file__).resolve().parents[1]/"images"/"rest"; RS.mkdir(parents=True,exist_ok=True)
q_=lambda:OPN.Q
FPX=[1500]
# ==== 3. the quarrel: the same yard, the sun goes down ================================================================
def low_sun(p,k=2.7,**kw): return golden(p,(-.62,.30,.72),k,**{**dict(sky=gold_sky((-.75,.14,.45)),sky_gain=.72,ambient=.60,fog=.016,fog_color=(.98,.70,.44),wet=.1,exposure=.93),**kw})
YS=lambda:place("ysun",lambda:low_sun(yard(q_(),True)))
EVE=Light(key=(-.66,.40,.56),key_c=(1.06,.80,.52),amb=(.46,.43,.47),rim=(-.75,.5),rim_c=(1.0,.70,.36),rim_k=.85)
EVB=replace(EVE,key=(-.55,.45,.6))
BAG=lambda px=900:Sheet(bagpic(px,EVE),(1.07,.335,-1.05),TALL*.92,FOOT*.92,.92)
SJ,BJ=(.78,-.012,.80),(1.92,-.012,.80)
def pair3(e,sj=None,bj=None,sl=None,bl=None,sf=48,bf=130,sn=None,bn=None,sp="sajib_play",pp="gamcha",px=2700,bk=None):
    s=stand(sp,sj or SJ,e,sf,sl,EVE,near=sn,px=px); b=stand("baba_blue",bj or BJ,e,bf,replace(bl,prop=pp),EVB,near=bn,px=px,glow=.97); return [BAG(),s,b]
def r16():
    p=YS(); e=(1.36,1.36,4.05); return replace(p,sheets=pair3(e,sl=P_(mouth="smile",brow=.2,lids=.05,gaze=(.5,0)),bl=P_(mouth="smile",brow=.2,lids=.18,gaze=(-.55,0)),sn=(.47,.98,18),bn=(-.44,1.00,165)),eye=e,at=(1.36,1.02,.3),fov=42,focus=3.3)
def r17():
    p=YS(); e=(1.62,1.40,3.25); return replace(p,sheets=pair3(e,sl=P_(mouth="flat",brow=.4,lids=.12,gaze=(.5,-.1)),bl=P_(mouth="e",brow=.55,lids=.10,gaze=(-.75,-.45)),bn=(-.30,.86,205)),eye=e,at=(1.50,1.08,.2),fov=42,focus=2.5)
def r18():
    p=YS(); e=(1.02,1.42,2.75); return replace(p,sheets=pair3(e,sl=P_(mouth="e",brow=.45,lids=.18,gaze=(-.45,-.45)),bl=P_(mouth="flat",brow=.5,lids=.1,gaze=(-.6,0)),sf=62,bn=(-.24,.80,215)),eye=e,at=(1.12,1.16,.2),fov=40,focus=1.95)
def r19():
    p=YS(); e=(1.72,1.42,2.72); return replace(p,sheets=pair3(e,sl=P_(mouth="flat",brow=.3,lids=.1,gaze=(.6,0)),bl=P_(mouth="o",brow=.95,lids=.12,gaze=(-.55,.05)),bf=122,bn=(-.40,.98,150)),eye=e,at=(1.62,1.16,.2),fov=40,focus=1.95)
def r20():
    p=YS(); e=(1.30,1.38,3.05); return replace(p,sheets=pair3(e,sl=P_(mouth="shout",brow=-.95,lids=.02,eyes="wide",gaze=(.45,.05)),bl=P_(mouth="flat",brow=.7,lids=.08,eyes="wide",gaze=(-.5,0)),sf=38,sn=(.50,.98,12),bn=(-.18,.72,235)),eye=e,at=(1.34,1.08,.2),fov=43,focus=2.3)
def r21():
    p=YS(); e=(1.98,1.40,2.35); b=stand("baba_blue",BJ,e,112,P_(mouth="sad",brow=.95,lids=.34,gaze=(-.25,-.55),prop="gfist"),EVB,near=(-.16,.93,60),px=3300,glow=.95)
    return replace(p,sheets=[BAG(),b],eye=e,at=(1.74,1.12,.3),fov=38,focus=1.55)
def r22():
    p=YS(); e=(.35,1.30,5.0); s=stand("sajib_go",(-.62,-.012,2.45),e,122,P_(mouth="flat",brow=.55,lids=.22,gaze=(.85,.05)),EVE,px=2700,glow=.86); b=stand("baba_blue",(2.36,.328,-1.36),e,124,P_(mouth="sad",brow=.9,lids=.25,gaze=(-.6,0)),EVB,near=(-.40,1.02,95),far=None,px=1500,glow=.92)
    return replace(p,sheets=[b,s],eye=e,at=(.55,1.08,-.2),fov=41,focus=2.7)
# ==== 4. six months: one room in Dhaka ================================================================================
def lamp_on(s,x,y,z,on): turned(s,(x,y,z),[(.055,0),(.06,.02),(.02,.03),(.016,.12)],hexc("3f6f5a"),TIN,28); turned(s,(x,y,z),[(.028,.115),(.040,.15),(.030,.20),(.016,.26)],(3.6,2.1,.75) if on else (.20,.22,.20),GLOW,24,tr=1.0)
def room(kind):
    """A mess room of the nineties: lime-washed walls with damp, one barred window, plank beds, a table."""
    s=Soup(); H=Hills(4); wall=hexc("c3c9ae"); zb=-1.35; wx0,wx1,wy0,wy1=-.05,1.15,1.00,1.98
    def panel(x0,x1,y0,y1,z=zb,c=wall,n=60):
        X,Y=np.meshgrid(np.linspace(x0,x1,n),np.linspace(y0,y1,max(8,n//2))); h_=lambda k,l:np.clip(H(X*1.2,Y,k,l),0,1); d=.88+.30*h_(.10,1)-.10*h_(.4,2); d=np.where(Y<.50+.12*(h_(.3,2)-.5),d*.66,d); s.grid(np.stack([X,Y,z+.012*(H(X,Y,.2)-.5)],-1),np.stack([X,Y],-1),c[None,None]*d[...,None],CLAY)
    panel(-3.2,wx0,-.03,2.75); panel(wx1,3.2,-.03,2.75); panel(wx0,wx1,-.03,wy0,n=30); panel(wx0,wx1,wy1,2.75,n=30)
    for x in(-3.2,3.2):
        Y,Z=np.meshgrid(np.linspace(0,2.75,20),np.linspace(zb,3.5,30),indexing="ij"); s.grid(np.stack([0*Y+x,Y,Z],-1),np.stack([Z,Y],-1),wall*.80,CLAY,flip=x<0)
    X,Z=np.meshgrid(np.linspace(-3.2,3.2,80),np.linspace(zb,4,60)); s.grid(np.stack([X,.004*(H(X,Z,.2)-.5),Z],-1),np.stack([X,Z],-1),hexc("77736a")[None,None]*(.80+.35*np.clip(H(X,Z,.12,1),0,1))[...,None],CLAY)
    fr=hexc("5a4632")
    for x in(wx0,(wx0+wx1)/2,wx1): s.box((x,(wy0+wy1)/2,zb-.01),(.055,wy1-wy0+.05,.10),fr,WOOD)
    for y in(wy0,wy1): s.box(((wx0+wx1)/2,y,zb-.01),(wx1-wx0+.06,.055,.13 if y==wy0 else .10),fr,WOOD)
    for i in range(9): x=wx0+.07+i*(wx1-wx0-.14)/8; s.tube([(x,wy0,zb-.03),(x,wy1,zb-.03)],.010,hexc("4a4a48"),TIN,8)
    for sg,x in((-1,wx0),(1,wx1)): s.box((x+sg*.24,(wy0+wy1)/2,zb+.05),(.46,wy1-wy0,.03),hexc("47685a"),WOOD); [s.box((x+sg*.24,y,zb+.07),(.40,.035,.02),hexc("3b584c"),WOOD) for y in(wy0+.12,(wy0+wy1)/2,wy1-.12)]
    # the table under the window
    tb=hexc("6a4b32"); s.box((.62,.600,-.98),(1.22,.040,.56),tb,WOOD); [s.box((.62+a*.55,.30,-.98+b*.23),(.05,.60,.05),tb*.8,WOOD) for a in(-1,1) for b in(-1,1)]; s.box((.62,.55,-.73),(1.12,.07,.02),tb*.85,WOOD)
    turned(s,(1.08,.62,-1.05),[(.03,0),(.045,.005),(.048,.10),(.042,.105),(.040,.02)],hexc("8f9aa0"),TIN,28)
    for i,c in enumerate(("7a3b30","2f4f6b","b59a5a","566a4a")): s.box((.90,.635+i*.034,-1.10),(.24-.02*(i%2),.032,.17),hexc(c),PLAIN,yaw=.1*i-.1)
    lamp_on(s,.20,.62,-1.12,kind=="night")
    # a stool, a rope with clothes, a calendar
    s.box((-.33,.352,-.58),(.36,.035,.32),hexc("73543a"),WOOD); [s.box((-.33+a*.14,.17,-.58+b*.12),(.04,.34,.04),hexc("5d4330"),WOOD) for a in(-1,1) for b in(-1,1)]
    s.tube([(-3.1,2.12,-1.15),(-1.7,2.02,-1.18),(-.45,2.10,-1.28)],.006,hexc("8a8272"),PLAIN,5)
    for x,w,h,c in((-2.35,.42,.62,"6d7f8f"),(-1.75,.36,.50,"b9a98a"),(-1.25,.38,.66,"7a4a44")): u,v=np.meshgrid(np.linspace(-.5,.5,24),np.linspace(0,1,20)); y=2.045-v*h; s.grid(np.stack([x+u*w*(1+.10*v),y,-1.17+.030*np.sin(u*17)*v+.02*v],-1),np.stack([u,v],-1),hexc(c)[None,None]*(.85+.25*np.sin(u*17))[...,None],PLAIN,tr=.3,flip=True)
    s.box((1.95,1.62,zb+.012),(.34,.46,.012),hexc("ddd5c0"),PLAIN); s.box((1.95,1.74,zb+.020),(.30,.18,.006),hexc("7d9a86"),PLAIN); [s.box((1.95+.045*(i%6-2.5),1.60-.04*(i//6),zb+.020),(.022,.014,.005),hexc("4a4a4a"),PLAIN) for i in range(24)]
    # plank beds with mats; at night two men sleep under quilts
    for cx,cz in((-1.95,-.85),(2.25,-.62)): 
        s.box((cx,.30,cz),(1.75,.05,.80),hexc("6e4f35"),WOOD); [s.box((cx+a*.80,.14,cz+b*.33),(.06,.28,.06),hexc("5a402c"),WOOD) for a in(-1,1) for b in(-1,1)]; s.box((cx,.355,cz),(1.70,.06,.76),hexc("b8ac90"),PLAIN,tr=.3)
        if kind=="night":
            U,V=np.meshgrid(np.linspace(0,1,70),np.linspace(-1,1,40)); q=np.sqrt(np.clip(1-V**2,0,1)); hh=(.27+.04*np.sin(U*9+cx))*np.clip(np.minimum(U,1-U)*9,0,1)**.5; s.grid(np.stack([cx-.52+U*1.36,.385+hh*q,cz+V*.37],-1),np.stack([U*4,V*2],-1),(hexc("8a4a44") if cx<0 else hexc("3f5f7a"))[None,None]*np.where((np.sin(U*46)>.75)|(np.sin(V*20)>.8),1.55,1.0)[...,None],PLAIN,tr=.2,flip=True)
        else: s.box((cx,.40,cz),(1.6,.05,.70),hexc("8a4a44" if cx<0 else "3f5f7a"),PLAIN,tr=.3)
        s.box((cx-.70,.43,cz),(.30,.10,.52),hexc("d8d0bc"),PLAIN,tr=.4)
    # torn paper on the floor, more with every month
    r=np.random.default_rng(6); n=dict(rain=5,autumn=34,night=40)[kind]
    for i in range(n):
        x,z=r.uniform(-1.0,1.75),r.uniform(-.15,1.35); a=r.uniform(.035,.055)
        if i%3: 
            g=np.linspace(0,2*pi,13)[:-1]; t=np.linspace(0,pi,8); G=np.stack(np.broadcast_arrays(x+a*np.sin(t)[:,None]*np.cos(g)*(1+.22*r.normal(0,1,(8,12))),a*.8+a*.85*np.cos(t)[:,None]*(1+.12*r.normal(0,1,(8,12))),z+a*np.sin(t)[:,None]*np.sin(g)*(1+.22*r.normal(0,1,(8,12)))),-1); s.grid(G,np.zeros((8,12,2)),hexc("e2dac6"),PLAIN,tr=.3,wrap=True)
        else: s.box((x,.008,z),(.10,.004,.075),hexc("e6dfcc"),PLAIN,yaw=r.uniform(0,3))
    s.box((.36,.6235,-.80),(.20,.004,.26),hexc("ece4d0"),PLAIN,yaw=.12); [s.box((.35+.004*i,.6262,-.88+i*.028),(.13,.0015,.004),hexc("2c3a58"),PLAIN,yaw=.12) for i in range(2 if kind=="rain" else 1)]
    # the street outside: roofs, a wall, wires
    for i,(x,w,h,c) in enumerate(((-4.5,4,3.2,"7d7566"),(-.6,3.0,2.3,"8a7d6c"),(2.6,3.2,3.6,"70695e"),(6.4,3.8,2.7,"857866"))): s.box((x,h/2-1.6,-9-.6*i),(w,h,2),hexc(c),CLAY); [s.box((x-w/2+.6+k*.95,h-1.6-.9-.8*j,-7.97-.6*i),(.42,.46,.03),(.9,.55,.22) if kind=="night" and (k+j+i)%4==0 else hexc("2c2f30"),GLOW if kind=="night" and (k+j+i)%4==0 else PLAIN) for k in range(int(w/.95)) for j in range(1+(h>3))]
    for y in(1.95,2.12): s.tube([(-7,y+.5,-6),(0,y,-6),(7,y+.4,-6)],.014,hexc("222222"),PLAIN,5)
    return [s.done()]
def grey(top,low): y=np.clip(np.cos((np.arange(128)+.5)/128*pi),0,1)[:,None,None]; return ((np.array(low)*(1-y)**1.5+np.array(top)*(1-(1-y)**1.5))*np.ones((1,256,1))).astype("f4")
def rain(n=520,seed=2):
    a=np.zeros((900,1200),np.float32); r=np.random.default_rng(seed)
    for _ in range(n): x,y,l=r.integers(0,1200),r.integers(-60,900),r.integers(40,130); cv2.line(a,(int(x),int(y)),(int(x-l*.10),int(y+l)),float(r.uniform(.35,.85)),2 if r.random()<.6 else 3,cv2.LINE_AA)
    return (np.dstack([a*.80,a*.86,a*.92,a])*255).clip(0,255).astype("u1")
INDOOR=dict(shadow=(.0,.002,.010),light=(.010,.004,-.008),sat=.96,contrast=1.10,bloom=.42,edge=.36,grain=.004)
def ROOM(kind):
    def f():
        W=Lamp("spot",(.75,2.5,-4.2),(.10,.55,.9),dict(rain=(11,12,13),autumn=(52,34,15),night=(2.0,2.9,4.8))[kind],cone=26,soft=.6,haze=dict(rain=.10,autumn=.40,night=.22)[kind],blur=2.2,reach=12); L=[W]
        if kind=="night": L+=[Lamp("spot",(.20,.86,-.98),(.1,.2,.8),(1.5,.88,.36),cone=78,soft=.9,haze=.05,blur=4,reach=6)]
        else: L+=[Lamp("spot",(.6,1.55,-1.2),(-.2,.3,1.6),dict(rain=(1.5,1.65,1.8),autumn=(3.6,2.3,.95))[kind],cone=78,soft=1,haze=0,blur=5,reach=8)]
        return Place(room(kind),L,[],(0,1,3),(0,1,0),40,dict(rain=grey((.42,.47,.52),(.62,.66,.69)),autumn=grey((.34,.52,.80),(.95,.86,.66)),night=grey((.018,.028,.050),(.050,.075,.120)))[kind],1.0,0,dict(rain=1.05,autumn=1.05,night=1.1)[kind],dict(rain=.016,autumn=.012,night=.030)[kind],3,0,dict(rain=(.6,.66,.72),autumn=(.95,.80,.55),night=(.42,.55,.80))[kind],.5,None,.25,3,.5,dict(rain=1.12,autumn=.92,night=1.75)[kind],dict(INDOOR))
    return place("room"+kind,f)
RL=dict(rain=Light(key=(.45,.35,.35),key_c=(.66,.72,.78),amb=(.36,.39,.43),rim=(.85,.4),rim_c=(.80,.90,1.0),rim_k=1.0),autumn=Light(key=(.45,.40,.40),key_c=(.98,.80,.52),amb=(.40,.38,.38),rim=(.85,.45),rim_c=(1.0,.82,.50),rim_k=1.2),night=Light(key=(.75,-.05,.4),key_c=(.86,.60,.34),amb=(.17,.21,.32),rim=(-.5,.7),rim_c=(.45,.60,.95),rim_k=1.0))
def seated(name,at,e,face,look,light,near=None,far=None,px=2400,glow=1.0,nod=0.0,h=0.0,**k):
    d=np.array([e[0]-at[0],0,e[2]-at[2]]); d/=np.linalg.norm(d); r=np.array([d[2],0,-d[0]]); w=np.degrees(np.arctan2(d[2],d[0]))-90; S=B.body(.3,r,d,face=face+w,sit=1,front="R" if face<90 else "L",nod=nod,life=.3,**k)[0]; return person(name,M.reach(S,near,far),look,(at[0],at[1]+h,at[2]),px,light,glow)
def r23():
    p=ROOM("rain"); e=(.42,1.36,2.35); s=seated("sajib_play",(-.33,.0,-.60),e,34,P_(mouth="flat",brow=.7,lids=.30,gaze=(.55,-.70),prop="pen"),RL["rain"],near=(.545,.735,-30),far=(.44,.69,-8),px=2500)
    return replace(p,sheets=[Sheet(rain(),(.55,-.2,-2.4),3.6,0,.95),s],eye=e,at=(.22,.98,-1.0),fov=44,focus=3.0)
def r24():
    p=ROOM("autumn"); e=(.28,1.42,2.55); s=seated("sajib_play",(-.33,.0,-.60),e,46,P_(mouth="sad",brow=.85,lids=.26,gaze=(.2,-.75),prop="paper"),RL["autumn"],near=(.33,.78,40),far=(.42,.80,120),px=2400)
    return replace(p,sheets=[s],eye=e,at=(.22,.82,-.7),fov=46,focus=3.2)
def r25():
    p=ROOM("night"); e=(-.55,1.30,2.70); s=seated("sajib_mess",(-1.02,-.05,-.02),e,58,P_(mouth="o",brow=.9,lift=.6,eyes="wide",gaze=(.85,.25)),RL["night"],near=(.20,.62,-20),far=(.34,.60,-30),px=2700)
    if "bed" not in KEEP:
        q=Soup(); q.box((-.72,.22,.02),(2.0,.05,.80),hexc("6e4f35"),WOOD); [q.box((-.72+a*.92,.10,.02+b*.33),(.06,.20,.06),hexc("5a402c"),WOOD) for a in(-1,1) for b in(-1,1)]; q.box((-.72,.27,.02),(1.94,.05,.76),hexc("a89a7c"),PLAIN,tr=.3); q.box((-1.52,.34,-.05),(.28,.10,.50),hexc("d8d0bc"),PLAIN,tr=.4)
        U,V=np.meshgrid(np.linspace(0,1,80),np.linspace(-1,1,50)); w=np.sqrt(np.clip(1-V**2,0,1)); hh=(.10+.22*np.exp(-((U-.30)/.17)**2)+.015*np.sin(U*23+V*3))*np.clip(np.minimum(U*7,(1-U)*9),0,1)**.5; q.grid(np.stack([-1.22+U*1.42,.29+hh*w**.8,.04+V*.40],-1),np.stack([U*4,V*2],-1),hexc("7a5a3c")[None,None]*np.where((np.sin(U*52)>.80)|(np.sin(V*22)>.82),1.7,1.0)[...,None],PLAIN,tr=.2,flip=True); KEEP["bed"]=q.done()
    ml=[lie("milon",(-2.46,.43,-.70),RL["night"],900,.62),lie("tota",(1.72,.43,-.45),RL["night"],900,.55)]
    return replace(p,meshes=p.meshes+[KEEP["bed"]],sheets=ml+[s],eye=e,at=(-.30,1.02,-.9),fov=46,focus=2.7)
def lie(name,at,light,px=900,glow=.7,rot=86):
    """Asleep, head to the left; the quilt in front hides the rest."""
    st=Stage(px); st.lay(draw_skel(name,up(82),P_(eyes="shut",mouth="flat"),st.fp,tilt(light,rot)),rot,(0,1.15),(0,.22)); x=(np.arange(st.im.shape[1])/st.s-SW/2); st.im*=np.clip((.27-x)/.02,0,1)[None,:,None]; return st.sheet(at,glow)
def stall():
    """A pavement shop in winter: a plank table with piles of shawls, more on a rope, old walls in the haze."""
    s=Soup(); H=Hills(9); r=np.random.default_rng(3); X,Z=np.meshgrid(np.linspace(-7,7,120),np.linspace(-1.9,4,60)); s.grid(np.stack([X,.01*(H(X,Z,.15)-.5),Z],-1),np.stack([X,Z],-1),hexc("827b70")[None,None]*(.80+.35*np.clip(H(X,Z,.10,1),0,1))[...,None],CLAY)
    for x in np.arange(-7,7,.6): s.box((x,.004,1.0),(.008,.006,6),hexc("4c4840"),PLAIN)
    X,Y=np.meshgrid(np.linspace(-7,7,160),np.linspace(-.06,4.5,70)); c=np.where((Y<1.0)[...,None],hexc("8a5f4c")*.9,hexc("c1ab86")); s.grid(np.stack([X,Y,-1.95+.02*(H(X,Y,.3)-.5)],-1),np.stack([X,Y],-1),c*(.74+.42*np.clip(H(X,Y,.12,1),0,1))[...,None],CLAY)
    for x0 in(-3.4,2.4):
        s.box((x0,1.25,-1.90),(1.7,2.4,.06),hexc("54707a"),TIN); [s.box((x0,.12+i*.105,-1.865),(1.66,.020,.02),hexc("3e555e"),TIN) for i in range(23)]
    tb=hexc("70543a"); s.box((.35,.58,-.45),(2.5,.045,.72),tb,WOOD); [s.box((.35+a*1.15,.29,-.45+b*.30),(.06,.58,.06),tb*.8,WOOD) for a in(-1,1) for b in(-1,1)]; s.box((.35,.40,-.10),(2.42,.34,.012),hexc("6f7f58"),PLAIN,tr=.2)
    cols=("6b3f2b","7a3b34","3f5a4a","8a7a5a","41506b","9a8f80","5b3a52","6f5a3a")
    for i in range(7):
        n=3+(i*5)%5
        for j in range(n): c=hexc(cols[(i*3+j)%8]); s.box((-.72+i*.36+r.normal(0,.006),.628+j*.050,-.42+r.normal(0,.01)),(.31,.046,.42),c,PLAIN,tr=.25,yaw=r.normal(0,.03)); s.box((-.72+i*.36,.628+j*.050,-.205),(.30,.012,.012),c*1.7,PLAIN)
    for x in(-1.25,1.95): s.tube([(x,0,-1.25),(x,2.35,-1.25)],.030,hexc("a08a50"),PLAIN,10)
    s.tube([(-1.35,2.22,-1.25),(2.05,2.22,-1.25)],.022,hexc("a08a50"),PLAIN,9)
    for i in range(6): x=-.98+i*.545; c=hexc(cols[(i*3+1)%8]); u,v=np.meshgrid(np.linspace(-.5,.5,36),np.linspace(0,1,24)); hem=np.where((v>.90)[...,None],hexc("c2a064"),np.where((np.abs(v-.84)<.015)[...,None],hexc("c2a064"),c)); s.grid(np.stack([x+u*.48,2.24-v*(1.02+.12*(i%2)),-1.225+.028*np.sin(u*24+i)*(.3+v)],-1),np.stack([u,v],-1),hem*(.86+.26*np.sin(u*24+i))[...,None],PLAIN,tr=.25,flip=True)
    return [s.done()]
WINT=Light(key=(-.45,.60,.55),key_c=(.86,.80,.70),amb=(.48,.50,.53),rim=(-.75,.5),rim_c=(.95,.92,.86),rim_k=.7)
def r26():
    f=lambda:Place(stall(),[Lamp("sun",(-.55,.75,.70),(.3,0,-.4),(1.55,1.38,1.12),size=9,haze=.12,blur=6)],[],(0,1,3),(0,1,0),40,grey((.52,.58,.66),(.84,.82,.76)),.90,0,.62,.018,3.5,0,(.86,.84,.80),.40,None,.2,3,.5,.98,dict(shadow=(.0,.002,.008),light=(.012,.004,-.010),sat=.96,contrast=1.10,bloom=.30,edge=.28,grain=.004))
    p=place("stall",f); e=(.10,1.38,3.05); s=stand("sajib_day",(-.42,0,.42),e,50,P_(mouth="smile",brow=.35,lids=.22,gaze=(.55,-.55),prop="folded"),WINT,near=(.40,.92,15),far=(.52,.86,10),px=2700); v=stand("vendor",(1.12,.0,-.98),e,116,P_(mouth="smile",lids=.1,gaze=(-.6,-.05)),WINT,px=2000,glow=.92)
    return replace(p,sheets=[v,s],eye=e,at=(.30,1.06,-.4),fov=42,focus=2.7)
# ==== 5. the empty road ===============================================================================================
def ROAD(near=True):
    def f():
        p=road(q_()); ms=list(p.meshes); bz=.55 if near else -10.5; x0=-.62; v,i,row=ms[2]; row=row.copy(); row[:,2]=bz; ms[2]=(v,i,row); s=Soup(); xs=x0+1.18; zd=bz-3.0
        if near:   # the door: an opening with the light of the cabin, a step, a bar to hold
            s.box((xs+.035,1.42,zd),(.03,1.86,.86),(.42,.25,.10),GLOW,tr=1.0); [s.box((xs+.03,1.42,zd+q*.45),(.05,1.94,.06),hexc("d8c79c")*.8,PLAIN,tr=.3) for q in(-1,1)]; s.box((xs+.03,2.38,zd),(.05,.07,.96),hexc("d8c79c")*.8,PLAIN,tr=.3); s.box((xs+.21,.42,zd),(.50,.05,.84),hexc("77756e"),TIN); [s.box((xs+.09,y,zd+.44),(.09,.03,.03),hexc('b8b2a0'),PLAIN,tr=.4) for y in(.98,1.66)]; s.tube([(xs+.13,.95,zd+.44),(xs+.13,1.69,zd+.44)],.016,hexc('c9c4b4'),PLAIN,8,1,.4)
        if near: ms.append(s.done())
        L=[Lamp("sun",(-.5,.7,.3),(0,0,-3),(.13,.18,.28),size=26,haze=.6,blur=2.5),Lamp("spot",(x0,1.0,bz+.10),(x0+.27,.25,bz+11),(6.0,.50,.26),cone=70,soft=.8,haze=.42,blur=3,reach=26)]
        L+=[Lamp("spot",(xs-.3,1.9,zd),(xs+2.4,.4,zd+1.0),(5.2,3.3,1.5),cone=52,soft=.9,haze=.30,blur=4,reach=9)] if near else [Lamp("spot",(x0,1.0,bz-9.6),(x0,.45,-46),(420,340,225),cone=34,soft=.9,haze=2.2,blur=3,reach=60)]
        return replace(p,meshes=ms,lamps=L,sheets=[],exposure=2.2)
    return place("road"+str(near),f)
BUSL=Light(key=(-.80,.25,.40),key_c=(1.02,.76,.48),amb=(.20,.25,.36),rim=(.75,.45),rim_c=(.42,.56,.90),rim_k=.9); HELL=Light(key=(-.35,.45,.55),key_c=(.95,.72,.46),amb=(.27,.27,.33),rim=(-.75,.4),rim_c=(1.0,.76,.44),rim_k=1.1)
HP,SP=(.93,.440,-2.46),(2.02,-.02,-2.52)
def road5(e,at,sl,hl,fov=42,sf=128,hf=52,hn=(.30,1.12,75),fo=3.0,px=2500,sn=None):
    p=ROAD(); h=stand("helper",HP,e,hf,hl,HELL,near=hn,px=px-300,glow=.88); s=stand("sajib",SP,e,sf,sl,BUSL,near=sn,px=px,glow=.80); return replace(p,sheets=[h,s],eye=e,at=at,fov=fov,focus=fo)
def r27(): return road5((2.75,1.28,1.55),(1.22,1.14,-2.4),P_(mouth="flat",brow=.2,gaze=(-.6,.25)),P_(mouth="e",brow=.5,gaze=(.55,-.25)),fo=4.0)
def r28(): return road5((2.75,1.40,.20),(1.58,1.20,-2.45),P_(mouth="e",brow=.45,lids=.16,gaze=(-.55,.25)),P_(mouth="flat",brow=.4,gaze=(.55,-.25)),fov=41,fo=2.45,px=3000)
def r29(): return road5((2.05,1.55,.10),(1.10,1.38,-2.4),P_(mouth="flat",brow=.1,gaze=(-.5,.25)),P_(mouth="o",brow=.75,eyes="wide",lift=.2,gaze=(.45,-.15)),fov=43,hn=(.36,1.22,80),fo=2.7,px=2900)
def r30(): return road5((2.75,1.42,-.05),(1.66,1.30,-2.5),P_(mouth="grin",brow=.1,lids=.10,gaze=(-.45,.25)),P_(mouth="flat",brow=.55,gaze=(.55,-.25)),fov=39,sf=118,fo=2.1,px=3200,sn=(-.30,1.02,115))
def beam(at,S,e,ang,depth=.15,cone=14,k=1.0,haze=2.1,spill=1.0,far=7.0,reach=40):
    """The torch in the near hand: its beam, and the light it leaves on grass and hand."""
    d=np.array([e[0]-at[0],0,e[2]-at[2]]); d/=np.linalg.norm(d); r=np.array([d[2],0,-d[0]]); a=radians(ang); w=r*cos(a)+np.array([0,sin(a),0])+d*depth; w/=np.linalg.norm(w); h=np.array(at)+r*(S.wrn[0]+cos(a)*.17)+np.array([0,S.wrn[1]+sin(a)*.17,0])+d*.02
    return [Lamp("spot",tuple(h),tuple(h+w*far),tuple(k*q for q in(52,40,23)),cone=cone,soft=.9,haze=haze,blur=1.5,reach=reach),Lamp("spot",tuple(h+[0,.03,.03]),tuple(h+r*(.9*np.sign(cos(a)))-np.array([0,h[1],0])+d*.7),tuple(spill*q for q in(1.5,1.12,.64)),cone=62,soft=1.0,haze=.10,blur=3,reach=9)]
MOON=Lamp("sun",(-.55,.62,-.62),(0,0,-3),(.060,.088,.150),size=26,haze=.55,blur=2.2)
def torch_hand(name,at,e,face,look,ang,near,px=2600,glow=.72,light=None,far=None,**k):
    s=stand(name,at,e,face,replace(look,prop="torch"),light or _T,near=(*near,ang),far=far,px=px,glow=glow,**k); return s,SEEN[-1][1]
def r31():
    p=ROAD(False); e=(1.35,1.22,3.55); a=(1.52,.03,.35); s,S=torch_hand("sajib",a,e,38,P_(mouth="flat",brow=.35,lids=.1,gaze=(.5,-.2)),-14,(.40,.88),glow=.78); L=[p.lamps[0],p.lamps[1],*beam(a,S,e,-14,.10,13,.8)]
    return replace(p,lamps=L,sheets=[s],eye=e,at=(1.22,1.02,-1.2),fov=43,focus=3.2,fog=.075)
# ==== 6. father's voice ===============================================================================================
NF=lambda:place("nfield",lambda:replace(field(q_()),sheets=[],fog=.135,fog_top=2.8,fog_sky=.017,exposure=2.5))
field(.1,False); A6=(-.42,max(y_(field.ground,-.42+d,-1.5) for d in(-.08,0,.08))-.012,-1.5)
def night6(e,at,look,ang=-8,near=(.44,.92),fov=40,fo=3.2,name="sajib",face=34,px=2700,glow=.74,fog=.135,cone=13,k=1.0,haze=2.0,extra=(),far=None,xl=(),reach=40,a=A6,**kw):
    p=NF(); s,S=torch_hand(name,a,e,face,look,ang,near,px,glow,far=far,**kw); return replace(p,lamps=[MOON,*beam(a,S,e,ang,.12,cone,k,haze,reach=reach),*xl],sheets=[*extra,s],eye=e,at=at,fov=fov,focus=fo,fog=fog)
def r32(): return night6((.10,1.34,1.95),(.16,1.02,-1.5),P_(mouth="flat",brow=.75,lift=.2,gaze=(.75,-.15)),2,(.52,1.02),fov=41,fog=.42,cone=20,k=0,haze=0,face=22,xl=[Lamp("spot",(A6[0]+.70,A6[1]+1.03,A6[2]+.05),(A6[0]+1.4,A6[1]+1.05,A6[2]+.4),(1.0,.76,.44),cone=80,soft=1,haze=1.5,blur=3,reach=5)])
def r33(): return night6((-.10,1.36,1.55),(-.10,1.12,-1.5),P_(mouth="o",brow=.85,lift=.6,eyes="wide",gaze=(.80,.05)),-22,(.38,.84),fov=40,fo=3.05,face=40,extra=[puff((A6[0]+.52,A6[1]+1.16,A6[2]+.06),.30,.26,2)])
def r34(): return night6((-.22,1.46,.62),(-.10,1.34,-1.5),P_(mouth="grin",brow=.75,lift=.3,lids=.14,gaze=(.70,.10)),-34,(.34,.78),fov=38,fo=2.12,face=44,px=3600,glow=.80)
def orb(at,r=.9,k=9.0):
    n=300; y,x=np.mgrid[-1:1:n*1j,-1:1:n*1j]; d=np.hypot(x,y*1.02); a=np.exp(-(d/.10)**2)*1.0+np.exp(-(d/.34)**2)*.26; a=np.clip(a*np.clip(1.2-d*1.2,0,1),0,1); return Sheet((np.dstack([a,a*.70,a*.26,a*.55])*255).astype("u1"),(at[0],at[1]-r/2,at[2]),r,0,k)
def r35():
    p=NF(); e=(.75,1.10,2.75); a=(-.55,y_(field.ground,-.55,-1.45)-.012,-1.45); S,_=M.play("run_fast",upright=.6,view=22); S=M.reach(B.plumb(S,.6)[8],(.47,1.02,-6),(.45,1.12,20)); s=person("sajib",S,P_(mouth="shout",brow=.55,lift=.4,eyes="wide",gaze=(.6,.05),prop="torch"),a,2600,_T,.78); o=(3.1,1.35,-5.2)
    return replace(p,lamps=[MOON,*beam(a,S,e,-9,.05,12,.8,1.6),Lamp("spot",o,(2.4,0,-4.0),(3.4,2.0,.75),cone=80,soft=1,haze=.9,blur=3,reach=8)],sheets=[orb(o,.75),s],eye=e,at=(.62,1.04,-1.8),fov=44,focus=4.3)
def r36(): return night6((.42,1.24,2.35),(.30,1.02,-1.5),P_(mouth="flat",brow=.95,lift=.2,gaze=(.85,.05)),-42,(.30,.80),fov=43,fo=3.95,face=30,far=(.56,1.08,8),fog=.17,k=.8)
def r37(): return night6((-.26,1.46,.45),(-.27,1.34,-1.5),P_(mouth="flat",brow=.95,lids=.06,eyes="wide",lift=.05,gaze=(-.85,.05)),-50,(.26,.72),fov=37,fo=1.95,face=66,px=3700,glow=.72)
# ==== 7. the footprints ===============================================================================================
def shoe(u,v,s):
    a=((u-.045)/.075)**2+((v-s*.004)/.040)**2; b=((u+.062)/.040)**2+(v/.031)**2; w=(np.abs(v)<.026)&(np.abs(u)<.055); return np.minimum(np.minimum(a,b),np.where(w,.55,9))
def bare(u,v,s):
    d=np.minimum(((u-.024)/.042)**2+((v+s*.003)/.041)**2,((u+.062)/.036)**2+(v/.030)**2); d=np.minimum(d,((u+.020)/.066)**2+((v+s*.009)/.026)**2)
    for i,(x,y,r) in enumerate(((.082,.024,.0165),(.087,.004,.0125),(.081,-.012,.0115),(.071,-.026,.0110),(.059,-.038,.0105))): d=np.minimum(d,((u-x)/r)**2+((v-s*y*-1)/r)**2)
    return d
def trail(P,kind,step=.30,wide=.075,off=0):
    """Left and right in turn along a line of points: (x, z, heading, kind, side)."""
    P=np.array(P,float); L=np.concatenate([[0],np.cumsum(np.hypot(*np.diff(P,axis=0).T))]); o=[]
    for i,l in enumerate(np.arange(off*step,L[-1],step)): x,z=np.interp(l,L,P[:,0]),np.interp(l,L,P[:,1]); x2,z2=np.interp(min(l+.05,L[-1]),L,P[:,0]),np.interp(min(l+.05,L[-1]),L,P[:,1]); x1,z1=np.interp(max(l-.05,0),L,P[:,0]),np.interp(max(l-.05,0),L,P[:,1]); h=np.arctan2(z2-z1,x2-x1); s=1 if i%2 else -1; o.append((x-sin(h)*wide*s,z+cos(h)*wide*s,h,kind,s))
    return o
def mud(prints,centre=(0,0),near=1.5,seed=21,grass=.5,n=None):
    H=Hills(seed)
    def cut(x,z):
        d=np.zeros(np.shape(x)); 
        for px,pz,h,kind,s in prints:
            k=np.hypot(x-px,z-pz)<.19
            if not k.any(): continue
            X,Z=(x-px)[k],(z-pz)[k]; u,v=X*cos(h)+Z*sin(h),-X*sin(h)+Z*cos(h); q=np.sqrt((shoe if kind=="shoe" else bare)(u*.93,v*.93,s)); inn=np.clip((1.05-q)/.30,0,1); rim=np.exp(-((q-1.28)/.20)**2); d[k]=np.minimum(d[k],0)*0+np.where(inn>0,-inn*(.030+.004*np.sin(u*260)*(kind=="shoe")),rim*.011)+d[k]*(inn<=0)
        return d
    height=lambda x,z:(H(x,z,.010)-.5)*.05+(H(x,z,.05,1)-.5)*.020+(H(x,z,.22,2)-.5)*.007+cut(x,z)
    def mask(x,z,y): c=cut(x,z); return np.clip(.10+grass*(H(x,z,.05,1)-.42),0,.5)*(c>-.003),np.clip(.42+.5*(H(x,z,.02)-.5)+22*np.clip(-c,0,.03),0,.95),np.clip(-c*30,0,.8)
    mud.ground=height; dk=Soup(); gu,gv=np.meshgrid(np.linspace(-.17,.17,86),np.linspace(-.075,.075,40)); idx=np.arange(gu.size).reshape(gu.shape); tri=np.concatenate([np.stack([idx[:-1,:-1],idx[1:,:-1],idx[:-1,1:]],-1).reshape(-1,3),np.stack([idx[:-1,1:],idx[1:,:-1],idx[1:,1:]],-1).reshape(-1,3)])
    for px,pz,h,kind,s_ in prints:
        q=np.sqrt((shoe if kind=='shoe' else bare)(gu*.93,gv*.93,s_)).ravel(); X=px+gu*cos(h)-gv*sin(h); Z=pz+gu*sin(h)+gv*cos(h); Y=height(X,Z)+.009; tt=tri[(q[tri]<.97).all(1)]
        if len(tt): sole=np.where((np.sin(gu.ravel()*190)>.35)&(kind=='shoe'),1.9,1.0)[:,None]; dk.add(np.stack([X,Y,Z],-1).reshape(-1,3),(0,1,0),np.stack([gu,gv],-1).reshape(-1,2),np.array([.020,.014,.009])*sole,TIN if False else CLAY,1.0,0,tt)
    ms=[terrain(height,mask,centre,near,60,n or int(1500*min(1,.45+.5*q_())))]; r=np.random.default_rng(8); far=lambda x,z:np.all([np.hypot(x-p[0],z-p[1])>.17 for p in prints],0)
    x,z,ys,t,r=scatter(2600,5,(-5,5,-7,3.2),lambda x,z,r:far(x,z)&(r.random(len(x))<np.clip(H(x,z,.06,1)*2.2-.62,.03,1)),(.35,.9)); ms+=split(rows(x,height(x,z),z,ys,t,r.normal(0,.12,(len(x),2))),TF(green=("56612f","6f7840","858450","474f2a","9a8e58")),3,(centre[0],0,centre[1]+1))
    gx,gz=np.meshgrid(np.arange(-7,7,.22),np.arange(-9,-1.6,.20)); x=gx.ravel()+r.normal(0,.03,gx.size); z=gz.ravel()+r.normal(0,.03,gx.size); k=far(x,z)&(r.random(len(x))>.12); x,z=x[k],z[k]; n_=len(x); ms+=split(rows(x,height(x,z),z,np.stack([r.uniform(0,6.3,n_),r.uniform(.75,1.2,n_)],1),np.clip(1+r.normal(0,.13,(n_,1))+r.normal(0,.03,(n_,3)),.5,1.5),r.normal(0,.11,(n_,2))),CL(),4,(centre[0],0,centre[1]+2))
    mud.dark=dk.done(); return ms+[mud.dark]+far_trees(4,40,(30,50),(-1.0,1.0),tone=.5)
def NIGHTP(ms,**k): return Place(ms,[MOON],[],(0,1,3),(0,0,0),40,dark_sky(),.9,0,1.0,**{**dict(fog=.12,fog_top=2.6,fog_floor=0,fog_color=(.42,.58,.86),fog_sky=.016,water=None,wet=.75,focus=3,blur=.35,exposure=2.5,grade=dict(NIGHTFILM)),**k})
def pg(x,z): return float(mud.ground(np.array([x]),np.array([z]))[0])
def r38():
    P=trail([(-.45,-1.05),(.6,-.75),(1.9,-.25),(3.2,.5)],"shoe",off=1.5); p=place("mud1",lambda:NIGHTP(mud(P,(.9,-.5),1.9))); a=(-.72,pg(-.72,-1.15)-.01,-1.15); e=(.55,1.42,2.35); s,S=torch_hand("sajib",a,e,30,P_(mouth="shout",brow=.7,eyes="wide",gaze=(.75,-.05)),-36,(.42,.86),px=2700,glow=.76); return replace(p,lamps=[MOON,*beam(a,S,e,-33,.38,20,.35,1.1,far=2.0,reach=9)],sheets=[s],eye=e,at=(.42,.78,-.9),fov=45,focus=3.6)
def r39():
    A=trail([(-1.9,.30),(-.2,.02),(1.1,-.20),(2.3,-.42)],"shoe",off=0); Bb=trail([(.15,.62),(.45,.36),(1.1,.22),(2.3,.02)],"shoe",off=.5); p=place("mud2",lambda:NIGHTP(mud(A+Bb,(.3,.1),1.6))); e=(.30,1.75,1.45); L=[MOON,Lamp("spot",(-1.15,1.15,.75),(.55,0,.05),(17,13,7.6),cone=34,soft=.8,haze=.16,blur=2,reach=9),Lamp("spot",(.2,2.2,1.6),(.3,0,0),(.10,.14,.24),cone=60,soft=1,haze=0,blur=4,reach=8)]
    return replace(p,lamps=L,eye=e,at=(.35,0,-.02),fov=44,focus=2.9,fog=.09)
def r40():
    fx=.21; A=trail([(-1.6,.13),(2.4,.13)],"shoe",off=.5); A=[q for q in A if not -.20<q[0]<.36]; p=place("mud3",lambda:NIGHTP(mud(A+[(fx,.165,0,"shoe",1),(.74,-.27,.95,"bare",1)],(.35,.0),1.25))); a=(.03,pg(.0,.16)-.012,.18); e=(.52,1.12,1.42)
    S=up(12,near=(.40,.74,-72)); S=replace(S,kneen=(.145,.40),ankn=(.150,.085),tiltn=.42,kneef=(-.03,.39),ankf=(-.09,.055)); s=person("sajib_wet",S,P_(prop="torch"),a,3000,_T,.80); h=(a[0]+.47,a[1]+.60,a[2]+.06)
    return replace(p,lamps=[MOON,Lamp("spot",h,(.46,0,-.02),(5.2,4.0,2.35),cone=45,soft=.55,haze=.10,blur=2,reach=7),Lamp("spot",(.3,1.3,1.4),(.2,.2,0),(.34,.27,.18),cone=50,soft=1,haze=0,blur=4,reach=6)],sheets=[s],eye=e,at=(.45,.09,-.03),fov=36,focus=1.6,fog=.09)
# ==== 8. grandmother ==================================================================================================
YN=lambda:place("ynight",lambda:yard(q_()))
FR_=lambda k,d=1.0:Light(key=(k,-.42,.55),key_c=(1.12*d,.80*d,.50*d),amb=(.30,.27,.29),rim=(k*1.3,-.05),rim_c=(1.0,.62,.30),rim_k=.8)
def night8(e,at,fov,dl,kl,dn=(.30,.56,20),kn=(-.30,.50,-10),fo=3.5,px=2300):
    p=YN(); d=seated("dadi",(-1.03,-.115,.42),e,48,dl,FR_(.75),near=dn,far=(.30,.44,-20),px=px,glow=.80); k=seated("kid",(.98,-.14,.52),e,134,kl,FR_(-.75),near=kn,far=(-.34,.52,0),px=px,glow=.80); return replace(p,sheets=[p.sheets[2],d,k],eye=e,at=at,fov=fov,focus=fo)
def r41(): return night8((.10,.98,3.75),(.02,.74,-.2),42,P_(mouth="smile",lids=.15,gaze=(.6,-.1)),P_(mouth="o",eyes="wide",lift=.4,gaze=(-.55,.15)))
def r42(): return night8((-.42,1.02,2.55),(-.58,.80,-.1),42,P_(mouth="o",brow=.35,lids=.10,gaze=(.55,-.05)),P_(mouth="flat",eyes="wide",lift=.4,gaze=(-.55,.15)),dn=(.42,.86,55),fo=2.3,px=3000)
def r43(): return night8((.62,.92,2.35),(.66,.66,-.1),41,P_(mouth="flat",lids=.15,gaze=(.6,-.1)),P_(mouth="e",brow=.95,eyes="wide",lift=.2,gaze=(-.5,.2)),kn=(-.26,.46,-10),fo=1.9,px=3000)
def r44(): return night8((-.80,1.04,2.15),(-.72,.84,.0),41,P_(mouth="e",brow=.1,lids=.24,gaze=(.45,.0)),P_(mouth="flat",eyes="wide",lift=.4,gaze=(-.55,.15)),dn=(.36,.92,84),fo=1.85,px=3400)
COLD=Light(key=(-.45,.45,.45),key_c=(.40,.47,.62),amb=(.185,.215,.295),rim=(.85,.40),rim_c=(.45,.62,1.0),rim_k=1.1)
def r45():
    p=NF(); e=(-.30,1.44,.80); s=stand("sajib",A6,e,58,P_(mouth="flat",brow=1.0,eyes="wide",lift=.25,gaze=(.0,.0)),COLD,near=(.17,.98,120),px=3500,glow=1.0); return replace(p,lamps=[replace(MOON,color=(.10,.145,.25))],sheets=[s],eye=e,at=(-.12,1.28,-1.5),fov=40,focus=2.3,fog=.16)
# ==== 9. the edge of the beel =========================================================================================
def SCF():
    def f(): p=scare(q_()); return replace(p,sheets=[],fog=.13,exposure=2.5,fog_top=2.8,fog_sky=.016)
    return place("scf",f)
def r46():
    p=SCF(); e=(.10,1.22,2.45); st=Stage(FPX[0]); a,b=parts("sajib_wet",up(38,near=(.44,.92,12),far=(.42,.78,0)),P_(eyes="shut",mouth="smile",brow=.95),st.fp,_T); sc=scarecrow(st.fp,_T,-.03,"2f66ad").astype(np.float32); h=sc.shape[0]; y=(TALL-FOOT-np.arange(h)*TALL/h); sc[...,:3]*=np.clip((1.30-y)/.16,.035,1)[:,None,None]; sc[...,:3]+=(sc[...,3:]*(1-np.clip((1.30-y)/.16,0,1))[:,None,None])*np.array([.050,.072,.125]); st.lay(sc,at=(.31,-.06)); st.lay(a,at=(-.09,0)); st.lay(b,at=(-.09,0)); g=(0,.0,-.1)
    return replace(p,lamps=[MOON,Lamp("spot",(-.4,.75,1.1),(.35,.55,-.1),(4.6,3.5,2.0),cone=30,soft=1,haze=.35,blur=2,reach=9),Lamp("spot",(.2,.9,.6),(.4,0,-.2),(1.2,.9,.5),cone=60,soft=1,haze=.1,blur=3,reach=6)],sheets=[st.sheet(g,.86)],eye=e,at=(.16,1.02,-.1),fov=41,focus=2.5)
def r47():
    p=SCF(); e=(.05,1.02,3.35); a=(-1.02,y_(scare.ground,-1.02,0)-.01,.0); s,S=torch_hand("sajib_wet",a,e,34,P_(mouth="teeth",brow=.95,eyes="wide",lift=.6,gaze=(.75,.35)),20,(.42,1.00),px=2500,glow=.80,far=(.38,.70,20)); g=(1.02,y_(scare.ground,1.02,-.25),-.25); sc=Sheet(scarecrow(1900,Light(key=(-.85,-.10,.45),key_c=(1.10,.88,.60),amb=(.14,.18,.27),rim=(-.85,.3),rim_c=(1.0,.80,.5),rim_k=.7),-.04,"2f66ad"),g,TALL,FOOT,.82)
    q=Pen(900); rr=np.random.default_rng(2); d=np.array([e[0]-a[0],0,e[2]-a[2]]); d/=np.linalg.norm(d); r_=np.array([d[2],0,-d[0]]); hx,hy=S.wrf[0]+S.hdf[0]*.05,S.wrf[1]+S.hdf[1]*.05
    for _ in range(26): t=rr.uniform(-.9,3.9); l=rr.uniform(.10,.20); x,y=.0+rr.normal(0,.012),1.0+rr.normal(0,.012); q.k.move_to(x-.05*cos(t),y-.05*sin(t)); q.k.line_to(x+l*cos(t),y+l*sin(t)-.03); q.ink(.013); q.k.move_to(x-.05*cos(t),y-.05*sin(t)); q.k.line_to(x+l*cos(t),y+l*sin(t)-.03); q.ink(.006,("d9b45a","c49a42","ecd08a")[rr.integers(3)])
    straw=Sheet(compose([(q,.02,1)],900,_T),tuple(np.array(a)+r_*hx+np.array([0,hy-1.0,0])+d*.03),TALL,FOOT,.85)
    return replace(p,lamps=[MOON,*beam(a,S,e,11,-.05,12.5,.42,1.7)],sheets=[sc,s,straw],eye=e,at=(.02,.98,-.2),fov=44,focus=3.4)
def BN(): return NB()
def boatshawl(look,px,x=None): return Sheet(huddle("sajib",look,px,LOW,1.0),(AT[0],nightbeel.y-.012,AT[1]),TALL,FOOT,.92)
BAGN=lambda:Sheet(bagpic(700,COLD),(AT[0]-.62,nightbeel.y-.02,AT[1]+.02),TALL*.80,FOOT*.80,.55)
def nobt(p): return replace(p,meshes=p.meshes[:-1])
def r48():
    p=nobt(NB()); y=nightbeel.y; a=(-3.35,-.075,.10); e=(-2.75,1.62,3.35); s,S=torch_hand("sajib_wet",a,e,40,P_(mouth="o",brow=1.0,eyes="wide",lift=.5,gaze=(.40,-.80)),-52,(.33,.84),px=2600,glow=.78)
    return replace(p,lamps=[p.lamps[0],*beam(a,S,e,-52,-.10,19,.45,1.3,far=3.5,reach=14)],sheets=[s],water=0.0,eye=e,at=(-2.45,.50,-.55),fov=45,focus=3.4,fog=.085,exposure=2.7,sky=dark_sky((.075,.105,.165),(.012,.018,.032)))
def r49():
    p=NB(); y=nightbeel.y; h=boatshawl(P_(turn=.10,eyes="wide",brow=1.0,lift=.2,lids=.08,mouth="o"),2700); return replace(p,sheets=[BAGN(),h],eye=(AT[0]-1.05,y+1.02,AT[1]+2.55),at=(AT[0]-.12,y+.64,AT[1]-.2),fov=39,focus=2.7)
DARK=Light(key=(0,0,1),key_c=(.012,.016,.026),amb=(.010,.014,.024),rim=(-.8,.5),rim_c=(.25,.34,.52),rim_k=.40)
def shadow_man(at,e,px=2300,clip="tired",i=30,glow=1.0):
    """Only a shape in the fog. The one thing with a colour is what hangs from his hand."""
    S,_=M.play(clip,upright=.75,view=26); S=M.reach(B.plumb(S,.6)[i],(.10,.62,-80)); im=draw_skel("baba_fog",replace(S,turn=.55,nod=0),P_(eyes="shut",mouth="flat",prop="gamcha"),px,DARK).astype(np.float32); hi=draw_skel("baba_fog",replace(S,turn=.55,nod=0),P_(eyes="shut",mouth="flat",prop="gamcha"),px,Light(key=(-.3,.3,.7),key_c=(.62,.58,.60),amb=(.34,.33,.36),rim_k=0)).astype(np.float32); no=draw_skel("baba_fog",replace(S,turn=.55,nod=0),P_(eyes="shut",mouth="flat"),px,Light(key=(-.3,.3,.7),key_c=(.62,.58,.60),amb=(.34,.33,.36),rim_k=0)).astype(np.float32); h,w=im.shape[:2]; Y=TALL-FOOT-np.arange(h)*TALL/h; k=(np.abs(hi-no).max(-1)>14).astype(np.float32)*(Y<.62)[:,None]; k=cv2.GaussianBlur(k,(0,0),1.5)[...,None]; im=im*(1-k)+hi*k
    a=im[...,3:]/255; im[...,:3]=im[...,:3]*(1-.55*(1-k))+a*np.array([3.0,4.4,7.5])*(1-k); return Sheet(im.clip(0,255).astype("u1"),tuple(at),TALL,FOOT,glow)
def r50():
    p=NB(); y=nightbeel.y; h=boatshawl(P_(turn=-.10,eyes="wide",brow=1.0,lift=.45,mouth="flat",gaze=(-.95,.05)),1500); g=nightbeel.y+.10; a=(AT[0]-1.35,y+.07,AT[1]+1.05); e=(AT[0]-.15,y+1.18,AT[1]+4.7)
    return replace(p,sheets=[h,shadow_man(a,e)],eye=e,at=(AT[0]-.55,y+.80,AT[1]-.6),fov=41,focus=4.4,fog=.16,fog_sky=.022)
def r51():
    p=NB(); y=nightbeel.y; h=boatshawl(P_(turn=.10,eyes="wide",brow=1.0,lift=.25,lids=.22,mouth="sad",tear=1.0,gaze=(.0,.05)),4400); return replace(p,sheets=[h],eye=(AT[0]+.18,y+.98,AT[1]+1.45),at=(AT[0]+.03,y+.88,AT[1]-.2),fov=36,focus=1.45)
# ==== 10. dawn ========================================================================================================
BLUE=Light(key=(-.4,.55,.5),key_c=(.42,.52,.70),amb=(.30,.36,.47),rim=(-.8,.45),rim_c=(.75,.84,1.0),rim_k=.9); ASH=Light(key=(-.45,.55,.5),key_c=(.66,.66,.68),amb=(.42,.45,.50),rim=(-.8,.45),rim_c=(1.0,.90,.80),rim_k=.9)
def dawnbeel(k):
    """The same place as the night: first blue, then ash and a little rose."""
    def f():
        p=beel(q_(),BOAT,(-.13,.20),((AT[0],AT[1],.50),(3.3,1.9,.85),(5.35,1.75,.85))); nightbeel.y=float(beel.ground(np.array(AT[0]),np.array(AT[1]))); sky=grey((.10,.17,.32),(.30,.40,.56)) if k==0 else grey((.32,.40,.54),(.86,.72,.62)); return replace(p,sheets=[],lamps=[Lamp("sun",(-.55,.55,-.45),(1,0,1),(.55,.72,1.0) if k==0 else (1.05,.92,.80),size=22,haze=.45,blur=6)],sky=sky,sky_gain=.95,sky_turn=0,ambient=.85,fog=.085 if k==0 else .060,fog_top=2.0,fog_color=(.50,.62,.82) if k==0 else (.78,.76,.78),fog_sky=.42 if k==0 else .60,wet=.6,exposure=1.05 if k==0 else .95,grade=dict(shadow=(-.004,.0,.016),light=(.004,.002,.0),sat=.98,contrast=1.12,bloom=.35,edge=.32,grain=.004))
    return place("dawn%d"%k,f)
G10=lambda x,z:(x,float(beel.ground(np.array(x),np.array(z)))-.012,z); MAN=(3.30,1.90)
def lying(at,light,px,glow=.95):
    st=Stage(px); S=up(66,near=(.34,.60,-38)); st.lay(draw_skel("baba_fog",S,P_(eyes="shut",mouth="flat",prop="gfist"),st.fp,tilt(light,88)),88,(0,0),(.62,.215)); return [Sheet(footshadow(a=.8),(at[0]+.05,at[1]-.10,at[2]+.02),.34,0,1),st.sheet(at,glow)]
def r52():
    p=dawnbeel(0); e=(-.75,1.30,3.75); y=nightbeel.y; h=Sheet(huddle("sajib",P_(turn=.35,eyes="wide",brow=.9,lift=.4,mouth="o",gaze=(.9,-.1)),1700,BLUE,0.0),(AT[0],y-.012,AT[1]),TALL,FOOT,1.0); return replace(p,sheets=[h,*lying(G10(5.05,1.75),BLUE,1300)],eye=e,at=(2.05,.58,1.2),fov=43,focus=3.4,fog=.10)
def r53():
    p=dawnbeel(0); e=(3.05,1.22,5.0); a=G10(1.75,1.75); S,_=M.play("run_fast",upright=.6,view=24); S=M.reach(B.plumb(S,.6)[8],(.48,1.00,0),(.44,1.06,12)); s=person("sajib_cape",S,P_(mouth="shout",brow=1.0,eyes="wide",lift=.3,gaze=(.6,-.35)),a,2500,BLUE,1.0); return replace(p,sheets=[s,*lying(G10(MAN[0]+.15,MAN[1]+.1),BLUE,1700)],eye=e,at=(2.75,.72,1.6),fov=43,focus=3.4)
def lap(sl,bl,light,px,sn=(.44,.30,-15),nod=-.35,rot=70,bat=(.665,.345),gfist=False,sface=50):
    """Father's head on the arm of his son, his body on the ground, the shawl round him."""
    st=Stage(px); K=kneel(sface,near=sn,far=(.40,.34,0),nod=nod); st.lay(draw_skel("sajib_bare",K,sl,st.fp,light),at=(-.30,0)); st.lay(draw_skel("baba_lap",up(68),bl,st.fp,tilt(light,rot)),rot,(0,1.15),(bat[0]-.30,bat[1])); return st
def lap_at(st,glow=1.0,x=2.75,z=2.0): a=G10(x,z); return [Sheet(footshadow(a=.8),(a[0]+.35,a[1]-.12,a[2]+.01),.36,0,1),st.sheet(a,glow)]
def r54():
    p=dawnbeel(0); e=(3.0,1.18,4.75); st=lap(P_(mouth="shout",brow=1.0,tear=1.0,lids=.18,gaze=(.45,-.6)),P_(lids=.55,brow=.6,mouth="flat",gaze=(.3,.6)),BLUE,2300); return replace(p,sheets=lap_at(st),eye=e,at=(2.95,.64,1.9),fov=42,focus=2.8)
def r55():
    p=dawnbeel(1); e=(3.02,1.04,4.25); st=lap(P_(mouth="flat",brow=.9,tear=1.0,lids=.10,gaze=(.45,-.6)),P_(lids=.14,brow=.55,mouth="o",gaze=(.45,.65)),ASH,2600); return replace(p,sheets=lap_at(st),eye=e,at=(2.90,.78,1.9),fov=40,focus=2.0)
def r56():
    p=dawnbeel(1); e=(2.80,1.12,4.05); st=lap(P_(mouth="flat",brow=.85,eyes="wide",lift=.75,tear=.6,lids=0,gaze=(.0,.0)),P_(lids=.18,brow=.75,mouth="e",gaze=(.45,.65)),ASH,2800,nod=0); return replace(p,sheets=lap_at(st),eye=e,at=(2.80,.83,1.9),fov=39,focus=1.8)
# ==== 11. what father heard ===========================================================================================
def hut():
    """Inside the house: clay walls, a low bed, a lantern on a stool, the closed door."""
    s=Soup(); W=hexc("8d6a4c"); H=Hills(6); g=np.linspace; X,Y=np.meshgrid(g(-3.1,3.3,150),g(-.03,2.75,60)); clay(s,np.stack([X,Y,-1.5+.0*X],-1),np.stack([X,Y],-1),W,1)
    for x in(-3.0,3.2): Y,Z=np.meshgrid(g(0,2.7,30),g(-1.5,3.4,40),indexing="ij"); clay(s,np.stack([x+0*Y,Y,Z],-1),np.stack([Z,Y],-1),W*.9,2,flip=x<0)
    X,Z=np.meshgrid(g(-3,3.2,90),g(-1.5,3.6,70)); clay(s,np.stack([X,0*X,Z],-1),np.stack([X,Z],-1),hexc("866548"),3,.010)
    for i in range(5): s.box((1.42+i*.172,1.02,-1.455),(.164,1.98,.035),hexc(("5d4630","66503a","543f2b")[i%3]),WOOD)
    for y in(.45,1.62): s.box((1.76,y,-1.42),(.84,.09,.03),hexc("4f3b28"),WOOD)
    for x in(1.30,2.22): s.box((x,1.05,-1.44),(.075,2.05,.10),hexc("4b3725"),WOOD)
    s.box((1.76,2.08,-1.44),(1.02,.09,.10),hexc("4b3725"),WOOD); s.box((1.76,1.10,-1.395),(.46,.055,.035),hexc("6e5a40"),WOOD); s.tube([(2.02,1.02,-1.41),(2.02,1.02,-1.37),(2.02,.92,-1.37),(2.02,.92,-1.41)],.010,hexc("55524c"),TIN,7)
    s.box((-1.05,.31,-.80),(2.0,.06,1.05),hexc("6e4f35"),WOOD); [s.box((-1.05+a*.92,.15,-.80+b*.45),(.08,.30,.08),hexc("5a402c"),WOOD) for a in(-1,1) for b in(-1,1)]; s.box((-1.05,.352,-.80),(1.94,.022,1.0),hexc("b39a62"),STRAW); s.box((-1.72,.41,-.88),(.36,.10,.56),hexc("a8503f"),PLAIN,tr=.3); U,V=np.meshgrid(g(0,1,30),g(0,1,20)); s.grid(np.stack([-1.2+U*.85-.0*V,.375+.05*np.sin(U*8)*np.sin(V*pi)+.04,-1.22+V*.45],-1),np.stack([U,V],-1),np.where((np.sin(U*40)>.7)[...,None],hexc("c9b27a"),hexc("4f5f7a")),PLAIN,tr=.2,flip=True)
    x=.42; s.box((x,.30,-.62),(.34,.035,.34),hexc("73543a"),WOOD); [s.box((x+a*.13,.145,-.62+b*.13),(.035,.29,.035),hexc("5d4330"),WOOD) for a in(-1,1) for b in(-1,1)]
    lx=np.array([x,.32,-.62]); tin=hexc("6e6a62"); turned(s,lx,[(.075,0),(.078,.05),(.05,.065),(.045,.07)],tin,TIN,28); turned(s,lx,[(.040,.075),(.058,.12),(.055,.165),(.036,.205)],(3.4,2.0,.70),GLOW,28,tr=1.0); turned(s,lx,[(.045,.205),(.055,.215),(.04,.25),(.02,.275),(.001,.28)],tin,TIN,28); s.tube([lx+[-.075,.05,0],lx+[-.082,.16,0],lx+[-.05,.26,0],lx+[0,.36,0],lx+[.05,.26,0],lx+[.082,.16,0],lx+[.075,.05,0]],.005,tin,TIN,6)
    s.tube([(-2.9,1.95,-1.38),(-.2,1.90,-1.40)],.007,hexc("8a8272"),PLAIN,5); [s.grid(np.stack([x0+U*w,1.93-V*h,-1.37+.02*np.sin(U*18)*V],-1),np.stack([U,V],-1),hexc(c)[None,None]*(.8+.3*np.sin(U*18))[...,None],PLAIN,tr=.3,flip=True) for x0,w,h,c in((-2.3,.45,.60,"5f7f8f"),(-1.55,.42,.72,"b9b09a"))]
    for i in range(3): turned(s,(2.75,.0+.0,-.95+.0*i),[(.03,0),(.14,.02),(.205,.12),(.20,.20),(.12,.285),(.085,.315),(.115,.345),(.10,.35),(.075,.32)],hexc("a05c38"),CLAY,40,3,.006) if i==0 else turned(s,(2.75,.35+.21*(i-1),-.95),[(.03,0),(.11,.02),(.15,.09),(.14,.15),(.10,.19),(.12,.21),(.085,.19)],hexc("8a4c2e"),CLAY,36,i,.006)
    return [s.done()]
LAMPL=Light(key=(.85,-.25,.45),key_c=(1.12,.80,.48),amb=(.20,.18,.20),rim=(.9,.1),rim_c=(1.0,.68,.34),rim_k=.8)
def r57():
    f=lambda:Place(hut(),[Lamp("spot",(.42,.86,-.55),(.3,.85,-1.7),(3.6,2.1,.92),cone=86,soft=.6,haze=.06,blur=4.5,reach=9),Lamp("spot",(.42,.60,-.40),(.1,-.1,1.4),(2.6,1.45,.60),cone=84,soft=.7,haze=.05,blur=4,reach=8),Lamp("spot",(.34,.62,-.58),(-2.0,.7,-.5),(3.2,1.85,.80),cone=70,soft=.8,haze=0,blur=4,reach=7)],[],(0,1,3),(0,1,0),40,grey((.030,.024,.020),(.050,.038,.028)),1.0,0,1.5,.020,3,0,(.9,.62,.36),.03,None,.1,3,.5,1.7,dict(shadow=(.004,-.002,.010),light=(.02,.006,-.02),sat=.92,contrast=1.08,bloom=.6,edge=.44,grain=.005))
    p=place("hut",f); e=(.42,1.12,2.85); b=seated("baba",(-.42,.0,-.20),e,40,P_(mouth="flat",brow=.75,lift=.45,lids=.05,gaze=(.90,.15),prop="gfist"),LAMPL,near=(.30,.50,-25),far=(.28,.47,-20),px=2600,glow=.90); return replace(p,sheets=[b],eye=e,at=(.46,.92,-.9),fov=43,focus=3.2)
def YF():
    def f():
        p=yard(q_(),True,True); lx=(1.32,1.62,-.70); return replace(p,sheets=[],lamps=[Lamp("sun",(-.55,.60,.35),(0,0,-1),(.10,.145,.25),size=18,haze=.6,blur=3),Lamp("spot",lx,(1.5,.2,.5),(3.4,2.0,.85),cone=80,soft=.8,haze=.75,blur=3.5,reach=11),Lamp("spot",(1.32,1.60,-.95),(1.6,1.2,-1.7),(1.6,.95,.42),cone=78,soft=.8,haze=.1,blur=4,reach=6)],sky=dark_sky((.030,.044,.072)),sky_gain=.95,ambient=1.0,fog=.115,fog_top=3.4,fog_color=(.42,.58,.86),fog_sky=.018,wet=.45,exposure=2.2,grade=dict(NIGHTFILM))
    return place("yfog",f)
DOORL=Light(key=(-.80,.25,.50),key_c=(1.02,.74,.44),amb=(.20,.235,.34),rim=(.8,.35),rim_c=(.42,.58,.95),rim_k=.8)
def r58():
    p=YF(); e=(1.45,1.25,3.45); b=stand("baba_fog",(2.42,-.012,-.12),e,112,P_(mouth="o",brow=.95,eyes="wide",lift=.5,gaze=(-.55,.0),prop="gfist"),DOORL,near=(-.20,.70,250),far=(-.40,1.02,150),px=2400,glow=.86); return replace(p,sheets=[b],eye=e,at=(1.75,1.00,-.7),fov=43,focus=3.7)
def r59():
    p=CABIN(); s=seated("sajib",(-.12,.17,.44),(.72,1.32,2.75),46,P_(eyes="shut",mouth="flat",brow=.2),Light(key=(.35,.55,.5),key_c=(.70,.50,.28),amb=(.20,.23,.32),rim=(-.75,.45),rim_c=(.40,.52,.85),rim_k=1.1),near=(.24,.50,-30),far=(.30,.50,-30),px=2700,glow=.90); L=[Lamp("sun",(-.35,.42,-.80),(0,1,0),(.10,.14,.24),size=9,haze=.35,blur=5),Lamp("spot",(.35,2.05,1.15),(.05,0,.5),(1.15,.76,.36),cone=78,soft=1,haze=.0,blur=5,reach=7)]
    return replace(p,lamps=L,sheets=[s],sky=grey((.010,.016,.030),(.035,.050,.085)),sky_gain=.95,ambient=.8,eye=(.72,1.36,2.85),at=(.02,1.16,.2),fov=38,focus=2.4,fog=.06,fog_color=(.42,.52,.72),fog_sky=.05,exposure=1.5)
def r60():
    p=NF(); e=(.10,1.34,1.55); b=stand("baba_fog",A6,e,40,P_(mouth="o",brow=1.0,lids=.10,lift=.3,gaze=(.75,.05),prop="gamcha"),replace(COLD,key_c=(.42,.53,.78),amb=(.19,.25,.38)),near=(.20,.70,-70),far=(.50,1.05,10),px=2600,glow=1.0); return replace(p,lamps=[replace(MOON,color=(.13,.19,.32))],sheets=[b,puff((A6[0]+.52,A6[1]+1.12,A6[2]+.05),.26,.26,3)],eye=e,at=(-.02,1.00,-1.5),fov=41,focus=3.3,fog=.15)
def r61():
    """The same moment as picture 50, now with the camera close to the one who passes."""
    p=NB(); y=nightbeel.y; a=(AT[0]-1.35,y+.07,AT[1]+1.05); e=(AT[0]-.95,y+1.34,AT[1]+3.25); b=stand("baba_fog",a,e,46,P_(mouth="a",open=.6,brow=1.0,lids=.12,lift=.3,gaze=(.75,-.05),prop="gamcha"),replace(COLD,key=(.6,.1,.5),key_c=(.66,.58,.52),amb=(.20,.255,.38)),near=(.12,.64,-80),far=(.20,1.02,110),px=3000,glow=1.0); h=boatshawl(P_(turn=-.10,eyes="wide",brow=1.0,lift=.45,mouth="flat",gaze=(-.95,.05)),1300)
    return replace(p,sheets=[h,b,puff((a[0]+.46,a[1]+1.13,a[2]+.05),.22,.22,2)],eye=e,at=(AT[0]-.72,y+.98,AT[1]-.5),fov=42,focus=2.0,fog=.27,fog_sky=.022)
def r62():
    p=dawnbeel(1); e=(2.88,1.10,4.15); st=lap(P_(mouth="e",brow=1.0,tear=1.0,lids=.22,gaze=(.45,-.6)),P_(lids=.22,brow=.6,mouth="flat",gaze=(.45,.6)),ASH,2700); return replace(p,sheets=lap_at(st),eye=e,at=(2.86,.81,1.9),fov=40,focus=1.95)
def sit_two(bl,sl,light,px,hug=False):
    """Both on the ground, face to face; father has sat up."""
    st=Stage(px); F=kneel(122 if not hug else 114,near=(-.24,.50,120) if not hug else None,s=-1); K=kneel(52,near=(.40,.52,8) if hug else (.36,.40,0),far=(.40,.46,0)); d=.375 if hug else .46
    if hug: a,b=parts("sajib_bare",K,sl,st.fp,light); st.lay(a,at=(-d+.02,0)); st.lay(draw_skel("baba_lap",F,bl,st.fp,light),at=(d-.02,0)); st.lay(b,at=(-d+.02,0))
    else: st.lay(draw_skel("sajib_bare",K,sl,st.fp,light),at=(-d-.02,0)); st.lay(draw_skel("baba_fog",F,bl,st.fp,light),at=(d,0))
    return st
def r63():
    p=dawnbeel(1); e=(2.95,1.10,4.15); st=sit_two(P_(mouth="e",brow=.9,lids=.42,gaze=(-.25,-.8),prop="gfist"),P_(mouth="flat",brow=1.0,tear=1.0,lids=.12,gaze=(.6,-.1)),ASH,2700); return replace(p,sheets=lap_at(st),eye=e,at=(2.90,.85,1.9),fov=40,focus=2.2)
def r64():
    p=dawnbeel(1); e=(2.75,1.10,4.30); st=sit_two(P_(mouth="flat",brow=.8,eyes="shut",tear=.8),P_(mouth="sad",brow=1.0,eyes="shut",tear=1.0),ASH,2500,True); return replace(p,sheets=lap_at(st),eye=e,at=(2.75,.80,1.9),fov=40,focus=2.3)
# ==== 12. three trails ================================================================================================
MORN=Light(key=(-.60,.45,.58),key_c=(1.0,.86,.66),amb=(.48,.50,.54),rim=(-.75,.55),rim_c=(1.0,.86,.60),rim_k=.8)
ang=lambda a,b,n=140:np.radians(np.linspace(a,b,n))
MEET=(.05,-3.0)
def loop(cx,cz,rx,rz,a0,a1,wob,seed,n=260):
    t=ang(a0,a1,n); r=np.random.default_rng(seed); w=1+wob*np.sin(t*2.3+seed)+wob*.5*np.sin(t*5.1+2*seed); return np.stack([cx+rx*w*np.cos(t),cz+rz*w*np.sin(t)],1)
def tie(P,q):
    """Leads the end of a trail to the place where it stops."""
    P=P.copy(); k=np.linspace(0,1,70)[:,None]; k=k*k*(3-2*k); P[-70:]=P[-70:]*(1-k)+np.array(q)*k; return P
TR1=tie(loop(-6.1,-9.0,4.7,4.8,40,400,.045,1),(MEET[0]-.22,MEET[1])); TR2=tie(loop(7.2,-9.2,4.5,4.6,200,-150,.05,2),(MEET[0]+.22,MEET[1])); TR3=np.stack([1.15+.45*np.sin(np.linspace(0,7.5,260)),np.linspace(-19.5,MEET[1]+.05,260)],1); k_=np.clip(np.linspace(0,1.45,130),0,1)[:,None]; k_=k_*k_*(3-2*k_); TR3[-130:,:1]=TR3[-130:,:1]*(1-k_)+MEET[0]*k_
def aerial(third):
    def f():
        p=golden(field(q_(),False),(-.62,.42,.50),2.7,ambient=.70,fog=.012,sky=gold_sky((-.6,.30,.4)),exposure=1.22); g=field.ground; T=[TR1,TR2]+([TR3] if third else []); A=np.concatenate(T); ms=[]
        from scipy.spatial import cKDTree; tree=cKDTree(A)
        for m in p.meshes:
            r=m[2]
            if len(r)>150: d,_=tree.query(r[:,[0,2]]); r=r[d>.21]
            ms.append((m[0],m[1],r))
        s=Soup()
        for P,wd in zip(T,(.20,.20,.20)):
            d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); nn=np.stack([-d[:,1],d[:,0]],1); u=np.linspace(-1,1,9); X=P[:,None,0]+nn[:,None,0]*u*wd; Z=P[:,None,1]+nn[:,None,1]*u*wd; Y=g(X,Z)+.022-.02*np.abs(u)**3; s.grid(np.stack([X,Y,Z],-1),np.stack([X,Z],-1),np.broadcast_to(hexc("37261a")[None,None]*(.70+.25*np.abs(u)[None,:,None]),X.shape+(3,)),CLAY,flip=True)
        o=[]
        for P,kind in zip(T,("shoe","bare","bare")): o+=trail(P,kind,.42,.080)
        F=Soup(); a=np.linspace(0,2*pi,15)[:-1]
        def pr(x,z,h,k,sd): 
            for cu,ru,rv in((.055,.085,.050),(-.075,.050,.038)) if k=="shoe" else ((.040,.055,.046),(-.075,.040,.034),(.115,.030,.044)): U,V=cu+ru*np.cos(a),rv*np.sin(a); X=x+U*cos(h)-V*sin(h); Z=z+U*sin(h)+V*cos(h); Y=float(g(np.array(x),np.array(z)))+.034; F.add(np.stack([np.append(X,x+cu*cos(h)),np.full(15,Y),np.append(Z,z+cu*sin(h))],1),(0,1,0),(0,0),hexc("1c130d"),CLAY,1,0,[(14,(i+1)%14,i) for i in range(14)])
        for q in o: pr(*q)
        return replace(p,meshes=ms+[s.done(),F.done()],sheets=[])
    return place("air%d"%third,f)
def two(e,px,x=MEET[0],z=MEET[1],sl=None,bl=None,g=None): 
    y=y_(field.ground,x,z)-.012; return [stand("sajib_wet",(x-.44,y,z),e,62,sl or P_(mouth="flat",brow=.5,gaze=(.2,-.6)),MORN,px=px),stand("baba_shawl",(x+.46,y,z),e,116,bl or P_(mouth="flat",brow=.4,lids=.2,gaze=(-.2,-.6)),MORN,px=px)]
def r65():
    p=GFM(); e=(-.10,1.55,1.75); return replace(p,sheets=two(e,2600,-.20,-1.6,P_(mouth="flat",brow=.45,lift=.3,gaze=(.75,-.45)),P_(mouth="flat",brow=.4,lids=.15,gaze=(.75,-.45))),eye=e,at=(-.12,1.18,-1.6),fov=42,focus=3.4)
GFM=lambda:place("gmorn",lambda:golden(field(q_(),False),(-.62,.40,.52),2.8,ambient=.68,fog=.022,sky=gold_sky((-.6,.26,.4)),fog_color=(.95,.86,.72),exposure=.90))
def air(third,e,at,fov): p=aerial(third); return replace(p,sheets=two(e,700),eye=e,at=at,fov=fov,focus=16,blur=.1)
def r66(): return air(0,(.4,10.0,6.6),(.4,0,-6.6),54)
def r67(): return air(0,(.4,13.2,6.8),(.4,0,-7.4),54)
def r68(): return air(1,(.4,15.8,6.4),(.4,0,-7.9),53)
def r69(): return air(1,(.55,4.6,2.6),(.35,.0,-5.4),50)
# ==== 13. home ========================================================================================================
def bund(e,at,sl,bl,sx,bx,sf,bf,fov,fo,sn=None,bn=None,z=-1.6,px=2700,bname="baba_blue2",sfr=None,bfr=None):
    p=GFM(); y=lambda x:y_(field.ground,x,z)-.012; s=stand("sajib_wet",(sx,y(sx),z),e,sf,sl,MORN,near=sn,far=sfr,px=px); b=stand("baba_out",(bx,y(bx),z),e,bf,bl,MORN,near=bn,far=bfr,px=px); return replace(p,sheets=[b,s],eye=e,at=at,fov=fov,focus=fo)
CAST["baba_out"]=replace(CAST["baba_fog"],cold=.2,wrap="5b3a2a"); rig.PEOPLE["baba_out"]=CAST["baba_out"]
def r70(): return bund((1.25,1.46,1.25),(1.38,1.18,-1.6),P_(eyes="shut",mouth="e",brow=.35),P_(mouth="flat",brow=.75,lift=.4,lids=.05,gaze=(-.6,.05)),.95,1.90,62,126,41,2.9)
def r71(): return bund((1.95,1.44,1.35),(1.98,1.14,-1.6),P_(eyes="shut",mouth="flat",brow=.4),P_(mouth="smile",brow=.35,lids=.18,gaze=(-.6,.0)),1.05,2.72,48,122,43,3.0,bn=(-.50,.98,160))
def r72(): return bund((2.05,1.36,1.75),(2.05,1.00,-1.6),P_(eyes="shut",mouth="smile",brow=.5),P_(mouth="grin",brow=.4,lids=.18,gaze=(-.55,.0)),1.52,2.50,46,120,42,3.4,sn=(.47,.90,8),bn=(-.45,.90,172))
def r73():
    p=GFM(); e=(2.9,1.55,2.5); S,_=M.play("walk",upright=.7,view=36); s=person("sajib_wet",M.reach(B.plumb(S,.6)[34],(.36,.74,-30)),P_(mouth="smile",brow=.3,gaze=(.5,.0)),f_(1.72,-1.70),2300,MORN); S2,_=M.play("tired",upright=.85,view=36); b=person("baba_out",M.reach(B.plumb(S2,.6)[30],None,(-.24,.74,210)),P_(mouth="smile",brow=.3,lids=.2,gaze=(.4,.0)),f_(2.42,-1.80),2300,MORN); return replace(p,sheets=[b,s],eye=e,at=(2.35,1.02,-1.9),fov=41,focus=5.0)
# ==== 14. thirty years later ==========================================================================================
def oldman(e,look,px=2600,f=118,near=(-.40,1.02,95)): return stand("old",(2.36,.328,-1.30),e,f,look,DOORL,px=px,glow=1.12)
def r74(): p=YF(); e=(1.10,1.32,3.05); return replace(p,sheets=[oldman(e,P_(mouth="flat",brow=.45,lids=.22,gaze=(-.75,.05)),2300)],eye=e,at=(1.72,1.22,-1.0),fov=43,focus=4.4)
def r75(): p=YF(); e=(1.95,1.72,.95); return replace(p,sheets=[oldman(e,P_(mouth="flat",brow=.35,lids=.34,gaze=(-.70,.0)),3400,112)],eye=e,at=(2.14,1.52,-1.3),fov=40,focus=2.25)
def r76():
    def f():
        p=yard(q_(),True,True); P=trail([(4.3,3.0),(3.35,1.75),(2.7,.8),(2.38,.10)],"bare",.30,.070,.2); X=[(2.27,-.02,-1.25,"bare",1),(2.45,-.05,-1.25,"bare",-1)]; H=Hills(8); base=mud(P+X,(2.5,.55),1.15,8,.20)[0]; q=YF(); KEEP.clear(); v=base[0].copy(); 
        pr=np.array([(x[0],x[1]) for x in P+X]); ms=[(v,*base[1:])]
        for m in q.meshes[1:]:
            r=m[2]
            if len(r)>60: r=r[np.min(np.hypot(r[:,None,0]-pr[None,:,0],r[:,None,2]-pr[None,:,1]),1)>.24]
            ms.append((m[0],m[1],r))
        return replace(q,meshes=ms+[mud.dark],wet=.8)
    p=place("yprint",f); e=(2.30,1.72,1.62); return replace(p,lamps=[p.lamps[0],Lamp("spot",(1.32,1.62,-.70),(2.5,0,.6),(12,7.4,3.4),cone=78,soft=.8,haze=.45,blur=2.2,reach=11),p.lamps[2]],sheets=[],eye=e,at=(2.46,.0,.28),fov=46,focus=2.9)
SHOTS={int(k[1:]):v for k,v in list(globals().items()) if k[0]=="r" and k[1:].isdigit()}
if __name__=="__main__":
    small="--small" in sys.argv; want=[int(a) for a in sys.argv[1:] if a.isdigit()] or sorted(SHOTS); f=Film(640,360,1.5) if small else Film(1920,1080,1.6); last=None; OPN.Q=.6 if small else 1.1; FPX[0]=1000 if small else 2300
    if small: _ds=draw_skel
    for i in want:
        t=time.time(); SEEN.clear()
        try: p=SHOTS[i]()
        except Exception as e: import traceback; print(i,"FAILED",traceback.format_exc()[-500:],flush=True); KEEP.clear(); continue
        k=next(iter(KEEP))
        if k!=last: f.kept.clear(); last=k
        if i not in(23,24,25,40,41,42,43,44,48,59,66,67,68,69):   # the soft shade where feet touch the ground
            c=[Sheet(footshadow(4.2,.62,120),(a[0],a[1]-.045,a[2]+.0-.012),.125,0,1) for n_,_,a in SEEN if n_ not in('dadi','kid')]; p=replace(p,sheets=c+p.sheets)
        im=f.shot(p); print(i,round(time.time()-t,1),flush=True); cv2.imwrite(f"/tmp/r{i}.png" if small else str(RS/f"{i:02d}.jpg"),im[...,::-1],[] if small else [cv2.IMWRITE_JPEG_QUALITY,94])
