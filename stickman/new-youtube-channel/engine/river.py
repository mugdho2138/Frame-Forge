"""The river film: real road, real water, real car. python3 river.py SHOT W H SPP OUT"""
import sys; ARG=sys.argv[1:]; N,W,H,SPP=[int(x) for x in ARG[:4]]
from props import *; from hero2 import *; from film import man as man_,sprite; from kit import World,nz,L
WATER,GLASS=10,11; man=lambda u,dep,c,at,dr,lamp=None,light=(1.03,1.02,1.02),bias=.05:man_(u,dep,c,at,dr,lamp,light,1,0,bias); w=World(); s=STL(w); d=DRK(w); rg=np.random.default_rng(5)
def wsurf(x,z,amp=1):
    q=np.random.default_rng(3); h=0
    for i in range(9): a=q.uniform(-.9,.9)+.4; f=.55*1.55**i; h=h+np.sin((x*sin(a)+z*cos(a))*f*2.2+q.uniform(0,6.3)+.6*np.sin(x*f*.7+i))*.052/1.42**i
    return h*amp
def river(cx,cz,R,foam=None,hole=None,amp=1,n=560,extra=None):
    u=np.linspace(-1,1,n); g=np.sign(u)*(np.abs(u)*.10+.90*np.abs(u)**3.2)*R; X,Z=np.meshgrid(cx+g,cz+g,indexing="ij"); Y=wsurf(X,Z,amp)
    if extra is not None: Y=Y+extra(X,Z)
    dx=np.gradient(Y,axis=0)/np.gradient(X,axis=0); dz=np.gradient(Y,axis=1)/np.gradient(Z,axis=1); N_=np.stack([-dx,np.ones_like(Y),-dz],-1); N_/=np.linalg.norm(N_,axis=-1,keepdims=True)
    f=np.zeros_like(Y) if foam is None else foam(X,Z); i,j=(q.ravel() for q in np.meshgrid(range(n-1),range(n-1),indexing="ij")); a=i*n+j; F=np.concatenate([np.c_[a,a+1,a+n+1],np.c_[a,a+n+1,a+n]])
    if hole is not None: P=np.stack([X,Y,Z],-1).reshape(-1,3); c=P[F].mean(1); F=F[~hole(c)]
    w.add(np.stack([X,Y,Z],-1),N_,np.stack([X,Z],-1),F,w.mat("2a8fa0",WATER,.02,wear=0,fr=0),edge=f.ravel())
def pine(x,y,z,h):
    tr=w.mat("5a3a26",WOOD,.8); g=w.mat(rg.choice(["2f6b3a","3a7a3f","28593a"]),CLOTH,.9)
    w.tube([(x,y-.4,z),(x,y+h*.4,z)],h*.035,tr,8)
    for i in range(6):
        b=y+h*(.16+.135*i); R_=h*.23*(1-i/6.6); a=np.linspace(0,2*pi,23); rad=R_*(1+.20*np.sin(a*11+i)); P=np.array([np.c_[x+.001*np.cos(a),np.full(23,b+h*.26),z+.001*np.sin(a)],np.c_[x+rad*np.cos(a)*.55,np.full(23,b+h*.09),z+rad*np.sin(a)*.55],np.c_[x+rad*np.cos(a),np.full(23,b)-.04*h*(1+.5*np.sin(a*11)),z+rad*np.sin(a)],np.c_[x+rad*np.cos(a)*.2,np.full(23,b+.02*h),z+rad*np.sin(a)*.2]]); w.grid(P,g,flip=True)
