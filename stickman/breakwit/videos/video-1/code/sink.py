"""Don't Grab Your Phone: nine frames for the sheet. python3 sink.py N W H SPP OUT"""
import sys; ARG=sys.argv[1:]; src=open(__import__("kit").__file__.replace("kit.py","river.py")).read(); exec(src[:src.index("if N==1:")]); import realcar as RC; from realcar import KS,inside,pillow
import realcar; from film import man as man_; SC=.95
def drv(p,R,dy=0,hip=(.37,.585,-.15)): h=np.array(p)+R@(KS*np.array(hip)); return (h[0],h[1]-.58*SC+dy,h[2])
def pt(p,R,q): return tuple(np.array(p)+R@(KS*np.array(q)))
P=lambda who,**k:small(ink(who,**k),SC); hol=lambda p,R:(lambda c:inside((c-np.array(p))@R/KS))
def beam(path,m,tw=None):
    path=np.array(path,float); d_=np.gradient(path,axis=0); nn=np.c_[d_[:,2],0*d_[:,0],-d_[:,0]]; nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-6); t=np.linspace(-1,1,19); dep_=.040*np.cos(t*pi*2)*(1-.3*np.abs(t)); tw=np.zeros(len(path)) if tw is None else tw; G=np.array([[path[i]+nn[i]*(dep_[j]*cos(tw[i])+.155*t[j]*sin(tw[i]))+np.array((0,1,0))*(.155*t[j]*cos(tw[i])-dep_[j]*sin(tw[i])) for j in range(19)] for i in range(len(path))]); w.grid(G,m); w.grid(G+nn[:,None]*.004,m,flip=True)
