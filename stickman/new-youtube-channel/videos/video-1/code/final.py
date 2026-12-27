"""Don't Grab Your Phone, the whole film in 15 frames. python3 final.py N W H SPP OUT"""
import sys; ARG=sys.argv[1:]; q_=open("sink.py").read(); q_=q_[:q_.index("\nif N==1:")+1]; exec(q_); import hair4; from nature import *; from realcar import car as rcar
CY=.815
def cap(u,t,y=None):
    def dr(c): c.select_font_face("Archivo Black"); c.set_font_size(W*.062); e=c.text_extents(t); c.move_to(W/2-e[2]/2-e[0],H*CY); c.text_path(t); c.set_line_join(cr.LINE_JOIN_ROUND); c.set_line_width(W*.016); c.set_source_rgb(.04,.04,.06); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.fill()
    sprite(u,dr,0,H*(CY-.08),W,H*(CY+.05))
SH_=float(RS[np.argmin(np.linalg.norm(RP+RN*2.75-HIT,axis=1))])
def rails(broken=True):
    st=w.mat("c9ced3",ro=.30,wear=.9,fr=0); po=w.mat("8f959b",ro=.45,wear=1,fr=0); rf=w.mat("ff6a2a",GLOW,1,em=1.2); s=STL(w); O=3.15; gap=2.15
    def yaw(v): i=np.argmin(abs(RS-v)); return math.degrees(math.atan2(RN[i,0],RN[i,1]))
    for v in np.arange(-34,52,1.9):
        if broken and abs(v-SH_)<gap: continue
        with w.push(rpt(v,O),rot(0,yaw(v))): w.box((0,.33,.12),(.09,.92,.13),po,.01); w.box((0,.62,.04),(.08,.22,.08),po,.01); w.bolt((0,.62,-.05),.018,s); w.box((0,.82,.12),(.05,.07,.02),rf,.004)
    pth=lambda a,b,n:[rpt(v,O,.62) for v in np.linspace(a,b,n)]
    if not broken: beam(pth(-34,52,200),st)
    else:
        beam(pth(-34,SH_-gap,90),st); beam(pth(SH_+gap,52,120),st); U=np.array([UD[0],0,UD[1]])
        for sg in(-1,1):
            q=np.linspace(0,1,26); b0=rpt(SH_+sg*gap,O,.62); t_=rpt(SH_+sg*(gap-.6),O,.62)-b0; beam([tuple(b0+t_*k*.8+U*1.9*k**1.3+np.array((0,-.40*k**2+.05*sin(k*14),0))) for k in q][::sg],st,(q*1.1*sg)[::sg])
            for v,ti,u_ in((1.45,48,.1),(.6,78,.45)):
                with w.push(rpt(SH_+sg*v,O,.12)+U*u_,rot(0,25)): w.box((0,0,0),(.09,.60,.13),po,.01,rot(ti,0,sg*-14))
        g=np.random.default_rng(3); [w.ball(rpt(SH_+g.uniform(-1.8,1.8),g.uniform(1.6,3.3),.05),(lambda v:(v,v*.6,v))(g.uniform(.012,.05)),w.mat("6d675c",ROCK,.9,fr=0),7) for _ in range(90)]
    for v in(((SH_-5.2,) if not broken else ())+(SH_+3.6,)*(N not in(2,4))+(SH_+7.4,SH_+11.2,SH_+15.)):   # black and yellow bend arrows
        def ch(k,A,B): k.set_source_rgba(*hx("f6c02c")); k.paint(); k.set_source_rgba(*hx("17181b")); k.move_to(A*.75,B*.06); k.line_to(A*.18,B*.5); k.line_to(A*.75,B*.94); k.line_to(A*.95,B*.94); k.line_to(A*.42,B*.5); k.line_to(A*.95,B*.06); k.close_path(); k.fill()
        with w.push(rpt(v,O+.45),rot(0,yaw(v)+180)): w.box((0,.75,-.03),(.06,1.9,.06),po,.01); w.box((0,1.45,0),(.62,.74,.02),po,.01); w.sign((0,1.45,.012),.60,.72,ch,px=240,wear=.5)
def sgn():
    v=-13.; i=np.argmin(abs(RS-v)); a=math.degrees(math.atan2(-RD[i,0],-RD[i,1]))
    with w.push(rpt(v,-3.75),rot(0,a)):
        w.box((0,1.1,0),(.07,2.5,.07),w.mat("8f959b",ro=.45,wear=1,fr=0),.01)
        def d(k,A,B): k.translate(A/2,B/2); k.save(); k.rotate(pi/4); rr(k,-A*.33,-B*.33,A*.66,B*.66,A*.05); k.set_source_rgba(*hx("f6c02c")); k.fill_preserve(); k.set_line_width(A*.03); k.set_source_rgba(*hx("221a18")); k.stroke(); k.restore(); k.set_line_width(A*.075); k.set_source_rgba(*hx("221a18")); k.move_to(A*.12,B*.24); k.line_to(A*.12,B*.02); k.curve_to(A*.12,-B*.12,A*.02,-B*.14,-A*.10,-B*.14); k.stroke(); k.move_to(-A*.24,-B*.14); k.line_to(-A*.08,-B*.25); k.line_to(-A*.08,-B*.03); k.close_path(); k.fill()
        w.sign((0,2.05,.05),1.15,1.15,d,px=300,wear=.5); w.sign((0,1.32,.05),.62,.34,plate([("15 MPH",.60)],"f6c02c","221a18"),px=160,wear=.5)