def bank(side=-1):
    """hill with the road on it; the river is at y=0. the road runs along x at z about -9"""
    X,Z=np.meshgrid(np.linspace(-60,60,300),np.linspace(3,-75,260),indexing="ij"); t=np.clip((-Z-3.2)/3.3,0,1); base=-2.6+t*t*(3-2*t)*5.6; n=sum(np.sin(X*f*.7+i*1.7+np.sin(Z*f))*np.cos(Z*f*.8+i)*a for i,(f,a) in enumerate(((.3,.35),(.8,.2),(1.9,.09),(4.1,.04)))); flat=(Z<-6.9)&(Z>-12.5); up=np.clip((-Z-13)/60,0,1); Y=base+n*np.where(flat,0,1)*(.5+up*4)+up**1.2*34*(.55+.45*np.sin(X*.055+1.2)+.2*np.sin(X*.17)); Y=np.where(flat,2.98,Y)
    w.grid(np.stack([X,Y,Z],2),w.mat("5f9a45",GRASS,.9,fr=0)); 
    w.box((0,2.98,-9.7),(120,.12,4.6),w.mat("565b66",CONC,.8,wear=.6),.02); [w.box((x,3.045,-9.7),(1.3,.006,.12),w.mat("f3d35a",CLOTH,.7),.002) for x in np.arange(-40,40,2.6)]; w.box((0,3.045,-7.6),(120,.006,.09),w.mat("eeeeea",CLOTH,.7),.002)
    rail=w.mat("d9dde2",ro=.35,wear=.7); red=w.mat("d8392b",ro=.35,wear=.6)
    for x in np.arange(-30,30.1,1.5):
        if abs(x)<1.7: continue
        w.box((x,3.35,-7.25),(.12,.85,.12),rail,.02); w.box((x,3.72,-7.18),(.09,.09,.02),red,.01)
    for a,b in((-30,-1.75),(1.75,30)): 
        for y in(3.42,3.64): w.box(((a+b)/2,y,-7.17),(b-a,.13,.045),rail,.03)
    for sx in(-1,1): w.tube([(sx*1.75,3.53,-7.17),(sx*1.25,3.50,-6.9),(sx*.95,3.30,-6.45)],.055,rail,10); w.tube([(sx*1.45,3.0,-7.2),(sx*1.25,3.2,-6.75)],.05,rail,8)
    for _ in range(120): x,z=rg.uniform(-26,26),rg.uniform(-5.6,-3.2); rr_=rg.uniform(.10,.42); i=int((x+60)/120*299); j=int((3-z)/78*259); w.ball((x,Y[i,j]+rr_*.1,z),(rr_,rr_*.7,rr_*.9),w.mat(rg.choice(["8b8f94","767a82","a09a90"]),ROCK,.8,fr=0),12)
    for _ in range(95):
        x,z=rg.uniform(-34,34),rg.uniform(-46,-13.5); i=int((x+60)/120*299); j=int((3-z)/78*259); pine(x,Y[i,j],z,rg.uniform(2.6,5.2))
    w.box((3.4,3.9,-6.9),(.07,1.9,.07),s,.01); w.sign((3.4,4.62,-6.85),.95,.95,lambda k,W_,H_:(k.translate(W_/2,H_/2),k.rotate(pi/4),rr(k,-W_*.33,-H_*.33,W_*.66,H_*.66,W_*.05),k.set_source_rgba(*hx("f6c02c")),k.fill_preserve(),k.set_line_width(W_*.03),k.set_source_rgba(*hx("221a18")),k.stroke(),k.rotate(-pi/4),text(k,"SLOW",0,-H_*.02,H_*.17,"221a18"),text(k,"RIVER",0,H_*.16,H_*.15,"221a18")),px=300,wear=.6)