def world(blades=True):
    g=np.random.default_rng(8); X,Z=np.meshgrid(np.linspace(-60,60,420),np.linspace(4,-75,360),indexing="ij"); t=np.clip((-Z-3.0)/3.6,0,1); base=-3.0+t*t*(3-2*t)*6.0; n_=sum(np.sin(X*f*.7+i*1.7+np.sin(Z*f))*np.cos(Z*f*.8+i)*a for i,(f,a) in enumerate(((.3,.35),(.8,.2),(1.9,.10),(4.1,.05),(9,.02)))); flat=(Z<-6.75)&(Z>-13.0); up=np.clip((-Z-13.5)/60,0,1); Y=base+n_*np.where(flat,0,1)*(.6+up*4)+up**1.2*36*(.55+.45*np.sin(X*.055+1.2)+.2*np.sin(X*.17)); Y=np.where(flat,2.98,Y); G=np.stack([X,Y,Z],2)
    dirt=(Y<.55)&(Z>-7); F=w.mat("41602f",GRASS,.95,fr=0); D_=w.mat("8d7655",SOIL,.95,fr=0); i,j=(q.ravel() for q in np.meshgrid(range(419),range(359),indexing="ij")); a=i*360+j; du=np.gradient(G,axis=0); dv=np.gradient(G,axis=1); nn=-np.cross(du,dv); nn/=np.linalg.norm(nn,axis=2,keepdims=True); nn*=np.sign(nn[...,1:2]); mk=dirt[:-1,:-1].ravel(); [w.add(G,nn,np.stack([X,Z],2),np.concatenate([np.c_[a,a+360,a+361][q],np.c_[a,a+361,a+1][q]]),m) for q,m in((mk,D_),(~mk,F))]
    from scipy.interpolate import RegularGridInterpolator as RG; hy=RG((X[:,0],-Z[0]),Y)
    if blades:
        N_=85000; x=g.uniform(-13,13,N_); z=g.uniform(-6.7,-3.35,N_); q=g.random(N_)<.18; z[q]=g.uniform(-22,-13.4,q.sum()); y=hy(np.c_[x,-z]); k=y>.45; k&=~((np.abs(x)<1.5)&(z>-6.8)&(z<-5.2)&(g.random(N_)<.8)); x,y,z=x[k],y[k],z[k]; m=len(x); a_=g.uniform(0,6.3,m); h=g.uniform(.09,.30,m)*np.where(z<-13,1.4,1); wd=g.uniform(.008,.018,m); le=g.uniform(.02,.12,m); b=g.uniform(0,6.3,m); p0=np.c_[x-wd*np.cos(a_),y-.02,z-wd*np.sin(a_)]; p1=np.c_[x+wd*np.cos(a_),y-.02,z+wd*np.sin(a_)]; p2=np.c_[x+le*np.cos(b),y+h,z+le*np.sin(b)]; V=np.stack([p0,p1,p2],1).reshape(-1,3); nr=np.tile([0.,1,.25],(3*m,1)); tri=np.arange(3*m).reshape(-1,3); c_=g.integers(0,4,m)
        for i_,col in enumerate(("5a8a3a","6f9a42","47752f","8aa24e")): w.add(V,nr,V[:,:2],tri[c_==i_],w.mat(col,CLOTH,.9,fr=0))
    w.box((0,2.97,-9.95),(120,.12,4.9),w.mat("43464c",CONC,.85,wear=.8),.02); [w.box((x_,3.034,-9.95),(1.5,.006,.12),w.mat("e8c53e",CLOTH,.7),.002) for x_ in np.arange(-40,40,3.2)]; w.box((0,3.034,-7.75),(120,.006,.10),w.mat("dcdcd6",CLOTH,.7),.002)
    st=w.mat("c9ced3",ro=.30,wear=.9); po=w.mat("9da3a9",ro=.45,wear=1); rf=w.mat("ff6a2a",GLOW,1,em=1.2); zr=-7.12
    for x_ in np.arange(-30,30.1,1.9):
        if abs(x_-.0)<2.0: continue
        w.box((x_,3.32,zr-.13),(.09,.92,.13),po,.01); w.box((x_,3.60,zr-.05),(.08,.22,.08),po,.01); w.bolt((x_,3.60,zr+.045),.018,s); w.box((x_,3.80,zr-.13),(.05,.07,.02),rf,.004)
    beam([(x_,3.60,zr) for x_ in np.linspace(-30,-2.1,60)],st); beam([(x_,3.60,zr) for x_ in np.linspace(2.1,30,60)],st)
    for sx in(-1,1):   # torn ends thrown outward, over the river
        q=np.linspace(0,1,26); beam([(sx*(2.1-.55*k+.10*sin(k*9)),3.60-.55*k**2+.05*sin(k*14),zr+1.75*k**1.35) for k in q][::sx],st,(q*1.1*sx)[::sx]); w.box((sx*1.75,3.16,zr+.05),(.09,.50,.13),po,.01,rot(48,0,sx*-14)); w.box((sx*.9,3.06,zr+.35),(.09,.60,.13),po,.01,rot(78,sx*25,0))
    for _ in range(60): x_=g.uniform(-1.6,1.6); z_=g.uniform(-7.3,-5.2); q=g.uniform(.015,.07); w.ball((x_,float(hy((x_,-z_)))+q*.5,z_),(q,q*.7,q),w.mat("7a6a55",ROCK,.9,fr=0),8)
    for _ in range(150):
        x_,z_=g.uniform(-26,26),g.uniform(-4.6,-2.7); q=g.uniform(.10,.46); w.ball((x_,float(hy((x_,-z_)))+q*.15,z_),(q,q*.65,q*.9),w.mat(g.choice(["7d8186","6c7078","958f84"]),ROCK,.85,fr=0),14)
    for _ in range(130): x_,z_=g.uniform(-38,38),g.uniform(-52,-14.5); pine(x_,float(hy((x_,-z_))),z_,g.uniform(3.4,7.0))
    w.box((-5.2,3.9,-6.95),(.07,1.9,.07),po,.01); w.sign((-5.2,4.62,-6.90),1.0,1.0,lambda k,W_,H_:(k.translate(W_/2,H_/2),k.rotate(pi/4),rr(k,-W_*.33,-H_*.33,W_*.66,H_*.66,W_*.05),k.set_source_rgba(*hx("f6c02c")),k.fill_preserve(),k.set_line_width(W_*.03),k.set_source_rgba(*hx("221a18")),k.stroke(),k.rotate(-pi/4),text(k,"STEEP",0,-H_*.02,H_*.15,"221a18"),text(k,"HILL",0,H_*.16,H_*.17,"221a18")),px=300,wear=.6); return hy