def on_road(d_,side=0.,up_=.05): v=HIT-UD*d_; n_=np.array([UD[1],-UD[0]])*side; return (v[0]+n_[0],float(np.interp(math.sqrt(RO**2-RC_**2)*0+ (SH_-d_),RS,RY))+up_,v[1]+n_[1])
UP=None
def debris(c,sp,n,seed=1):
    g=np.random.default_rng(seed)
    for i in range(n): q=np.array(c)+g.normal(0,1,3)*np.array(sp); w.box(q,g.uniform(.01,.085,3)*np.array((1,.6,1)),w.mat(g.choice(["c9ced3","6d675c","26282c","8d1420","dfe9ee"]),ro=.4,fr=0),.004,rot(*g.uniform(0,360,3)))
def puff(u,c,cen,sp,n,col,al,rng_=(.25,.7),seed=5,mask=None):
    t_=u.copy()
    def f(k):
        q=np.random.default_rng(seed)
        for i in range(n): X,Y,kk,_=c.proj(tuple(np.array(cen)+q.normal(0,1,3)*np.array(sp)),W,H); r_=kk*q.uniform(*rng_); g_=cr.RadialGradient(X,Y,0,X,Y,r_); g_.add_color_stop_rgba(0,*col,al); g_.add_color_stop_rgba(1,*col,0); k.set_source(g_); k.arc(X,Y,r_,0,6.3); k.fill()
    sprite(t_,f,0,0,W,H); return np.ascontiguousarray(t_ if mask is None else np.where(mask[...,None],t_,u))