CARC="1f8f8a"
def car(p,R,cut=False,open_=False):
    """about 4 m long, nose to +z, wheels stand on y=0, driver sits at x=+.42"""
    b=w.mat(CARC,ro=.16,wear=.25); b2=w.mat("f4ecd8",ro=.2,wear=.25); ch=w.mat("dfe3e8",STEEL,.10,1); bk=w.mat("22252b",CLOTH,.7); rub=w.mat("2c2d31",CLOTH,.9); gl=w.mat("ffffff",GLASS,.02,wear=0,fr=0); tan_=w.mat("c8925a",CLOTH,.7); tan2=w.mat("9a6638",CLOTH,.75); dash=w.mat("3f3a42",CLOTH,.6); head=w.mat("e6dcc6",CLOTH,.85); lampm=w.mat("fff3c8",GLOW,1,em=9); redm=w.mat("d2231a",ro=.12,wear=0); edge=w.mat("e8402c",CLOTH,.6)
    with w.push(p,R):
        sides=(-1,) if cut else(-1,1)
        w.box((0,.40,0),(1.62,.10,3.7),bk,.03)
        for sx in sides:
            w.box((sx*.86,.80,-.02),(.09,.66,3.84),b,.045,k=4); w.box((sx*.89,.98,-.02),(.05,.05,3.80),ch,.02); w.box((sx*.875,.52,-.02),(.07,.12,3.7),b2,.03)
            for z in(-.62,.42): w.box((sx*.907,.82,z),(.006,.60,.014),bk,.002,k=2)
            w.box((sx*.93,.90,-.32),(.035,.045,.20),ch,.015)
            for z in(.60,.02,-.62,-1.42): zz={.60:(.60,.36)}.get(z,(z,z)); w.tube([(sx*.84,1.10,zz[0]+(.18 if z==.60 else 0)),(sx*.76,1.98,zz[1]-(.02 if z==.60 else 0))],.045,b2,12)
            w.box((sx*.84,1.115,-.42),(.08,.05,2.3),ch,.02)
            zs=[(.55,.06),(-.02,-.58),(-.66,-1.38)]
            for i,(a,c_) in enumerate(zs):
                if open_ and i<2 and sx>0: continue
                w.grid(np.array([[(sx*.835,1.13,a+(.12 if i==0 else 0)),(sx*.835,1.13,c_)],[(sx*.765,1.94,a-(.16 if i==0 else 0)),(sx*.765,1.94,c_)]]),gl)
            w.box((sx*1.02,1.20,.55),(.16,.13,.09),b,.04,k=4)
        for z in(-1.22,1.22):
            for sx in(-1,1):
                if cut and sx>0: continue
                with w.push((sx*.80,.36,z)): w.torus(.27,.105,rub,(0,0,0),rot(0,90),40,16); w.lathe([(.22,0),(.21,.03),(.10,.05),(.09,.07),(0,.075)],ch,32,c=(sx*.08,0,0),R=rot(0,0,-90*sx)); w.torus(.44,.035,b,(sx*.085,.02,0),rot(0,90),40,10,-.15,pi+.15); w.lathe([(.44,0),(0,0)],bk,36,c=(sx*.10-.02*sx,.02,0),R=rot(0,0,-90*sx))
        # nose, hood, tail
        w.box((0,1.10,1.36),(1.66,.10,1.18),b,.05,k=4); w.box((0,1.155,1.36),(.62,.04,1.05),b,.02); w.box((0,.80,1.92),(1.66,.58,.10),b,.045,k=4); w.box((0,.80,1.975),(.86,.28,.03),bk,.012); [w.box((0,.70+i*.05,1.992),(.84,.016,.02),ch,.006) for i in range(5)]
        for sx in(-1,1): w.lathe([(.17,0),(.18,.04),(.15,.05)],ch,30,c=(sx*.62,.82,1.96),R=rot(90)); w.lathe([(.145,.0),(.12,.035),(0,.05)],lampm,28,c=(sx*.62,.82,1.99),R=rot(90)); w.box((sx*.66,.60,1.985),(.18,.06,.03),w.mat("f08a1e",ro=.1,wear=0),.01); w.box((sx*.68,.84,-1.97),(.20,.26,.04),redm,.02)
        w.box((0,.44,2.03),(1.76,.15,.13),ch,.05,k=4); w.box((0,.44,-2.02),(1.76,.15,.13),ch,.05,k=4); w.sign((0,.45,2.098),.46,.14,plate([("O0PS",.72)],"f7f3e6","22406e"),px=200,wear=.3)
        w.box((0,.92,-1.93),(1.66,.56,.09),b,.04,k=4); w.box((0,1.12,-1.66),(1.62,.08,.50),b,.04)
        # roof and glass
        w.box((0,2.02,-.54),(1.62 if not cut else 1.50,.11,1.98),b2,.055,c if 0 else None,k=4); w.box((0,1.955,-.54),(1.50,.03,1.88),head,.01); w.grid(np.array([[(-.80,1.14,.78),(.80,1.14,.78)],[(-.73,1.95,.36),(.73,1.95,.36)]]),gl); w.grid(np.array([[(-.80,1.14,-1.52),(.80,1.14,-1.52)],[(-.73,1.95,-1.46),(.73,1.95,-1.46)]]),gl)
        for x in(-.38,.30): w.tube([(x,1.13,.86),(x+.30,1.40,.70)],.010,bk,6)
        for x in np.linspace(-.6,.6,2): w.box((x,2.11,-.54),(.05,.05,1.5),ch,.02)
        # inside
        w.box((0,.47,-.35),(1.6,.05,2.2),bk,.01); w.box((0,1.00,.66),(1.56,.26,.36),dash,.07,k=4); w.box((0,.80,.74),(1.5,.5,.2),dash,.03); w.box((.42,1.13,.58),(.50,.12,.22),dash,.05,k=4)
        for x in(.30,.54): gauge(w,(x,1.13,.47),.055,.5,"120","MPH",R=rot(0,180))
        w.box((-.42,.98,.47),(.46,.14,.02),w.mat("54505a",CLOTH,.5),.01); [w.box((-.02,1.03-.05*i,.475),(.24,.03,.02),ch if i==1 else bk,.006) for i in range(3)]
        for x in(-.42,.42): w.box((x,.62,-.22),(.62,.20,.62),tan_,.08,k=4); w.box((x,1.02,-.54),(.60,.82,.18),tan_,.08,rot(-8),k=4); w.box((x,1.02,-.445),(.36,.62,.05),tan2,.02,rot(-8)); [w.tube([(x+q,1.40,-.60),(x+q,1.52,-.61)],.010,s,6) for q in(-.07,.07)]; w.box((x,1.60,-.61),(.36,.22,.13),tan_,.06,k=4)
        w.box((0,.66,-1.22),(1.46,.24,.44),tan_,.09,k=4); w.box((0,1.0,-1.44),(1.46,.66,.16),tan_,.07,k=4); w.box((0,.60,-.05),(.16,.16,.8),dash,.04); w.tube([(0,.66,.12),(0,.84,.16)],.014,s,8); w.ball((0,.86,.165),.035,bk,12)
        for sx in sides: w.box((sx*.80,.80,-.30),(.05,.56,1.9),tan2,.02); w.box((sx*.765,.86,-.15),(.05,.07,.55),tan_,.025); w.box((sx*.765,.97,.12),(.04,.03,.09),ch,.01)
        with w.push((.42,1.10,.28),rot(-28)): w.torus(.205,.021,bk,n=56); w.box((0,0,0),(.14,.09,.04),bk,.02,k=4); [w.box((q*.12,0,0),(.13,.028,.02),bk,.008) for q in(-1,1)]
        w.box((0,1.84,.34),(.30,.10,.04),bk,.03,k=4)
        if cut:  # sliced side: bright edge
            w.box((.80,1.115,1.36),(.05,.10,1.16),edge,.01); w.box((.80,2.02,-.54),(.05,.11,1.96),edge,.01); w.box((.80,.40,0),(.05,.10,3.7),edge,.01); w.box((.80,.80,1.92),(.05,.56,.10),edge,.01); w.box((.80,.92,-1.93),(.05,.54,.09),edge,.01); w.box((.80,1.12,-1.66),(.05,.08,.50),edge,.01)
            w.box((.10,.74,1.32),(.80,.42,.66),w.mat("8a9098",STEEL,.4,1),.05); [w.tube([(.52,.96,1.1+i*.15),(.52,1.02,1.1+i*.15)],.04,redm,10) for i in range(4)]; w.box((.36,.62,1.70),(.50,.40,.08),bk,.02)