DEEP=((1.5,.75,.55),(.02,.25,.42)); CLR=((.40,.10,.062),(.03,.36,.46))
def duck(c,k=1.):
    y_=w.mat("ffc91f",ro=.16,wear=0,fr=0); 
    with w.push(c,rot(0,200),k): w.ball((0,.035,0),(.052,.036,.066),y_,24); w.ball((0,.085,.030),(.034,.033,.034),y_,24); w.ball((0,.078,.066),(.017,.007,.018),w.mat("f0601a",ro=.2,wear=0,fr=0),14); [w.ball((q*.017,.095,.056),(.006,.008,.005),w.mat("141414",ro=.05,wear=0,fr=0),10) for q in(-1,1)]; w.ball((0,.052,-.062),(.018,.014,.022),y_,14)
def phone(c,R,cl,k=1.):
    def scr(kk,A,B):
        g=cr.LinearGradient(0,0,0,B); g.add_color_stop_rgba(0,*hx("1d2b4d")); g.add_color_stop_rgba(1,*hx("0c1224")); kk.set_source(g); kk.paint(); text(kk,"17:42",A*.18,B*.065,B*.036,"ffffff","Fira Sans",True); text(kk,"Calling",A/2,B*.20,B*.045,"9fb6e8","Fira Sans",True); text(kk,"911",A/2,B*.36,B*.17,"ffffff","Fira Sans",True); text(kk,cl,A/2,B*.45,B*.055,"ff7a6a","Fira Sans",True)
        for i in range(6): x,y=A*(.22+.28*(i%3)),B*(.57+.13*(i//3)); kk.arc(x,y,A*.09,0,6.3); kk.set_source_rgba(1,1,1,.16); kk.fill()
        kk.arc(A/2,B*.89,A*.12,0,6.3); kk.set_source_rgba(*hx("ef3b30")); kk.fill(); rr(kk,A*.44,B*.88,A*.12,B*.022,3); kk.set_source_rgb(1,1,1); kk.fill()
    with w.push(c,R,k): w.box((0,0,0),(.176,.352,.020),w.mat("20242e",ro=.10,wear=0,fr=0),.010,k=4); w.sign((0,0,.0108),.160,.334,scr,px=900,wear=0,em=1.5,ro=.1); w.box((.090,.05,0),(.004,.05,.010),s,.002)
def bubbles(c,n,hh,sp,seed=4,sz=(.006,.034)):
    q=np.random.default_rng(seed); m=w.mat("e8fbff",PAINT,.05,wear=0,fr=0)
    for i in range(n): t=q.random(); r_=q.uniform(*sz)*(.6+t*.7); w.ball((c[0]+q.normal(0,sp*(.3+t)),c[1]+t*hh,c[2]+q.normal(0,sp*(.3+t))),(r_,r_*.8,r_),m,8)
def rays(u,k0=.30):
    def f(k):
        for i,x in enumerate((.10,.27,.42,.60,.78,.93)): g=cr.LinearGradient(0,0,0,H*.8); g.add_color_stop_rgba(0,.75,1,.98,k0-.03*(i%3)); g.add_color_stop_rgba(1,.6,1,1,0); k.set_source(g); k.move_to(W*(x-.03),0); k.line_to(W*(x+.045),0); k.line_to(W*(x+.02+(x-.5)*.35),H*.85); k.line_to(W*(x-.12+(x-.5)*.35),H*.85); k.close_path(); k.fill()
    t_=np.zeros_like(u); sprite(t_,f,0,0,W,H); return np.ascontiguousarray((255-((255-u.astype("f4"))*(1-cv2.GaussianBlur(t_,(0,0),W/45)/255))).astype("u1"))
SUN=look(sun=(.35,.60,.70),sc=(8.2,7.4,6.2))
if N==1:
    world(); river(0,3,60); bed(-3.8); p=(-.05,2.02,-4.35); R=rot(0,17)@rot(15,0,-6); RC.car(w,p,R); water(*DEEP); g=np.random.default_rng(1)
    for i in range(120): q=np.array((g.normal(0,1.2),g.uniform(1.2,3.6),g.uniform(-5.6,-.8))); w.box(q,g.uniform(.01,.09,3)*np.array((1,.6,1)),w.mat(g.choice(["c9ced3","7a6a55","26282c","8d1420","dfe9ee"]),ro=.4),.004,rot(*g.uniform(0,360,3)))
    c=Cam((5.9,1.75,5.2),(.15,2.35,-4.5),43,0,9); u,dep=shoot(c,SUN,1.05); man(u,dep,c,drv(p,R,-.09),spin(lap(P("hero",**scared)),-.10),bias=.26)
    def dust(k):
        q=np.random.default_rng(5)
        for i in range(60): X,Y,kk,_=c.proj((q.normal(0,1.5),q.uniform(2.6,4.0),q.uniform(-7.6,-6.2)),W,H); r_=kk*q.uniform(.25,.7); g_=cr.RadialGradient(X,Y,0,X,Y,r_); g_.add_color_stop_rgba(0,.80,.73,.62,.16); g_.add_color_stop_rgba(1,.8,.73,.62,0); k.set_source(g_); k.arc(X,Y,r_,0,6.3); k.fill()
    t_=u.copy(); sprite(t_,dust,0,0,W,H); u=np.ascontiguousarray(np.where((dep>11.2)[...,None],t_,u)); cap(u,"if your car")
if N==2:
    car_=w.mat("33363d",CLOTH,.95,fr=0); mat_=w.mat("1c1d21",CLOTH,.85,fr=0); pl=w.mat("40444c",CLOTH,.7,fr=0); bk=w.mat("17181b",ro=.4,wear=0,fr=0); ch=w.mat("dfe3e8",STEEL,.14,1); water(lev=-999)
    z=np.linspace(-1.0,1.25,60); y=np.where(z<.45,0,(z-.45)**1.5*1.15); X,Z=np.meshgrid(np.linspace(-1.1,1.1,60),z); Y=np.repeat(y[:,None],60,1)+.004*np.sin(X*40)*np.sin(Z*33); w.grid(np.stack([X,Y,Z],2),car_,flip=True)
    w.box((.02,.022,.0),(.86,.03,.86),mat_,.012); [w.box((.02,.040,-.36+i*.06),(.78,.010,.022),mat_,.004) for i in range(13)]; w.box((-.95,.45,.2),(.34,.95,2.4),pl,.08,k=4); w.box((.98,.45,.2),(.20,.95,2.4),w.mat("a8794f",CLOTH,.7,fr=0),.05,k=4); w.box((.885,.62,.0),(.03,.10,.8),pl,.02)
    pillow(w,(0,1.02,.62),(2.0,.30,.70),pl,e=.35); w.tube([(-.75,.875,.46),(.75,.875,.46)],.008,ch,8); w.tube([(.0,.86,.62),(.0,.72,.80),(.02,.62,.98)],.030,bk,12); [w.tube([(q,.86,.72),(q+.05,.66,.84),(q+.02,.55,1.0)],.010,w.mat(c_,CLOTH,.6,fr=0),8) for q,c_ in((.32,"c8392b"),(.36,"e8b33a"),(.40,"3a6fc8"))]
    BX,BY,BZ=.16,.115,.50
    w.box((BX,BY,BZ),(.200,.135,.030),bk,.012,rot(-52),k=4); [w.box((BX,BY+(i-2)*.021+.012,BZ-.016+(i-2)*.018),(.172,.010,.012),w.mat("55585f",CLOTH,.8,fr=0),.003,rot(-52),k=2) for i in range(5)]; w.tube([(BX,BY+.02,BZ+.03),(BX+.01,.34,.78),(BX,.86,.86)],.020,ch,12); w.torus(.110,.006,ch,(BX,BY,BZ-.002),rot(-52),40,8) if 0 else None
    w.box((-.24,.30,.66),(.150,.110,.028),bk,.012,rot(-46),k=4); w.tube([(-.24,.32,.69),(-.24,.86,.82)],.018,ch,12); w.box((.50,.24,.60),(.105,.27,.030),bk,.012,rot(-48),k=4); w.tube([(.50,.26,.64),(.50,.86,.86)],.015,ch,12)
    w.lamp((.1,1.5,-.6),.9,.5,"fff0dc",13,rot(60)); w.lamp((-.6,.86,.35),.4,.12,"ff4030",10,rot(90)); w.lamp((.70,.80,.30),.3,.12,"9fd0ff",9,rot(90))
    c=Cam((.13,1.12,-.80),(.13,.30,.50),56,0,1.5); u,dep=shoot(c,look(sun=(.2,.9,-.4),sc=(5,4.6,4)),1.75)
    def leg(k):
        X,Y,kk,_=c.proj((BX,BY+.05,BZ-.05),W,H); k.set_line_cap(cr.LINE_CAP_ROUND); k.set_source_rgba(*hx(INK)); k.set_line_width(.050*kk); k.move_to(X+.01*kk,Y-.02*kk); k.curve_to(X+.02*kk,Y+.15*kk,X+.10*kk,Y+.30*kk,X+.20*kk,Y+.9*kk); k.stroke(); k.save(); k.translate(X,Y); k.rotate(.08); k.move_to(-.062*kk,.105*kk); k.curve_to(-.095*kk,.0,-.080*kk,-.125*kk,.0,-.135*kk); k.curve_to(.080*kk,-.125*kk,.095*kk,.0,.062*kk,.105*kk); k.curve_to(.03*kk,.125*kk,-.03*kk,.125*kk,-.062*kk,.105*kk); k.close_path(); g=cr.LinearGradient(-.08*kk,-.12*kk,.08*kk,.10*kk); g.add_color_stop_rgba(0,*hx("8a5a78")); g.add_color_stop_rgba(1,*hx("3f2638")); k.set_source(g); k.fill_preserve(); k.set_line_width(.020*kk); k.set_source_rgba(*hx(INK)); k.stroke()
        k.move_to(-.055*kk,-.080*kk); k.curve_to(-.03*kk,-.060*kk,.03*kk,-.060*kk,.055*kk,-.080*kk); k.set_line_width(.010*kk); k.stroke()
        for i in range(4): k.move_to(-.034*kk,(-.045+i*.030)*kk); k.line_to(.034*kk,(-.037+i*.030)*kk); k.set_line_width(.011*kk); k.set_source_rgba(1,.95,.88,1); k.stroke()
        k.restore()
    sprite(u,leg,0,0,W,H); cap(u,"nothing",.80)
if N==3:
    world(); p=(0,-.50,0); R=rot(0,30)@rot(15,0,5)
    ring=lambda X,Z:(lambda r_:.17*np.exp(-((r_-3.9)/.5)**2)+.07*np.exp(-((r_-5.4)/.5)**2))(np.sqrt(X**2+(Z-.6)**2))
    def fm(X,Z): q=np.stack([X,np.zeros_like(X),Z],-1)@R/KS; a=np.abs(q[...,0])/1.15; b=np.abs(q[...,2]-.35)/2.45; return np.clip(1.55-np.maximum(a,b)*.95,0,.85)
    river(0,0,60,fm,hol(p,R),1.2,800,ring); bed(-4); RC.car(w,p,R,level=0.); water(*DEEP); f=R@(KS*np.array((0,.5,1.9))); splash((f[0],0,f[2],1,1),4200,2.2,3.3,3,.62,.75); splash((0,0,0,1.25,1.9),2600,1.2,1.7,4,.5,1.0); sheet_((f[0],0,f[2]),1.25,1.0,.70,6); sheet_((f[0]*.6,0,f[2]*.6),1.75,1.6,.5,9)
    c=Cam((5.2,2.1,7.2),(.35,.95,.45),42,0,8); u,dep=shoot(c,SUN,1.05,ink=.08); man(u,dep,c,drv(p,R,-.09),spin(lap(P("hero",**{**scared,"turn":.35,"gaze":(.3,-.5)})),-.06),bias=.24); q=np.random.default_rng(3)
    def mist(k):
        for i in range(60):
            a=q.uniform(0,2*pi); X,Y,kk,_=c.proj((f[0]*.9+1.9*cos(a)*q.uniform(.5,1),q.uniform(0,.9),f[2]*.9+1.6*sin(a)*q.uniform(.5,1)),W,H); r_=kk*q.uniform(.15,.45); g=cr.RadialGradient(X,Y,0,X,Y,r_); g.add_color_stop_rgba(0,1,1,1,.22); g.add_color_stop_rgba(1,1,1,1,0); k.set_source(g); k.arc(X,Y,r_,0,6.3); k.fill()
    sprite(u,mist,0,0,W,H); cap(u,"nose first")
def cabin(lv,inner=None,pitch=5):   # lv: outside water height in car metres
    p=(0,-lv*KS,0); R=rot(pitch); world(False); river(0,0,60,None,hol(p,R),.55,800); bed(-4.5); RC.car(w,p,R,bag=True,crack=False,level=0.03,level_in=None if inner is None else (inner-lv)*KS); water(*CLR); w.lamp(pt(p,R,(-.15,1.42,.18)),.55,.22,"fff0dc",5,rot(75)); w.lamp(pt(p,R,(-.30,1.10,.95)),.4,.25,"ffffff",3.5,rot(-10)); return p,R
if N in(4,7):
    IN_=None if N==4 else .93; p,R=cabin(.90 if N==4 else 1.13,IN_)
    if IN_:
        X,Z=np.meshgrid(np.linspace(-.86,.86,170)*KS,np.linspace(-1.85,1.0,240)*KS,indexing="ij"); y0=(IN_-1.13)*KS; Y=y0+.012*np.sin(X*9+Z*4)+.008*np.sin(X*17-Z*13); G=np.stack([X,Y,Z],2); q=inside((G.reshape(-1,3)-np.array(p))@R/KS).reshape(X.shape); q&=~((Z/KS>.50)&(((G-np.array(p))@R/KS)[...,1]<1.0)); i,j=(a_.ravel() for a_ in np.meshgrid(range(169),range(239),indexing="ij")); a=i*240+j; k_=q[:-1,:-1].ravel(); n_=np.zeros_like(G); n_[...,1]=1; w.add(G,n_,np.stack([X,Z],2),np.concatenate([np.c_[a,a+1,a+241][k_],np.c_[a,a+241,a+240][k_]]),w.mat("2a8fa0",WATER,.02,wear=0,fr=0)); duck((pt(p,R,(.02,0,.14))[0],y0-.01,pt(p,R,(0,1,.14))[2]),1.6)
    else: duck(pt(p,R,(.0,1.035,.60)),1.35)
    c=Cam(pt(p,R,(-.40,1.30,.98)),pt(p,R,(.36,1.04,-.25)),66,0,1.5); u,dep=shoot(c,SUN,1.35)
    if N==4: dr=P("hero_car",turn=-.25,mouth="smile",brow=.5,lift=.4,lids=.35,gaze=(-.3,-.1),sweat=1,hl=(-.34,-.20),hr=(.34,-.22))
    else: dr=P("hero_car",turn=-.25,mouth="teeth",brow=1,lift=.9,eyes="wide",gaze=(-.5,-.6),sweat=1,hl=(-.42,.10),hr=(.42,.12))
    yq=np.arange(H)[:,None]/H; man(u,np.where((yq<(.556 if N==4 else .553)),9e3,dep).astype('f4'),c,drv(p,R),lap(dr),bias=.22); cap(u,"it floats" if N==4 else "don\u2019t wait")
if N==5:
    p,R=cabin(.92); q=pt(p,R,(.10,1.13,.52)); phone(q,rot(-10,-14,5),"00:41",.95); e=pt(p,R,(-.05,1.20,1.03)); c=Cam(e,pt(p,R,(.22,1.10,.0)),52,0,1); u,dep=shoot(c,SUN,1.3); zq=(np.array(q)-c.eye)@c.f; bl=u.copy(); man(bl,dep,c,drv(p,R),lap(P("hero_car",turn=-.3,mouth="flat",brow=.4,lift=.5,gaze=(-.75,-.2),sweat=1,hl=(-.36,.0),hr=(.2,-.1))),bias=.2); soft=cv2.GaussianBlur(bl,(0,0),W/260); m=(np.abs(dep-zq)<.13)&(dep<.95*zq+.09); m=cv2.morphologyEx(m.astype("u1"),cv2.MORPH_CLOSE,np.ones((5,5),"u1"))>0; u=np.ascontiguousarray(np.where(m[...,None],u,soft))
    def hand(k):
        X,Y,kk,_=c.proj(tuple(np.array(q)+np.array((.055,-.165,.03))),W,H); k.set_line_cap(cr.LINE_CAP_ROUND); k.set_source_rgba(*hx(INK)); k.set_line_width(.030*kk); k.move_to(X+.01*kk,Y+.02*kk); k.curve_to(X+.04*kk,Y+.10*kk,X+.07*kk,Y+.2*kk,X+.13*kk,Y+.5*kk); k.stroke(); k.save(); k.translate(X,Y); k.rotate(-.5); k.scale(1.3,1); k.arc(0,0,.030*kk,0,6.3); k.restore(); k.fill()
    sprite(u,hand,0,0,W,H); cap(u,"one minute",.80)
if N==6:
    lv=1.12; xf=.60*KS; p=(0,-lv*KS,0); R=rot(6); bed(-5.4); river(-30,0,60,None,lambda c:(c[:,0]>xf)|hol(p,R)(c),.6,800)
    Z,T=np.meshgrid(np.linspace(-9,9,700),np.linspace(0,1,260),indexing="ij"); top=wsurf(np.full_like(Z,xf),Z,.6); Y=top-(1-T)*5.6; Q=np.stack([np.full_like(Z,xf),Y,Z],-1); i,j=(q.ravel() for q in np.meshgrid(range(699),range(259),indexing="ij")); a=i*260+j; F=np.concatenate([np.c_[a,a+260,a+261],np.c_[a,a+261,a+1]]); C=(Q.reshape(-1,3)[F].mean(1)-np.array(p))@R/KS; C[:,0]=0; w.add(Q,np.broadcast_to([1.,0,0],Q.shape),np.stack([Z,Y],-1),F[~inside(C)],w.mat("2a8fa0",WATER,.02,wear=0,fr=0)); RC.car(w,p,R,cut=True,level=0.); water(*CLR,0,1.,0)
    w.lamp(pt(p,R,(.75,1.35,-.1)),.9,.3,"fff0dc",3,rot(60,90)); c=Cam((9.0,.15,-.42),(0,-.45,-.42),44,0,8); u,dep=shoot(c,look(sun=(.60,.70,.25)),1.12); man(u,None,c,drv(p,R),lap(P("hero_car",turn=.45,mouth="teeth",brow=1,lift=.8,eyes="wide",gaze=(.5,-.6),sweat=1,hl=(-.30,-.30),hr=(.42,.02))))
    def ann(k):
        A=[c.proj(pt(p,R,(.60,.62,z)),W,H)[:2] for z in(.72,-1.75)]; x0,x1=sorted((A[0][0],A[1][0])); y=(A[0][1]+A[1][1])/2; B=[c.proj(pt(p,R,(.60,.29,z)),W,H)[:2] for z in(.72,-1.75)]; B.sort(); k.move_to(x0,y)
        for i in range(8): k.curve_to(x0+(x1-x0)*(i+.33)/8,y-W*.008,x0+(x1-x0)*(i+.66)/8,y+W*.008,x0+(x1-x0)*(i+1)/8,y)
        k.line_to(*B[1]); k.line_to(*B[0]); k.close_path(); k.set_source_rgba(.10,.60,.68,.55); k.fill_preserve(); k.set_line_width(W*.006); k.set_source_rgba(.92,1,1,.95); k.stroke()
        def arrow(x,y,a,l):
            k.save(); k.translate(x,y); k.rotate(a); h=W*.018; k.move_to(-l,-h*.55); k.line_to(-h*1.7,-h*.55); k.line_to(-h*1.7,-h*1.4); k.line_to(0,0); k.line_to(-h*1.7,h*1.4); k.line_to(-h*1.7,h*.55); k.line_to(-l,h*.55); k.close_path(); k.set_source_rgba(1,1,1,.95); k.fill_preserve(); k.set_line_width(W*.007); k.set_line_join(cr.LINE_JOIN_ROUND); k.set_source_rgba(*hx(INK)); k.stroke(); k.restore()
        for z in(1.3,.45,-.4,-1.25): X,Y=c.proj(pt(p,R,(.60,.10,z)),W,H)[:2]; arrow(X,Y,-pi/2,W*.085)
    sprite(u,ann,0,0,W,H); cap(u,"it won\u2019t move",.84)
if N==8:
    bed(-7.4); river(0,0,60,None,None,1.0,700); p=(-.75,-6.35,-3.2); R=rot(0,40)@rot(20,0,-9); RC.car(w,p,R,winopen=True); water((.17,.045,.030),(.015,.20,.33)); bubbles(pt(p,R,(.6,1.2,.1)),700,4.4,.5); c=Cam((1.5,-4.5,5.2),(.05,-4.25,-2.6),49,0,7); u,dep=shoot(c,look(sun=(.15,.90,.25),sc=(17,15,12)),1.7,1.2); u=rays(u)
    man(u,None,c,(1.05,-4.75,-.7),spin(P("hero",turn=.1,mouth="o",brow=.4,lift=.6,eyes="wide",gaze=(.1,.9),hl=(-.18,.50),hr=(.24,.52),fl=(-.20,.12),fr=(.13,-.04)),.22),None,(.88,.98,1.0)); cap(u,"swim up",.80)
if N==9:
    bed(-3.0); river(0,0,60,None,None,1.0,600); water((.20,.055,.036),(.015,.20,.33)); Y0=-2.52; phone((-.12,Y0+.10,0),rot(-62,10,14),"00:59",2.0); bubbles((-.10,Y0+.2,.0),26,1.4,.05,9,(.008,.022)); g=np.random.default_rng(6); [w.ball((g.uniform(-1.6,1.6),Y0-.02,g.uniform(-1.4,.7)),(lambda q:(q,q*.6,q))(g.uniform(.03,.16)),w.mat(g.choice(["8a8a7a","6f7f7a","a09880"]),ROCK,.8,fr=0),14) for _ in range(34)]; w.lamp((-.12,Y0+2.6,.9),.5,.5,"9fc4ff",9,rot(80))
    c=Cam((.10,Y0+1.05,2.7),(.05,Y0+.55,0),40,0,2.6); u,dep=shoot(c,look(sun=(.15,.90,.25),sc=(15,13,11)),1.55,1.2); u=rays(u,.22)
    def fish(k):
        X,Y,kk,_=c.proj((.30,Y0+.80,.1),W,H); k.translate(X,Y); k.scale(kk*.80,kk*.80); k.rotate(-.28); k.set_line_join(cr.LINE_JOIN_ROUND); ol=lambda q=.022:(k.set_line_width(q),k.set_source_rgba(*hx(INK)),k.stroke())
        def fill(a,b,x0,y0,x1,y1): g=cr.LinearGradient(x0,y0,x1,y1); g.add_color_stop_rgba(0,*hx(a)); g.add_color_stop_rgba(1,*hx(b)); k.set_source(g); k.fill_preserve()
        k.move_to(.30,.0); k.curve_to(.40,-.05,.50,-.20,.60,-.20); k.curve_to(.53,-.06,.53,.06,.60,.19); k.curve_to(.50,.17,.40,.05,.30,.0); k.close_path(); fill("f3b43a","d77a1c",.3,-.2,.6,.2); ol()
        k.move_to(-.08,-.17); k.curve_to(.0,-.34,.16,-.34,.24,-.12); k.close_path(); fill("f3b43a","d77a1c",0,-.3,.1,-.1); ol()
        def b(): k.move_to(-.36,.02); k.curve_to(-.30,-.22,.10,-.26,.34,-.03); k.curve_to(.36,0,.36,.02,.34,.04); k.curve_to(.10,.27,-.28,.24,-.36,.02); k.close_path()
        b(); fill("4fae7a","e9f0b0",0,-.22,0,.22); k.save(); b(); k.clip()
        for i in range(5): k.move_to(-.02+i*.075,-.26); k.curve_to(.02+i*.075,-.12,.02+i*.075,-.04,-.01+i*.075,.05); k.set_line_width(.026); k.set_source_rgba(*hx("2b6b52",.75)); k.stroke()
        for i in range(7):
            for j in range(4): k.arc(-.03+i*.055+(j%2)*.027,-.02+j*.05,.026,-.9,.9); k.set_line_width(.006); k.set_source_rgba(*hx("2b6b52",.45)); k.stroke()
        k.restore(); b(); ol(.026); k.arc(-.20,-.045,.078,0,6.3); k.set_source_rgb(1,1,1); k.fill_preserve(); ol(.018); k.arc(-.225,-.018,.034,0,6.3); k.set_source_rgba(*hx(INK)); k.fill(); k.arc(-.235,-.030,.011,0,6.3); k.set_source_rgb(1,1,1); k.fill(); k.move_to(-.345,.055); k.curve_to(-.30,.075,-.28,.075,-.25,.060); ol(.016); k.move_to(-.03,.05); k.curve_to(.08,.05,.11,.13,.05,.17); k.curve_to(.0,.15,-.03,.11,-.03,.05); k.close_path(); fill("f3b43a","d77a1c",0,.05,0,.17); ol(.016)
    sprite(u,fish,0,0,W,H); cap(u,"let the fish answer",.84)
cv2.imwrite(ARG[4],u[...,::-1])