def hole(p,R): return hol(p,R)
def phone(c,R,cl,k=1.):
    A,B=900,1920
    def scr(kk,A,B):
        g=cr.LinearGradient(0,0,A*.4,B)
        for t,c_ in((0,"27406f"),(.5,"17223f"),(1,"0a0f1e")): g.add_color_stop_rgba(t,*hx(c_))
        kk.set_source(g); kk.paint(); fs="Fira Sans"; text(kk,"17:42",A*.15,B*.047,B*.027,"ffffff",fs,True)
        for i in range(4): kk.rectangle(A*(.72+i*.022),B*(.046-.005*(i+1)),A*.015,B*.005*(i+1)); kk.set_source_rgba(1,1,1,1 if i<1 else .35); kk.fill()
        rr(kk,A*.835,B*.030,A*.085,B*.018,B*.004); kk.set_line_width(B*.0018); kk.set_source_rgb(1,1,1); kk.stroke(); kk.rectangle(A*.842,B*.0335,A*.016,B*.011); kk.set_source_rgba(*hx("ff4b3e")); kk.fill(); kk.arc(A/2,B*.036,A*.028,0,6.3); kk.set_source_rgb(0,0,0); kk.fill(); kk.arc(A/2+A*.006,B*.034,A*.008,0,6.3); kk.set_source_rgba(.3,.4,.7,1); kk.fill()
        kk.arc(A/2,B*.165,A*.125,0,6.3); kk.set_source_rgba(*hx("d8322a")); kk.fill(); text(kk,"SOS",A/2,B*.180,B*.044,"ffffff","Archivo Black"); text(kk,"Emergency",A/2,B*.285,B*.036,"cdd9f5",fs,True); text(kk,"911",A/2,B*.405,B*.125,"ffffff",fs,True); text(kk,"Calling…  "+cl,A/2,B*.455,B*.030,"ff8a78",fs,True)
        for i,(n1,ic) in enumerate((("mute","M"),("keypad","K"),("speaker","S"),("add call","+"),("video","V"),("contacts","C"))):
            x,y=A*(.22+.28*(i%3)),B*(.565+.125*(i//3)); r=A*.088; kk.arc(x,y,r,0,6.3); kk.set_source_rgba(1,1,1,.17); kk.fill(); kk.set_source_rgb(1,1,1); kk.set_line_width(A*.010); kk.set_line_cap(cr.LINE_CAP_ROUND)
            if ic=="M": rr(kk,x-r*.17,y-r*.45,r*.34,r*.55,r*.17); kk.fill(); kk.arc(x,y-r*.05,r*.32,0,pi); kk.stroke(); kk.move_to(x,y+r*.27); kk.line_to(x,y+r*.45); kk.stroke()
            elif ic=="K": [ (kk.arc(x+(a-1)*r*.30,y+(b-1)*r*.30,r*.085,0,6.3),kk.fill()) for a in range(3) for b in range(3)]
            elif ic=="S": kk.move_to(x-r*.42,y-r*.14); kk.line_to(x-r*.20,y-r*.14); kk.line_to(x+r*.04,y-r*.36); kk.line_to(x+r*.04,y+r*.36); kk.line_to(x-r*.20,y+r*.14); kk.line_to(x-r*.42,y+r*.14); kk.close_path(); kk.fill(); [ (kk.new_sub_path(),kk.arc(x+r*.06,y,r*q,-.7,.7),kk.stroke()) for q in(.24,.42)]
            elif ic=="+": kk.move_to(x-r*.35,y); kk.line_to(x+r*.35,y); kk.move_to(x,y-r*.35); kk.line_to(x,y+r*.35); kk.stroke()
            elif ic=="V": rr(kk,x-r*.45,y-r*.25,r*.58,r*.50,r*.08); kk.fill(); kk.move_to(x+r*.18,y); kk.line_to(x+r*.46,y-r*.22); kk.line_to(x+r*.46,y+r*.22); kk.close_path(); kk.fill()
            else: kk.arc(x,y-r*.17,r*.19,0,6.3); kk.fill(); kk.arc(x,y+r*.42,r*.36,pi,2*pi); kk.fill()
            text(kk,n1,x,y+r*1.42,B*.0165,"c4cfe8",fs)
        kk.arc(A/2,B*.865,A*.105,0,6.3); kk.set_source_rgba(*hx("ef3b30")); kk.fill(); kk.save(); kk.translate(A/2,B*.868); kk.rotate(2.36); rr(kk,-A*.048,-A*.012,A*.096,A*.024,A*.010); kk.set_source_rgb(1,1,1); kk.fill(); rr(kk,-A*.052,-A*.012,A*.030,A*.046,A*.009); kk.fill(); rr(kk,A*.022,-A*.012,A*.030,A*.046,A*.009); kk.fill(); kk.restore(); rr(kk,A*.33,B*.965,A*.34,B*.004,3); kk.set_source_rgba(1,1,1,.8); kk.fill()
        g_=np.random.default_rng(4); kk.set_source_rgba(1,1,1,.55); 
        for i in range(9): a=.35+i*.17; x,y=A*.98,B*.02; kk.move_to(x,y); [ (lambda q_:kk.line_to(x-A*.09*q_*cos(a+g_.uniform(-.12,.12)),y+A*.13*q_*sin(a+g_.uniform(-.12,.12))))(q) for q in range(1,4+int(3*g_.random()))]; kk.set_line_width(2.2); kk.stroke()
    ss_=STL(w,.18)
    with w.push(c,R,k):
        w.box((0,0,-.002),(.182,.360,.022),w.mat("20262f",CLOTH,.55,fr=0),.011,k=4); w.box((0,0,.004),(.174,.352,.014),ss_,.007,k=4); w.box((0,0,.0085),(.170,.348,.008),w.mat("07080b",ro=.04,wear=0,fr=0),.004,k=4); w.sign((0,0,.0129),.160,.338,scr,px=1500,wear=0,em=1.35,ro=.05); w.box((.0925,.065,.002),(.004,.040,.009),ss_,.002); [w.box((-.0925,y_,.002),(.004,.026,.009),ss_,.002) for y_ in(.075,.040)]
        g=np.random.default_rng(12); [w.ball((g.uniform(-.078,.078),g.uniform(-.165,.165),.0128),(lambda v:(v,v*g.uniform(.9,1.3),v*.45))(.0012+.0042*g.random()**2),w.mat("ffffff",GLASS,.02,wear=0,fr=0) if 0 else w.mat("cfe6fb",GLOW,1,em=.55),10) for _ in range(34)]
def bed(y=-3.4): return riverbed(w,y)
def finger(u,c,tip,elbow,th=.040,r=.036):
    X,Y,k,_=c.proj(tip,W,H); X2,Y2,_,_=c.proj(elbow,W,H)
    def f(q): q.set_line_cap(cr.LINE_CAP_ROUND); q.set_source_rgba(*hx(INK)); q.set_line_width(th*k); q.move_to(X,Y); q.curve_to(X+(X2-X)*.25,Y+(Y2-Y)*.05,X+(X2-X)*.6,Y+(Y2-Y)*.35,X2,Y2); q.stroke(); q.arc(X,Y,r*k,0,6.3); q.fill()
    sprite(u,f,0,0,W,H)
if N in(1,2,4,5,8):
    hy,UP=land(w,N!=1); rails(N!=1)
def ahead(d_,h,side=0): v=HIT+UD*d_+np.array([UD[1],-UD[0]])*side; return (v[0],h,v[1])
if N==1:   # from behind: the long hill, the bend, the river
    river(0,16,70); far(w); sgn(); p=on_road(21.5,0,.04); R=rot(0,25)@rot(5.2); rcar(w,p,R,dmg=0,crack=False,bag=False,lamps=(1,1)); water(*DEEP); e=on_road(36.,1.9,0); a_=on_road(9.,-1.2,0)
    c=Cam((e[0],e[1]+5.2,e[2]),(a_[0],3.1,a_[2]),50,0,12); u,dep=shoot(c,SUN,1.05,ink=.09); cap(u,"if your car")
if N==2:   # he cannot make the turn
    river(0,3,60); riverbed(w,-3.9,9,dense=.5); p=(lambda v:(v[0],3.05,v[2]))(on_road(1.9)); R=rot(0,25)@rot(1,0,-3); rcar(w,p,R,dmg=.8,crack=True); debris(ahead(.4,3.7),(1.1,.55,.8),170); water(*DEEP)
    c=Cam((5.6,4.9,-.3),(-1.0,3.45,-9.2),50,0,9); u,dep=shoot(c,SUN,1.05,ink=.12); man(u,dep,c,drv(p,R,-.06),lap(P("hero",**scared)),bias=.26); u=puff(u,c,ahead(.2,3.3),(1.3,.35,.8),60,(.80,.74,.64),.16); cap(u,"can kill you")
if N==4:
    river(0,3,60); riverbed(w,-3.9,9,dense=.5); p=ahead(4.7,2.5); R=rot(0,27)@rot(14,0,-6); rcar(w,p,R); debris(ahead(3.0,2.8),(1.3,.8,1.6),130); water(*DEEP)
    c=Cam((10.2,3.1,3.6),(1.05,2.75,-4.4),45,0,11); u,dep=shoot(c,SUN,1.05,ink=.12); man(u,dep,c,drv(p,R,-.09),spin(lap(P("hero",**{**scared,"turn":.3})),-.10),bias=.26); u=puff(u,c,ahead(-.3,3.4),(1.2,.35,.5),55,(.80,.74,.64),.15,mask=dep>13.0); cap(u,"through the rail")
if N==5:
    p=(0,-.50,0); R=rot(0,30)@rot(15,0,5); ring=lambda X,Z:(lambda r_:.17*np.exp(-((r_-3.9)/.5)**2)+.07*np.exp(-((r_-5.4)/.5)**2))(np.sqrt(X**2+(Z-.6)**2))
    def fm(X,Z): q=np.stack([X,np.zeros_like(X),Z],-1)@R/KS; return np.clip(1.55-np.maximum(np.abs(q[...,0])/1.15,np.abs(q[...,2]-.35)/2.45)*.95,0,.85)
    river(0,0,60,fm,hol(p,R),1.2,800,ring); rcar(w,p,R,level=0.); water(*DEEP); f=R@(KS*np.array((0,.5,1.9))); splash((f[0],0,f[2],1,1),4200,2.2,3.3,3,.62,.75); splash((0,0,0,1.25,1.9),2600,1.2,1.7,4,.5,1.0); sheet_((f[0],0,f[2]),1.25,1.0,.70,6); sheet_((f[0]*.6,0,f[2]*.6),1.75,1.6,.5,9)
    c=Cam((5.2,2.1,7.2),(.35,1.05,.45),42,0,8); u,dep=shoot(c,SUN,1.05,ink=.08); man(u,dep,c,drv(p,R,-.09),spin(lap(P("hero",**{**scared,"turn":.35,"gaze":(.3,-.5)})),-.06),bias=.24); u=puff(u,c,(f[0]*.9,.4,f[2]*.9),(1.1,.3,.9),60,(1,1,1),.20,(.15,.45),3); cap(u,"nose first")
if N==8:
    p=(1.2,-.92*KS,7.5); R=rot(0,62)@rot(6,0,2); river(1,7,70,None,hol(p,R),.8,800); riverbed(w,-4.5,9,dense=.4,z1=12); rcar(w,p,R,level=0.); water(*DEEP); c=Cam((8.5,8.4,19.5),(.5,.1,3.6),45,0,16); u,dep=shoot(c,SUN,1.05,ink=.10); man(u,np.where(np.arange(H)[:,None]<.58*H,dep-9,dep).astype("f4"),c,drv(p,R,-.05),lap(P("hero",turn=.2,mouth="sad",brow=1,lift=.8,eyes="wide",gaze=(.2,.6),hl=(-.36,.2),hr=(.36,.2))),bias=.25); cap(u,"one minute")
if N==3:
    i=q2=open("sink.py").read(); i=q2.index("\nif N==2:")+1; j=q2.index("\nif N==3:")+1; N=2; exec(q2[i:j].replace('cap(u,"nothing",.80)','cap(u,"nothing")')); N=3
def inroom(lv,inner,pitch,c_,at_,fov,lamps_=1,lp=(-.15,1.42,.12)):
    p=(0,-lv*KS,0); R=rot(pitch); hy,UP=land(w,True,False); rails(True); river(0,0,60,None,hol(p,R),.55,760); rcar(w,p,R,bag=True,crack=False,level=0.03,level_in=None if inner is None else (inner-lv)*KS); water(*CLR); w.lamp(pt(p,R,lp),.55,.22,"fff0dc",5,rot(75)); w.lamp(pt(p,R,(-.62,1.15,.80)),.3,.25,"ffffff",3.5,rot(-10)); return p,R,Cam(pt(p,R,c_),pt(p,R,at_),fov,0,1.5)
def pool(p,R,lv,inner,zmax=.50):
    X,Z=np.meshgrid(np.linspace(-.86,.86,170)*KS,np.linspace(-1.85,1.0,240)*KS,indexing="ij"); y0=(inner-lv)*KS; Y=y0+.010*np.sin(X*9+Z*4)+.006*np.sin(X*17-Z*13); G=np.stack([X,Y,Z],2); L_=(G.reshape(-1,3)-np.array(p))@R/KS; q=(inside(L_)&~(L_[:,2]>zmax)).reshape(X.shape); i,j=(a_.ravel() for a_ in np.meshgrid(range(169),range(239),indexing="ij")); a=i*240+j; k_=q[:-1,:-1].ravel(); n_=np.zeros_like(G); n_[...,1]=1; w.add(G,n_,np.stack([X,Z],2),np.concatenate([np.c_[a,a+1,a+241][k_],np.c_[a,a+241,a+240][k_]]),w.mat("2a8fa0",WATER,.02,wear=0,fr=0)); return y0
if N==6:
    p,R,c=inroom(.90,None,5,(-.52,1.30,.60),(.42,.98,-.06),71,1,(-.75,1.30,.10)); duck(pt(p,R,(.13,1.035,.60)),1.15); u,dep=shoot(c,SUN,1.55); yq=np.arange(H)[:,None]/H; man(u,dep,c,drv(p,R),lap(P("hero_car",turn=-.15,mouth="smile",brow=.5,lift=.4,lids=.35,gaze=(-.3,-.1),sweat=1,hl=(-.36,-.18),hr=(.24,-.20))),bias=.04); cap(u,"it floats")
if N==7:
    p,R,c=inroom(.92,None,5,(-.05,1.20,1.03),(.22,1.10,.0),52); q=pt(p,R,(.10,1.13,.52)); phone(q,rot(-10,-14,5),"00:41",.98); u,dep=shoot(c,SUN,1.3); zq=(np.array(q)-c.eye)@c.f; bl=u.copy(); man(bl,np.where(np.arange(H)[:,None]<H*.36,9e3,dep).astype('f4'),c,drv(p,R),lap(P("hero_car",turn=-.3,mouth="flat",brow=.4,lift=.5,gaze=(-.75,-.2),sweat=1,hl=(-.36,.0),hr=(.2,-.1))),bias=.2); soft=cv2.GaussianBlur(bl,(0,0),W/260); m=(np.abs(dep-zq)<.13)&(dep<.95*zq+.09); m=cv2.morphologyEx(m.astype("u1"),cv2.MORPH_CLOSE,np.ones((5,5),"u1"))>0; u=np.ascontiguousarray(np.where(m[...,None],u,soft)); finger(u,c,tuple(np.array(q)+np.array((.070,-.165,.03))),tuple(np.array(q)+np.array((.16,-.62,.03))),.028,.030); cap(u,"your phone")
if N==9:   # inside: he pushes the door, the river pushes back
    p,R,c=inroom(1.17,.62,4,(-.20,1.22,.33),(.60,.93,-.22),80,1,(-.55,1.36,.10)); y0=pool(p,R,1.17,.62,.30); u,dep=shoot(c,SUN,1.95); at=drv(p,R); at=tuple(np.array(at)+R@np.array((.03,0,0)))
    X0,Y0,k0,_=c.proj(at,W,H); hh=lambda q:(lambda v:((v[0]-X0)/k0/SC,(Y0-v[1])/k0/SC-.93))(c.proj(pt(p,R,q),W,H)); h1,h2=hh((.77,1.02,.0)),hh((.77,.84,.06)); import crew; crew.stick.NOARM=True; print("hands",h1,h2)
    rows=np.arange(H)[:,None]/H; man(u,np.where(rows<.60,9e3,dep).astype("f4"),c,at,spin(lap(P("hero_car",turn=.5,mouth="teeth",brow=-.9,lift=.05,eyes="wide",gaze=(.85,-.15),sweat=1,hl=(-.02,-.25),hr=(.02,-.25))),.13),bias=.1)
    def arms(k):
        k.set_line_cap(cr.LINE_CAP_ROUND); k.set_line_join(cr.LINE_JOIN_ROUND); k.set_source_rgba(*hx(INK)); U=k0*SC
        for (sx,sy),h,bn in(((.17,1.06),h1,.10),((.10,1.00),h2,.12)):
            x0,y0_=X0+sx*U,Y0-sy*U; x1,y1=X0+h[0]*U,Y0-(h[1]+.93)*U; mx,my=(x0+x1)/2-.02*U,(y0_+y1)/2+bn*U*1.3
            for grow,col in((.020,(.56,.62,.72)),(0,hx(INK)[:3])):
                k.set_source_rgba(*col,1); k.set_line_width((.046+grow)*U); k.move_to(x0,y0_); k.curve_to(x0+(mx-x0)*.7,y0_+(my-y0_)*1.1,mx+(x1-mx)*.3,my+(y1-my)*.1,x1,y1); k.stroke(); k.arc(x1,y1,(.044+grow/2)*U,0,6.3); k.fill()
    def spray(k):
        g=np.random.default_rng(7); k.set_line_cap(cr.LINE_CAP_ROUND)
        for (x,y,z),n,l in (((.80,.985,.20),20,.26),((.80,.985,.08),18,.22),((.80,.80,.22),14,.24)):
            X,Y,kk,_=c.proj(pt(p,R,(x,y,z)),W,H)
            for i in range(n):
                a=pi+g.uniform(-.62,.42); q=l*g.uniform(.35,1.)*KS*.62; vx,vy=cos(a)*q*kk,sin(a)*q*kk*.7; wd=W*g.uniform(.002,.0062)
                k.move_to(X,Y); k.curve_to(X+vx*.4,Y+vy*.55,X+vx*.75,Y+vy*.7+q*kk*.10,X+vx,Y+vy+q*kk*.42); k.set_line_width(wd); k.set_source_rgba(.90,.98,1,g.uniform(.45,.95)); k.stroke()
                for t in range(3): k.arc(X+vx*g.uniform(.6,1.15),Y+vy*g.uniform(.5,1)+q*kk*g.uniform(.15,.5),W*g.uniform(.002,.006),0,6.3); k.set_source_rgba(.95,1,1,.95); k.fill()
            g_=cr.RadialGradient(X,Y,0,X,Y,.10*kk); g_.add_color_stop_rgba(0,1,1,1,.75); g_.add_color_stop_rgba(1,1,1,1,0); k.set_source(g_); k.arc(X,Y,.10*kk,0,6.3); k.fill()
    sprite(u,spray,0,0,W,H); sprite(u,arms,0,0,W,H); cap(u,"it won\u2019t move")
if N==10:   # the plug in the bath
    wt=w.mat("f3f5f4",ro=.10,wear=0,fr=0); ch=w.mat("e2e6ea",STEEL,.10,1); bk=w.mat("1d1f24",CLOTH,.55,fr=0); X,Z=np.meshgrid(np.linspace(-1.5,1.5,160),np.linspace(-1.1,1.1,140),indexing="ij"); d_=np.maximum(np.abs(X)/1.42,np.abs(Z)/.92); Y=np.clip((d_-.72)/.28,0,1)**2.2*.95+.02*(X**2+Z**2); r=np.hypot(X,Z); Y=np.where(r<.13,-.05,Y); w.grid(np.stack([X,Y,Z],2),wt,flip=True); w.box((0,.98,-1.45),(4,.10,.7),wt,.04); [w.box((i*.24,1.17+j*.24,-1.75),(.232,.232,.03),w.mat("a9d3d8" if (i+j)%2 else "c8e4e6",ro=.08,wear=0,fr=0),.006) for i in range(-9,10) for j in range(9)]
    w.torus(.140,.018,ch,(0,.008,0),rot(90),60,14); w.lathe([(.135,-.01),(.128,.030),(.105,.050),(.040,.056),(.036,.080),(.0,.084)],bk,50); w.torus(.022,.006,ch,(0,.100,0),None,24,10); [w.ball((.012*np.sin(i*.6),.128+i*.022,.02*np.sin(i*.35)),.0095,ch,10) for i in range(56)]
    X,Z=np.meshgrid(np.linspace(-1.46,1.46,260),np.linspace(-1.0,1.0,200),indexing="ij"); Y=.30+.0022*np.sin(X*11+Z*5)+.0015*np.sin(X*19-Z*17)+.004*np.sin(np.hypot(X-.01,Z)*40)*np.exp(-np.hypot(X,Z)*3.5); w.grid(np.stack([X,Y,Z],2),w.mat("2a8fa0",WATER,.02,wear=0,fr=0),flip=True); duck((.52,.295,-.30),2.4)
    water((.55,.13,.09),(.10,.50,.60),.30,.35); w.lamp((-.8,3.0,1.2),1.2,.9,"fff4e6",11,rot(100)); w.lamp((1.6,2.0,1.4),.8,.8,"cfe6ff",8,rot(70,-30)); c=Cam((.0,2.75,1.75),(.02,.24,-.02),41,0,2.6); u,dep=shoot(c,look(sun=(.3,.85,.45),sc=(6,5.6,5)),1.05); finger(u,c,(.0,1.22,.0),(.62,1.75,-.55),.055,.052)
    def ar(k):
        for a_ in(-.62,0,.62):
            X,Y,kk,_=c.proj((a_*.40,.17,.10),W,H); k.save(); k.translate(X,Y); k.rotate(a_*.55); h=W*.024; l=W*.115; k.move_to(0,0); k.line_to(-h*1.4,-h*1.7); k.line_to(-h*.6,-h*1.7); k.line_to(-h*.6,-l); k.line_to(h*.6,-l); k.line_to(h*.6,-h*1.7); k.line_to(h*1.4,-h*1.7); k.close_path(); g=cr.LinearGradient(0,0,0,-l); g.add_color_stop_rgba(0,1,.30,.18,1); g.add_color_stop_rgba(1,1,.72,.20,1); k.set_source(g); k.fill_preserve(); k.set_line_width(W*.008); k.set_line_join(cr.LINE_JOIN_ROUND); k.set_source_rgba(*hx(INK)); k.stroke(); k.restore() if a_ else k.restore()
    sprite(u,ar,0,0,W,H); cap(u,"the plug")
if N==11:   # water climbs up the window
    p,R,c=inroom(1.13,.86,4,(-.66,1.24,.16),(.80,1.05,-.13),66,1,(-.70,1.36,.52)); y0=pool(p,R,1.13,.86,.46); duck((pt(p,R,(.02,0,.24))[0],y0-.01,pt(p,R,(0,1,.24))[2]),1.5); u,dep=shoot(c,SUN,1.4); rows=np.arange(H)[:,None]/H; pr=c.proj(pt(p,R,(.37,.86,-.15)),W,H)[1]/H; man(u,np.where(rows<pr-.004,9e3,dep).astype("f4"),c,drv(p,R),lap(P("hero_car",turn=.15,mouth="o",brow=1,lift=.9,eyes="wide",gaze=(.35,.1),sweat=1,hl=(-.38,.12),hr=(.38,.12))),bias=.10); cap(u,"look at the window")
if N==12:   # finger on the window switch
    cd=w.mat("33363d",CLOTH,.8,fr=0); tn=w.mat("a8794f",CLOTH,.7,fr=0); gb=w.mat("0d0e11",ro=.05,wear=0,fr=0); ch=w.mat("dfe3e8",STEEL,.12,1); sw=w.mat("24262c",ro=.45,wear=0,fr=0); water(lev=-999)
    w.box((0,-.10,-.50),(3,1.0,.10),cd,.03); pillow(w,(0,.10,-.10),(2.4,.20,.62),tn,e=.35); w.tube([(-1.1,.205,.17),(1.1,.205,.17)],.004,w.mat("e8c79a",CLOTH,.8,fr=0),6); w.box((0,.205,-.10),(.92,.030,.34),gb,.014,rot(4),k=4); w.torus(.0,.0,ch) if 0 else None
    for i,(x,z) in enumerate(((-.27,-.16),(-.10,-.16),(-.27,-.03),(-.10,-.03))): w.box((x,.226,z),(.125,.022,.100),sw,.010,rot(-10 if i!=1 else 14),k=4); w.sign((x,.2385,z+.004),.055,.040,lambda k,A,B:(k.set_line_width(A*.07),k.set_source_rgb(1,1,1),rr(k,A*.1,B*.12,A*.8,B*.76,A*.08),k.stroke(),k.move_to(A*.5,B*.25),k.line_to(A*.5,B*.70),k.move_to(A*.32,B*.52),k.line_to(A*.5,B*.72),k.line_to(A*.68,B*.52),k.stroke()),rot(-90-10 if i!=1 else -76),px=140,wear=0,em=1.6)
    w.box((.16,.226,-.10),(.10,.020,.12),sw,.010,rot(-6),k=4); w.lathe([(.055,0),(.052,.030),(.045,.036),(0,.036)],sw,36,c=(.34,.220,-.10)); w.torus(.057,.003,ch,(.34,.226,-.10),rot(90),40,8); w.tube([(-.95,.42,-.42),(-.55,.43,-.36),(-.40,.42,-.42)],.022,ch,14)
    w.box((0,.44,-.52),(3,.08,.16),gb,.02); w.sign((0,1.15,-1.1),3.2,1.4,lambda k,A,B:(lambda g:(g.add_color_stop_rgba(0,*hx("9fd0ee")),g.add_color_stop_rgba(.42,*hx("d7ecf4")),g.add_color_stop_rgba(.44,*hx("3d9fb0")),g.add_color_stop_rgba(1,*hx("0f5f78")),k.set_source(g),k.paint()))(cr.LinearGradient(0,0,0,B)),px=700,wear=0,em=1.0); X,Y=np.meshgrid(np.linspace(-1.4,1.4,20),np.linspace(.44,.80,6),indexing="ij"); w.grid(np.stack([X,Y,np.full_like(X,-.52)],2),w.mat("ffffff",GLASS,.02,wear=0,fr=0)); w.tube([(-1.4,.80,-.52),(1.4,.80,-.52)],.006,w.mat("bfe9ee",ro=.05,wear=0,fr=0),8)
    w.lamp((-.6,1.6,.9),.8,.5,"fff0dc",9,rot(70)); w.lamp((.9,1.1,.8),.4,.4,"9fd0ff",8,rot(60)); c=Cam((-.10,1.02,.62),(-.12,.20,-.13),47,0,1.); u,dep=shoot(c,look(sun=(-.3,.8,.5),sc=(4,3.8,3.4)),1.2); finger(u,c,(-.10,.255,-.135),(.42,.45,.60),.046,.044); cap(u,"window down")
if N==13:   # out through the window
    lv=1.03; p=(0,-lv*KS,0); R=rot(0,-6)@rot(7,0,-3); hy,UP=land(w,True,False); rails(True); river(1,0,60,lambda X,Z:np.clip(.75-np.hypot(X-1.7,Z*.55)*.55,0,.42),hol(p,R),.7,800); riverbed(w,-4.5,7,dense=.4); rcar(w,p,R,crack=True,winopen=True,level=0.); water(*DEEP); g=np.random.default_rng(2); [w.ball((1.45+g.normal(0,.5),abs(g.normal(0,.28)),g.normal(.0,.7)),(lambda v:(v,v*1.3,v))(.006+.022*g.random()**3),w.mat("e6f7fb",PAINT,.12,wear=0,fr=0),6) for _ in range(420)]
    c=Cam((6.6,1.75,2.9),(.45,.42,.05),38,0,6); u,dep=shoot(c,SUN,1.08,ink=.12); h=pt(p,R,(.86,.90,.12)); k_=lambda dr:(lambda k:(k.save(),k.rectangle(-3,-4,6,3.485),k.clip(),dr(k),k.restore())); man(u,None,c,(h[0],h[1]-.36*SC,h[2]-.12),spin(k_(P("hero",turn=.30,mouth="teeth",brow=-.4,lift=.4,eyes="wide",gaze=(.5,.1),sweat=1,hl=(-.40,.16),hr=(.46,-.24),el=-.5,er=-.4)),.26)); cap(u,"then you")
if N==14:
    riverbed(w,-7.4,10,dense=1.3,z1=2); river(0,0,60,None,None,1.0,700); p=(-.75,-6.35,-3.2); R=rot(0,40)@rot(20,0,-9); rcar(w,p,R,winopen=True); water((.17,.045,.030),(.015,.20,.33)); bubbles(pt(p,R,(.6,1.2,.1)),700,4.4,.5); g=np.random.default_rng(4); [fish3(w,(g.uniform(-3.4,3.0),g.uniform(-5.0,-3.0),g.uniform(-10,-7)),rot(0,g.uniform(-20,20)),g.uniform(.35,.55)) for _ in range(6)]
    c=Cam((1.5,-4.5,5.2),(.05,-4.25,-2.6),49,0,7); u,dep=shoot(c,look(sun=(.15,.90,.25),sc=(17,15,12)),1.7,1.2); u=rays(u); man(u,None,c,(1.05,-4.75,-.7),spin(P("hero",turn=.1,mouth="o",brow=.4,lift=.6,eyes="wide",gaze=(.1,.9),hl=(-.18,.50),hr=(.24,.52),fl=(-.20,.12),fr=(.13,-.04)),.22),None,(.88,.98,1.0)); cap(u,"swim for the light")
if N==15:
    f=riverbed(w,-3.0,4,seed=6,dense=1.0,z0=-7,z1=1.0); river(0,0,60,None,None,1.0,600); water((.20,.055,.036),(.015,.20,.33)); Y0=float(f(0,0)); phone((-.16,Y0+.20,.22),rot(-52,12,12),"00:59",1.9); bubbles((-.12,Y0+.35,.15),26,1.4,.05,9,(.008,.020)); fish3(w,(.17,Y0+.88,.02),rot(0,16,18),.92); w.lamp((-.12,Y0+2.6,.9),.5,.5,"9fc4ff",9,rot(80)); c=Cam((.10,Y0+1.05,2.7),(.05,Y0+.55,0),40,0,2.6); u,dep=shoot(c,look(sun=(.15,.90,.25),sc=(15,13,11)),1.55,1.2); u=rays(u,.20); cap(u,"let the fish answer")
cv2.imwrite(ARG[4],u[...,::-1])