def walls(h=.885,y0=-3.6):
    for ax,a,b,cst in((0,-1.96,1.96,h),(0,-1.96,1.96,-h),(2,-h,h,-1.96)):
        t=np.linspace(a,b,120); v_=np.linspace(0,1,60); A_,B_=np.meshgrid(t,v_,indexing="ij"); X=np.full_like(A_,cst) if ax==0 else A_; Z=A_ if ax==0 else np.full_like(A_,cst); Y=y0+(wsurf(X,Z,.9)-y0)*B_; n_=np.zeros(A_.shape+(3,)); n_[...,ax]=-np.sign(cst); i,j=(q.ravel() for q in np.meshgrid(range(119),range(59),indexing="ij")); q=i*60+j
        w.add(np.stack([X,Y,Z],-1),n_,np.stack([A_,Y],-1),np.concatenate([np.c_[q,q+60,q+61],np.c_[q,q+61,q+1]]),w.mat("2a8fa0",WATER,.02,wear=0,fr=0))
def splash(c,n,v,up,seed=2,size=1.0,cone=.5):
    q=np.random.default_rng(seed); m=w.mat("e6f7fb",PAINT,.12,wear=0,fr=0); m2=w.mat("bfeaf3",WATER,.02,wear=0,fr=0)
    for i in range(n):
        a=q.uniform(0,2*pi); t=q.uniform(.08,1)**.7; vr=v*q.uniform(.55,1.1); vy=up*q.uniform(.6,1.15); x=c[0]+cos(a)*(cone+vr*t)*c[3]; z=c[2]+sin(a)*(cone+vr*t)*c[4]; y=c[1]+vy*t-2.2*t*t
        if y<.0: continue
        r_=size*(.006+.030*q.random()**3)*(1.15-t*.5)
        w.ball((x,y,z),(r_,r_*q.uniform(1,1.5),r_),m,6)
def sheet_(c,rx,rz,h,seed,m=None):
    """a crown of thrown water: thin wavy wall with a torn edge"""
    q=np.random.default_rng(seed); n=220; a=np.linspace(0,2*pi,n+1); e=sum(np.sin(a*f+q.uniform(0,6))*k_ for f,k_ in((3,.25),(7,.22),(13,.20),(23,.18),(41,.13))); T=np.linspace(0,1,16); P=[]
    for t in T: hh=h*(.62+.38*e)*t; o=1+.42*t**1.4; P.append(np.c_[c[0]+rx*o*np.cos(a),c[1]-.05+hh,c[2]+rz*o*np.sin(a)])
    w.grid(np.array(P),w.mat("2a8fa0",WATER,.02,wear=0,fr=0),flip=True,edge=.10+.95*T**1.3)
def look(sun=(-.45,.62,.62),sc=(9.5,8.6,7.2),**k): return dict(sun=sun,sunc=sc,sunr=.012,zen=(.10,.27,.70),hor=(.55,.75,.95),gain=1.0,fogc=(.60,.78,.93),fog=.0022,**k)
def water(sig=(.42,.085,.060),col=(.03,.34,.42),lev=0,ca=1.,eye=1): a=np.array([*sig,*col,lev,ca],"f4"); L.water_set(a.ctypes.data_as(ctypes.c_void_p)); L.water_eye(eye)
def bed(y=-3.4):
    X,Z=np.meshgrid(np.linspace(-26,26,240),np.linspace(-24,20,240),indexing="ij"); Y=y+.30*np.sin(X*.5+np.sin(Z*.4))+.12*np.sin(X*1.7+Z*1.1)+.05*np.sin(Z*5+np.sin(X*2)); w.grid(np.stack([X,Y,Z],2),w.mat("c9b283",SOIL,.9,fr=0),flip=True)
    for _ in range(90): x,z=rg.uniform(-9,9),rg.uniform(-12,5); q=rg.uniform(.08,.5); w.ball((x,y+.2,z),(q,q*.65,q*.8),w.mat(rg.choice(["6f7f7a","8a8a7a","5c6b70"]),ROCK,.8,fr=0),14)
    for _ in range(70):
        x,z=rg.uniform(-8,8),rg.uniform(-12,3); h=rg.uniform(.5,1.9); g=w.mat(rg.choice(["3f8f4a","6aa83c","2f7a55"]),CLOTH,.8); 
        for j in range(5): a=rg.uniform(0,6.3); w.tube([(x+.08*cos(a),y,z+.08*sin(a)),(x+.12*cos(a)+.08,y+h*.5,z+.12*sin(a)),(x+.2*cos(a)+.22*sin(h*5),y+h,z+.2*sin(a))],np.array([.03,.025,.004]),g,6)
def cap(u,t,y=.705):
    def dr(c): c.select_font_face("Archivo Black"); c.set_font_size(W*.062); e=c.text_extents(t); c.move_to(W/2-e[2]/2-e[0],H*y); c.text_path(t); c.set_line_join(cr.LINE_JOIN_ROUND); c.set_line_width(W*.016); c.set_source_rgb(.04,.04,.06); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.fill()
    sprite(u,dr,0,H*(y-.08),W,H*(y+.05))
def shoot(c,lk,expo=1.05,sat=1.22,**k):
    R=render(w,c,W,H,SPP,**lk); return np.ascontiguousarray(finish(w,c,R,expo,sat,vig=.10,**k)),R[3]
def ride(p,R,x=.42,z=-.20,y=.16): return tuple(np.array(p)+R@np.array((x,y,z)))
def seat(p,R,z=-.20,hip=.74): h=np.array(p)+R@np.array((.42,hip,z)); return (h[0],h[1]-.58,h[2])
lap=lambda dr:(lambda k:(k.save(),k.rectangle(-3,-4,6,3.475),k.clip(),dr(k),k.restore()))
scared=dict(turn=.2,mouth="shout",open=1,brow=1,lift=.8,eyes="wide",gaze=(.2,-.3),sweat=1,hl=(-.36,.26),hr=(.36,.26))
if N==1:   # wide: the car flies off the road
    bank(); river(0,2,60); bed(); p=(0.1,1.75,-3.0); R=rot(0,24)@rot(24,0,-7); car(p,R); water((1.5,.75,.55),(.02,.25,.42)); r=np.random.default_rng(1)
    for i in range(26): q=r.uniform(-1,1,3)*np.array((1.3,.7,1.0))+np.array((0,2.7,-5.4)); w.box(q,r.uniform(.04,.20,3),w.mat(r.choice(["8a6a48","d9dde2","5f9a45"]),ro=.6),.01,rot(*r.uniform(0,360,3)))
    c=Cam((2.4,1.15,6.4),(.10,1.85,-3.0),47,0,8); u,dep=shoot(c,look()); man(u,dep,c,seat(p,R),spin(lap(ink("hero",**scared)),-.12),bias=.36); cap(u,"your car")
if N==2:   # it hits the water
    bank(); p=(0,-.62,0); R=rot(0,32)@rot(13,0,4); Ri=R.T
    def hole(c): q=(c-np.array(p))@Ri.T; return (np.abs(q[:,0])<.80)&(np.abs(q[:,2])<1.92)&(q[:,1]>.35)
    def fm(X,Z): q=np.stack([X,np.zeros_like(X),Z],-1)@Ri.T; a=np.abs(q[...,0])/1.25; b=np.abs(q[...,2]-.25)/2.45; m=np.maximum(a,b); return np.clip(1.55-m*.95,0,.82)
    ring=lambda X,Z:(lambda r_:.16*np.exp(-((r_-3.1)/.42)**2)+.07*np.exp(-((r_-4.4)/.4)**2))(np.sqrt(X**2+(Z-.2)**2))
    river(0,0,60,fm,hole,1.2,700,ring); bed(); car(p,R); water((1.5,.75,.55),(.02,.25,.42)); f=R@np.array((0,0,1.65)); splash((f[0],0,f[2],1,1),2600,1.9,3.4,3,.85,.60); splash((0,0,0,1.0,1.3),1300,1.2,1.6,4,.7,1.05); sheet_((f[0],0,f[2]),1.02,.85,.80,6); sheet_((f[0]*.6,0,f[2]*.6),1.45,1.35,.42,9)
    c=Cam((4.6,1.95,5.4),(.25,.55,.25),43,0,7); u,dep=shoot(c,look(),ink=.07); man(u,dep,c,seat(p,R),spin(lap(ink("hero",**{**scared,"turn":.35,"gaze":(.3,-.5)})),-.05),bias=.26); 
    q=np.random.default_rng(3)
    def mist(k):
        for i in range(46):
            a=q.uniform(0,2*pi); X,Y,kk,_=c.proj((f[0]*.8+1.5*cos(a)*q.uniform(.6,1),q.uniform(0,.55),f[2]*.8+1.3*sin(a)*q.uniform(.6,1)),W,H); r_=kk*q.uniform(.12,.34); g=cr.RadialGradient(X,Y,0,X,Y,r_); g.add_color_stop_rgba(0,1,1,1,.30); g.add_color_stop_rgba(1,1,1,1,0); k.set_source(g); k.arc(X,Y,r_,0,6.3); k.fill()
    sprite(u,mist,0,0,W,H); cap(u,"falls in water")
if N==3:   # inside, real water at the windows
    bank(); p=(0,-1.40,0); R=rot(5); walls()
    def hole(c): return (np.abs(c[:,0])<.885)&(np.abs(c[:,2])<1.96)
    river(0,0,60,lambda X,Z:np.clip(1.3-np.maximum(np.abs(X)/1.3,np.abs(Z)/2.4),0,1)*.6,hole,.9,700); bed(); car(p,R); water((.5,.10,.075),(.04,.42,.48))
    w.lamp((-.2,.50,.95),.5,.2,"fff0d8",7,rot(40)); c=Cam((-.50,.20,.98),(.40,-.02,-.36),70,0,2); u,dep=shoot(c,look(sun=(.55,.55,.62)),1.35); man(u,np.where((dep<.80)&((np.arange(H)[:,None]>H*.612)|(np.arange(H)[:,None]<H*.27)),dep,9e3).astype('f4'),c,seat(p,R),lap(ink("hero_car",turn=-.25,mouth="teeth",brow=1,lift=.8,eyes="wide",gaze=(-.5,-.5),sweat=1,hl=(-.36,-.12),hr=(.30,-.20),fl=(-.10,.32),fr=(.10,.32))),bias=.10); cap(u,"first instinct")
if N==4:   # close-up: the phone
    bank(); p=(0,-1.40,0); R=rot(5); walls(); river(0,0,60,None,lambda c:(np.abs(c[:,0])<.885)&(np.abs(c[:,2])<1.96),.9,700); bed(); car(p,R); water((.5,.10,.075),(.04,.42,.48)); w.lamp((-.2,.50,.95),.5,.2,"fff0d8",7,rot(40))
    def scr(k,A,B):
        g=cr.LinearGradient(0,0,0,B); g.add_color_stop_rgba(0,*hx("1d2b4d")); g.add_color_stop_rgba(1,*hx("0c1224")); k.set_source(g); k.paint(); text(k,"12:04",A*.17,B*.065,B*.036,"ffffff","Fira Sans",True); text(k,"Calling",A/2,B*.20,B*.045,"9fb6e8","Fira Sans",True); text(k,"911",A/2,B*.36,B*.17,"ffffff","Fira Sans",True); text(k,"00:41",A/2,B*.45,B*.05,"ff7a6a","Fira Sans",True)
        for i in range(6): x,y=A*(.22+.28*(i%3)),B*(.57+.13*(i//3)); k.arc(x,y,A*.09,0,6.3); k.set_source_rgba(1,1,1,.16); k.fill()
        k.arc(A/2,B*.89,A*.12,0,6.3); k.set_source_rgba(*hx("ef3b30")); k.fill(); rr(k,A*.44,B*.88,A*.12,B*.022,3); k.set_source_rgb(1,1,1); k.fill()
    cy=.0
    with w.push((.02,cy,.62),rot(-6,8,5)): w.box((0,0,0),(.176,.352,.018),w.mat("20242e",ro=.12,wear=0),.009,k=4); w.sign((0,0,.0098),.160,.334,scr,px=900,wear=0,em=1.5,ro=.1); [w.ball((rg.uniform(-.08,.08),rg.uniform(-.16,.16),.010),(lambda q:(q,q,q*.5))(rg.uniform(.002,.006)),w.mat("cfefff",PAINT,.04,wear=0),8) for _ in range(38)]
    c=Cam((.03,.08,1.28),(.06,.01,-.3),50,.010,.66); u,dep=shoot(c,look(sun=(.55,.55,.62)),1.3); bl=u.copy(); man(bl,dep,c,seat(p,R),ink("hero_car",turn=-.3,mouth="o",brow=1,lift=.8,eyes="wide",gaze=(-.75,-.25),sweat=1,hl=(-.36,.0),hr=(.2,-.1),fl=(-.1,.32),fr=(.1,.32)),bias=.3); soft=cv2.GaussianBlur(bl,(0,0),W/240); m=(dep<.75)[...,None]; u=np.ascontiguousarray(np.where(m,u,soft))
    def hand(k):
        X,Y,kk,_=c.proj((.03,cy-.165,.65),W,H); k.set_line_cap(cr.LINE_CAP_ROUND); k.set_source_rgba(*hx(INK)); k.set_line_width(.028*kk); k.move_to(X+.075*kk,Y+.030*kk); k.curve_to(X+.10*kk,Y+.10*kk,X+.12*kk,Y+.2*kk,X+.17*kk,Y+.5*kk); k.stroke(); k.save(); k.translate(X+.070*kk,Y+.012*kk); k.rotate(-.5); k.scale(1.25,1); k.arc(0,0,.030*kk,0,6.3); k.restore(); k.fill()
    sprite(u,hand,0,0,W,H); cap(u,"don\u2019t",.80)
if N==5:   # cutaway: the water stands against the door
    xf=.86; p=(0,-1.42,0); R=rot(5); Ri=R.T; bed(-4.6)
    river(-30,0,60,None,lambda c:(c[:,0]>xf)|((np.abs((c-np.array(p))@Ri.T)[:,0]<.86)&(np.abs(((c-np.array(p))@Ri.T)[:,2])<1.95)),.8,760)
    zz=np.linspace(-9,9,420); yy=np.linspace(0,1,150); Z,T=np.meshgrid(zz,yy,indexing="ij"); top=wsurf(np.full_like(Z,xf),Z,.8); Y=top-(1-T)*4.8; P=np.stack([np.full_like(Z,xf),Y,Z],-1); n_,m_=Z.shape; i,j=(q.ravel() for q in np.meshgrid(range(n_-1),range(m_-1),indexing="ij")); a=i*m_+j; F=np.concatenate([np.c_[a,a+m_,a+m_+1],np.c_[a,a+m_+1,a+1]]); C=(P.reshape(-1,3)[F].mean(1)-np.array(p))@Ri.T; zc,yc=C[:,2],C[:,1]; inside=((yc>.38)&(yc<1.14)&(np.abs(zc)<1.95))|((yc>=1.14)&(yc<2.04)&(zc>-1.52)&(zc<.80-(yc-1.14)*.52)); w.add(P,np.broadcast_to([1.,0,0],P.shape),np.stack([Z,Y],-1),F[~inside],w.mat("2a8fa0",WATER,.02,wear=0,fr=0))
    car(p,R,cut=True); water((.40,.080,.055),(.04,.42,.50),0,1.,0)
    c=Cam((8.4,.10,.15),(0,-.50,.12),42,0,7); bank_=None
    u,dep=shoot(c,look(sun=(.55,.70,.30)),1.12); hp=ride(p,R,.42,-.22,.10); man(u,None,c,hp,ink("hero_car",turn=.45,mouth="teeth",brow=1,lift=.8,eyes="wide",gaze=(.5,-.6),sweat=1,hl=(-.24,-.36),hr=(.44,-.06),fl=(.30,.36),fr=(.44,.38),kl=.4,kr=.4))
    def inner(k):
        q=[c.proj(tuple(np.array(p)+R@np.array((.80,.46,z))),W,H)[:2] for z in(-1.86,.66)]; y=c.proj((.8,-.70,0),W,H)[1]; x0,x1=sorted((q[0][0],q[1][0])); yb=max(q[0][1],q[1][1])
        k.move_to(x0,y); n=8
        for i in range(n): k.curve_to(x0+(x1-x0)*(i+.33)/n,y-W*.008,x0+(x1-x0)*(i+.66)/n,y+W*.008,x0+(x1-x0)*(i+1)/n,y)
        k.line_to(x1,q[1][1] if q[1][0]>q[0][0] else q[0][1]); k.line_to(x0,q[0][1] if q[1][0]>q[0][0] else q[1][1]); k.close_path(); k.set_source_rgba(.10,.60,.68,.52); k.fill_preserve(); k.set_line_width(W*.006); k.set_source_rgba(.92,1,1,.95); k.stroke()
    sprite(u,inner,0,0,W,H); cap(u,"60 seconds",.80)
if N==6:   # deep: the car sinks, he swims for the light
    bed(-6.2); river(0,0,60,None,None,1.0,700); p=(-.55,-4.7,-2.6); R=rot(0,38)@rot(24,0,-10); car(p,R,open_=True); water((.17,.045,.030),(.015,.20,.33))
    m=w.mat("e8fbff",PAINT,.05,wear=0,fr=0); q=np.random.default_rng(4)
    for i in range(420): t=q.random(); x,y,z=p[0]+.3+q.normal(0,.16+.5*t),p[1]+1.7+t*3.2,p[2]+q.normal(0,.16+.45*t); r_=q.uniform(.008,.045)*(.6+t*.7); w.ball((x,y,z),(r_,r_*.8,r_),m,8)
    c=Cam((1.0,-3.6,4.6),(-.05,-3.05,-2.0),50,0,7); u,dep=shoot(c,look(sun=(.15,.90,.25),sc=(17,15,12)),1.65,1.2)
    def rays(k):
        for i,x in enumerate((.10,.27,.42,.60,.78,.93)): g=cr.LinearGradient(0,0,0,H*.8); g.add_color_stop_rgba(0,.75,1,.98,.30-.03*(i%3)); g.add_color_stop_rgba(1,.6,1,1,0); k.set_source(g); k.move_to(W*(x-.03),0); k.line_to(W*(x+.045),0); k.line_to(W*(x+.02+(x-.5)*.35),H*.85); k.line_to(W*(x-.12+(x-.5)*.35),H*.85); k.close_path(); k.fill()
    t_=np.zeros_like(u); sprite(t_,rays,0,0,W,H); u=255-((255-u.astype("f4"))*(1-cv2.GaussianBlur(t_,(0,0),W/45)/255)); u=np.ascontiguousarray(u.astype("u1"))
    man(u,None,c,(.62,-3.25,-.9),spin(ink("hero",turn=.2,mouth="o",brow=.4,lift=.6,eyes="wide",gaze=(.1,.9),hl=(-.18,.50),hr=(.24,.52),fl=(-.20,.12),fr=(.13,-.04)),.22),None,(.86,.97,1.0)); cap(u,"swim up",.80)
cv2.imwrite(ARG[4],u[...,::-1])
