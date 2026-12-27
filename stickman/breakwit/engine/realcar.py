"""A real-proportioned crossover: one curved skin, with doors, gaps, lamps and glass cut into it. Car metres; nose to +z; wheels on y=0; driver x=+.37."""
from props import *; from scipy.interpolate import PchipInterpolator as PI
WATER,GLASS=10,11; KS=1.30
def pc(*k): k=np.array(sorted(k)); return PI(k[:,0],k[:,1])
TOP=pc((2.12,.60),(2.09,.70),(2.0,.80),(1.86,.87),(1.5,.955),(1.12,1.015),(1.02,1.035),(.66,1.255),(.30,1.445),(.05,1.505),(-.4,1.535),(-.95,1.515),(-1.42,1.445),(-1.66,1.24),(-1.86,1.035),(-1.98,.97),(-2.07,.86),(-2.11,.66))
BOT=pc((2.12,.36),(2.0,.27),(1.7,.22),(0,.20),(-1.7,.23),(-2.0,.30),(-2.11,.40)); BELT=pc((2.12,.95),(1.0,.935),(0,.955),(-1.0,.985),(-1.6,1.02),(-2.11,1.05)); WID=pc((2.12,.56),(2.08,.69),(1.98,.79),(1.80,.85),(1.4,.895),(.6,.905),(-.6,.910),(-1.5,.895),(-1.85,.845),(-2.03,.77),(-2.11,.66)); AX=(1.33,-1.30)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def skin(z,v):
    """z station, v 0..1 from sill to the middle of the roof -> x,y,part (0 side,1 cabin side,2 top),t"""
    top,bot,w=TOP(z),BOT(z),WID(z); belt=np.minimum(BELT(z),top-.075); gh=top-belt; wr=w-.055-np.clip(gh/.5,0,1)*.235; e=.052+.010*np.clip(gh/.3,0,1)
    t0=np.clip(v/.44,0,1); y0=bot+(belt-bot)*t0; x0=w-.11*np.clip((.17-(y0-bot))/.17,0,1)**2-.030*np.clip((y0-.60)/.35,0,1)**2+.011*sm(.735,.765,y0)-.010*np.exp(-((y0-.45)/.06)**2)
    r=np.minimum(np.hypot(z-AX[0],y0-.34),np.hypot(z-AX[1],y0-.34)); x0=x0+.022*np.exp(-((r-.42)/.045)**2)
    xb=w-.030*np.clip((belt-.60)/.35,0,1)**2+.011*sm(.735,.765,belt); t1=np.clip((v-.44)/.28,0,1); x1=(xb-.022*sm(0,.06,t1))*(1-t1)+wr*t1+.030*np.sin(pi*t1)*np.clip(gh/.4,0,1); y1=belt+(top-e-belt)*t1
    t2=np.clip((v-.72)/.28,0,1); a=t2*pi/2; x2=wr*np.cos(a)**.42; y2=top-e+e*np.sin(a)**.42; part=np.where(v<=.44,0,np.where(v<=.72,1,2)); x=np.select([part==0,part==1],[x0,x1],x2); y=np.select([part==0,part==1],[y0,y1],y2); return x,y,part,np.select([part==0,part==1],[t0,t1],t2),wr,belt
def inside(q):  # is a point (car metres) inside the skin
    z=np.clip(q[:,2],-2.11,2.12); top,w,belt=TOP(z),WID(z),BELT(z); hw=np.where(q[:,1]<belt,w-.02,w-.05-(q[:,1]-belt)/np.maximum(top-belt,.05)*.24); return (np.abs(q[:,2])<2.10)&(q[:,1]<top-.01)&(np.abs(q[:,0])<hw)&(q[:,1]>BOT(z))
def pillow(w,c,d,m,R=None,n=26,e=.42):
    a=np.linspace(-pi/2,pi/2,n); b=np.linspace(0,2*pi,2*n+1); s=lambda t:np.sign(t)*np.abs(t)**e; ca,sa=s(np.cos(a))[:,None],s(np.sin(a))[:,None]; P=np.stack([d[0]/2*ca*s(np.cos(b)),d[1]/2*np.repeat(sa,2*n+1,1),d[2]/2*ca*s(np.sin(b))],2)
    with w.push(c,R): w.grid(P,m,closed=False)
def car(w,p,R,cut=False,dmg=1.,paint="8d1420",bag=True,lamps=(1,0),winopen=False,level=None,crack=True,level_in=None,cutz=None):
    n0_=len(w.f)
    s=STL(w); PT=w.mat(paint,ro=.10,wear=.0); BK=w.mat("17181b",ro=.45,wear=0); PL=w.mat("26282c",CLOTH,.75); GB=w.mat("0c0d10",ro=.05,wear=0); GL=w.mat("ffffff",GLASS,.02,wear=0,fr=0); LENS=w.mat("3a3f47",ro=.04,wear=0); RED=w.mat("3a0507",ro=.04,wear=0); CH=w.mat("e4e7ea",STEEL,.12,1); EDGE=w.mat("ff4a2e",CLOTH,.6); HL=w.mat("c9c4ba",CLOTH,.95); CARD=w.mat("34363c",CLOTH,.8); TAN=w.mat("a8794f",CLOTH,.7)
    nz,nv=560,230; zs=2.118*np.sin(np.linspace(-pi/2,pi/2,nz)); zs=.5*zs+.5*np.linspace(-2.108,2.118,nz); v=np.concatenate([np.linspace(0,.44,96),np.linspace(.44,.72,66)[1:],(.72+.28*np.linspace(0,1,70)**1.6)[1:]]); nv=len(v)
    Z,V=np.meshgrid(zs,v,indexing="ij"); x,y,part,t,wr,belt=skin(Z,V); r=np.minimum(np.hypot(Z-AX[0],y-.34),np.hypot(Z-AX[1],y-.34))
    def damage(X,Y,Z_,part):
        if not dmg: return X,Y,Z_
        m=sm(1.15,2.1,Z_)*dmg; k=np.exp(-((X-.42)/.50)**2); wr_=np.sin(X*9+Z_*5)*np.sin(X*17-Z_*23+Y*11); Z2=Z_-.24*m*k-.018*m*wr_; Y2=Y+(part==2)*m*(.075*np.exp(-((Z_-1.52-.10*X)/.075)**2)*(.5+.5*k)+.020*wr_)-.05*m*k*(part<2); X2=X+.020*m*wr_*(part==0); return X2,Y2,Z2
    line=lambda a,b,h=.0045:np.abs(a-b)<h
    side=part==0; cab=part==1; topp=part==2
    win=cab&(t>.075)&(t<.90)&(Z<.80)&(Z>-1.50)&((TOP(Z)-y)>.105); pilB=win&(np.abs(Z+.24)<.034); pilC=win&(np.abs(Z+1.04)<.030); pane=win&~pilB&~pilC&(Z>-1.42)
    gap=(side&(y>.35)&(line(Z,.70)|line(Z,-.24)|(line(Z,-1.06)&(y>.62))|(line(np.hypot(Z-AX[1],y-.34),.47)&(y<.62)&(Z>-1.05))))|(side&(np.abs(y-.352)<.0045)&(Z<.70)&(Z>-.86))|(topp&line(Z,1.075,.006))|(topp&(np.abs(x-(wr-.035))<.006)&(Z>1.075)&(Z<1.93))|(topp&line(Z,1.93,.006)&(x<wr-.03))|(side&(Z<-1.55)&(np.abs(y-.62)<.005))|(side&(Z>1.55)&(np.abs(y-.605)<.005))
    clad=side&((y<BOT(Z)+.115)|((r<.445)&(y<.80))); ws=topp&(Z>.335)&(Z<.985)&(x<wr-.035); frit=topp&(Z>.300)&(Z<1.05); hatch=topp&(Z<-1.485)&(Z>-1.80)&(x<wr-.07); hfr=topp&(Z<-1.455)&(Z>-1.83)&(x<wr-.035)
    nose=Z>1.90; head=(y>.655+.03*(x-.4))&(y<.765+.05*(x-.4))&(x>.40)&(Z>1.62)&~topp; gril=nose&(y>.45)&(y<.60)&(x<.52)&~topp; intake=nose&(y<.42)&(x<.60); tail=(Z<-1.74)&(y>.80)&(y<.96)&(x>.36)&~topp
    M=np.full(Z.shape,PT); 
    for mask,m_ in((clad,PL),(cab&(Z<.86)&(Z>-1.56)&(t<.075),BK),(win,GB),(frit|hfr,GB),(gap,BK),(head,LENS),(gril|intake,BK),(tail,RED)): M[mask]=m_
    M[pane|ws|hatch]=GL
    if cutz is not None: M[(Z>cutz-.05)&(M!=GL)]=EDGE
    dead=side&(r<.375)&(y<.72)
    rec=(gap*.010+(gril*.030)+(intake*.035)+(pane|win|ws)*.004)
    A=w.st[-1]
    with w.push(p,np.asarray(R),KS):
        for sx in(1,-1):
            X_=(x-rec)*sx; X2,Y2,Z2=damage(X_,y,Z,part); P=np.stack([X2,Y2,Z2],2); du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); n=np.cross(du,dv)*(-sx)*1.0; n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9); 
            if (n[...,0]*sx)[side].mean()<0: n=-n
            i,j=(q.ravel() for q in np.meshgrid(range(nz-1),range(nv-1),indexing="ij")); a=i*nv+j; f0=np.c_[a,a+nv,a+nv+1]; f1=np.c_[a,a+nv+1,a+1]; m=M[:-1,:-1].ravel(); keep=~dead[:-1,:-1].ravel()
            if cut and sx>0: xx=X2[:-1,:-1].ravel(); yy=Y2[:-1,:-1].ravel(); keep&=(xx<.60)|(yy>1.47)|False; m=np.where(keep&(xx>.565)&(part[:-1,:-1].ravel()==2),EDGE,m)
            if winopen and sx>0: keep&=~(pane[:-1,:-1].ravel()&(Z[:-1,:-1].ravel()>-.24))
            uv=np.stack([Z,y],2)
            for mm in np.unique(m[keep]): q=keep&(m==mm); w.add(P,n,uv,np.concatenate([f0[q],f1[q]]),int(mm),seed=.37)
            # inner lining
            cabz=(Z<1.0)&(Z>-1.95); IN=P-n*.028; g=(cabz&~(pane|ws|hatch)&(part>0)|((part==0)&(Z<.95)&(Z>-1.8)&(y>.30))); g=g[:-1,:-1].ravel()
            if cut and sx>0: g&=keep
            mm_=np.where(part[:-1,:-1].ravel()==0,CARD,HL); [w.add(IN,-n,uv,np.concatenate([f0[g&(mm_==q)],f1[g&(mm_==q)]]),int(q),seed=.2) for q in(CARD,HL)]
            if level is not None and not(cut and sx>0):  # the river standing against the glass
                wy=(P@np.asarray(R).T*KS+np.asarray(p))[...,1]; q=((pane|ws|hatch)&(wy<level)&(True if level_in is None else wy>level_in))[:-1,:-1].ravel()
                if q.any(): w.add(P+n*.006,n,uv,np.concatenate([f0[q],f1[q]]),w.mat("2a8fa0",WATER,.02,wear=0,fr=0))
            if crack and sx>0:
                q=(topp&(Z>.36)&(Z<.96))[:-1,:-1].ravel()
        if crack:
            sf=cr.ImageSurface(cr.FORMAT_ARGB32,1400,900); k=cr.Context(sf); q=np.random.default_rng(7); k.set_source_rgba(.93,.97,1,1); cx,cy=470,560
            for i in range(26):
                a=i*2*pi/26+q.uniform(-.1,.1); L_=q.uniform(140,620); X0,Y0=cx,cy; k.move_to(cx,cy); 
                for j in range(9): a+=q.uniform(-.14,.14); X0+=cos(a)*L_/9; Y0+=sin(a)*L_/9*.8; k.line_to(X0,Y0)
                k.set_line_width(q.uniform(2.2,4.2)); k.stroke()
            for rr0 in(34,72,120,190): 
                for i in range(26): a=i*2*pi/26; k.arc(cx,cy,rr0*q.uniform(.9,1.1),a,a+2*pi/26*q.uniform(.3,1)); k.set_line_width(2.6); k.stroke()
            U,VV=np.meshgrid(np.linspace(.36,.96,40),np.linspace(-1,1,60),indexing="ij"); wr2=WID(U)-.055-np.clip((TOP(U)-np.minimum(BELT(U),TOP(U)-.075))/.5,0,1)*.235; xx=VV*(wr2-.06); yy=TOP(U)-.062+.062*np.sqrt(np.clip(1-(np.abs(xx)/wr2)**4.76,0,1))**.42*1.0+.004
            pic=w.pic(rgba(sf)); g=np.stack([xx,yy,U],2); m=w.mat("ffffff",PIC,.3,tex=pic,wear=0,fr=0); du=np.gradient(g,axis=0); dv=np.gradient(g,axis=1); n=np.cross(du,dv); n/=np.linalg.norm(n,axis=2,keepdims=True); i,j=(q_.ravel() for q_ in np.meshgrid(range(39),range(59),indexing="ij")); a=i*60+j; w.add(g,n,np.stack([(1-VV)/2,1-(U-.36)/.6],2),np.concatenate([np.c_[a,a+60,a+61],np.c_[a,a+61,a+1]]),m)
        for z_,sg in((2.118,1),(-2.108,-1)):   # close nose and tail
            vv=np.linspace(0,1,150); x_,y_,pp,_,_,_=skin(np.full(150,z_),vv); G=[]
            U_=np.linspace(-1,1,70); XX=U_[None]*x_[:,None]; YY=np.repeat(y_[:,None],70,1); ZZ=np.full_like(XX,z_)+sg*.030*(1-U_[None]**2); X2,Y2,Z2=damage(XX,YY,ZZ,np.zeros_like(XX)) if sg>0 else (XX,YY,ZZ); MM=np.full(XX.shape,PT)
            if sg>0: MM[(YY<.44)|((YY>.45)&(YY<.60)&(np.abs(XX)<.52))]=BK
            else: MM[YY<.52]=PL; MM[(YY>.80)&(YY<.96)]=RED
            n_=np.zeros(XX.shape+(3,)); n_[...,2]=sg; i,j=(q.ravel() for q in np.meshgrid(range(149),range(69),indexing="ij")); a=i*70+j; F=[np.c_[a,a+70,a+71],np.c_[a,a+71,a+1]]; mk=MM[:-1,:-1].ravel(); [w.add(np.stack([X2,Y2,Z2],2),n_,np.stack([XX,YY],2),np.concatenate([f[mk==q] for f in F]),int(q),seed=.37) for q in np.unique(mk)]
        w.tube([(x_,.885,-2.112-.030*(1-(x_/.66)**2)) for x_ in np.linspace(-.62,.62,24)],.010,w.mat("ff2a1a",GLOW,1,em=5),8); [w.tube([(sx*float(skin(np.array(z_),np.array(.40))[0])*1.004,.885,z_) for z_ in np.linspace(-2.09,-1.80,10)],.010,w.mat("ff2a1a",GLOW,1,em=5),8) for sx in((-1,) if cut else(-1,1))]; w.sign((0,.66,-2.150),.42,.10,plate([("OOPS 1",.72)],"f7f3e6","22406e"),rot(0,180),px=200,wear=.2)
        for x_,wd in((.41,.115),(.27,.07)): w.box((x_,.335,.86),(wd,.085,.022),BK,.010,rot(-38)); [w.box((x_,.335+(i-1.5)*.018,.848+(i-1.5)*.013),(wd*.86,.006,.010),CH if wd>.1 else CARD,.002,rot(-38)) for i in range(4)]; w.tube([(x_,.36,.885),(x_,.58,.93)],.011,s,8)
        # wheels
        for z in AX:
            for sx in(-1,1):
                a=np.linspace(-.15,pi+.15,30); w.grid(np.array([[(sx*xq,.34+.405*sin(t_),z+.405*cos(t_)) for t_ in a] for xq in(.50,.875)]),PL); w.box((sx*.50,.52,z),(.02,.50,.84),PL,.005)
                if cut and sx>0: continue
                with w.push((sx*.79,.33,z),rot(0,90*sx)):
                    w.lathe([(.215,-.09),(.27,-.105),(.315,-.095),(.335,-.06),(.335,.06),(.315,.095),(.27,.105),(.222,.09)],w.mat("1c1d20",CLOTH,.9),56,R=rot(90),sharp=False); [w.lathe([(.3365,q_-.004),(.3365,q_+.004)],BK,56,R=rot(90)) for q_ in(-.035,0,.035)]
                    w.torus(.217,.012,CH,(0,0,.088),n=56); w.lathe([(.215,.08),(.205,-.05)],s,48,R=rot(90)); w.lathe([(.15,.0),(.15,.012),(0,.012)],w.mat("8a8d92",STEEL,.35,1),40,R=rot(90)); w.lathe([(.055,.0),(.055,.075),(.035,.088),(0,.088)],CH,24,R=rot(90))
                    for i in range(5):
                        for q_ in(-.14,.14):
                            a=i*2*pi/5+q_; w.tube([(.045*cos(a),.045*sin(a),.076),(.13*cos(a+q_*.3),.13*sin(a+q_*.3),.070),(.212*cos(a+q_*.6),.212*sin(a+q_*.6),.080)],np.array([.017,.014,.016]),CH,10)
        # face of the car
        def on(z_,v_,sx=1,o=0): x_,y_,pp,_,_,_=skin(np.array(z_,float),np.array(v_,float)); X2,Y2,Z2=damage(np.array(x_*sx),y_,np.array(z_,float),pp); return np.array((float(X2)+o*sx*.3,float(Y2),float(Z2)+o))
        for sx in(-1,1):
            lit=lamps[0 if sx<0 else 1]; vy=lambda z_,y_:.44*(y_-float(BOT(z_)))/(min(float(BELT(z_)),float(TOP(z_))-.075)-float(BOT(z_)))
            for z_,q_ in((2.015,.036),(1.945,.040),(1.86,.036)): c_=on(z_,vy(z_,.700),sx,-.004); w.ball(c_,(q_,q_,q_*.8),w.mat("fff6dc",GLOW,1,em=11) if lit else w.mat("9aa3ad",ro=.03,wear=0),18); w.torus(q_*1.12,.005,CH,c_,rot(0,sx*50),24,8)
            w.tube([on(z_,vy(z_,.752+.02*(2.0-z_)),sx,.003) for z_ in np.linspace(1.70,1.985,9)],.006,w.mat("f4fbff",GLOW,1,em=7) if lit else CH,6)
            c_=on(2.03,.44*.10/.66,sx,.0); w.torus(.045,.006,CH,c_,rot(0,sx*30),20,8)
            w.box((sx*.93,.985,.62),(.10,.03,.05),BK,.012); pillow(w,(sx*1.03,1.035,.60),(.20,.145,.115),PT); w.quad((sx*1.03,1.035,.540),.165,.108,w.mat("aab6c2",ro=.02,me=1,wear=0),rot(0,180))
            for z_ in(-.14,-.93): c_=on(z_,.44*.86,sx,0); w.box(c_+np.array((sx*.022,0,0)),(.020,.026,.17),PT,.010,k=4); w.box(c_+np.array((sx*.003,0,0)),(.006,.045,.15),BK,.002)
            w.tube([(sx*.60,float(TOP(z_))-.040+.034*np.sin(pi*(z_+1.32)/1.36)**.35 if -1.32<z_<.04 else float(TOP(z_))-.045,z_) for z_ in np.linspace(-1.32,.04,24)],.012,CH,10)
        for i in range(4): w.box((0,.465+i*.036,2.075-.24*.3*dmg*0),(.98,.010,.02),CH,.004) if not dmg else w.tube([damage_pt(x_,.465+i*.036,2.085,dmg) for x_ in np.linspace(-.48,.48,14)],.006,CH,6)
        if dmg:  # torn bumper strip hangs from one side
            w.tube([(-.52,.40,2.10),(-.1,.33,2.02),(.32,.16,1.90),(.66,-.02,1.78)],np.array([.045,.05,.05,.03]),PL,12); w.sign((-.28,.36,2.135),.36,.085,plate([("OOPS 1",.72)],"f7f3e6","22406e"),rot(0,0,-11),px=200,wear=.3)
        else: w.sign((0,.385,2.115),.40,.095,plate([("OOPS 1",.72)],"f7f3e6","22406e"),px=200,wear=.2)
        for x_ in(-.40,.16): w.tube([(x_,1.055,1.00),(x_+.05,1.072,.985),(x_+.50,1.10,.945)],.008,BK,6)
        w.tube([(0,1.480,-1.10),(0,1.555,-1.26),(0,1.470,-1.34)],np.array([.030,.010,.022]),PT,8)
        # ------------------------------------------ inside
        w.box((0,.255,-.35),(1.62,.03,2.7),w.mat("2b2c30",CLOTH,.95),.01)
        prof=[(.99,.96),(.80,1.00),(.62,1.005),(.50,.985),(.455,.93),(.47,.84),(.53,.74),(.60,.66),(.70,.52)]; PZ=pc(*[(i,a[0]) for i,a in enumerate(prof)]); PY=pc(*[(i,a[1]) for i,a in enumerate(prof)]); u=np.linspace(0,8,70); xs=np.linspace(-.83,.83,90); U,Xd=np.meshgrid(u,xs,indexing="ij"); hump=np.exp(-((Xd-.37)/.20)**4); Yd=PY(U)+.050*hump*np.exp(-((U-2.6)/1.3)**2); Zd=PZ(U)-.045*hump*np.exp(-((U-3.2)/1.2)**2)+.04*(np.abs(Xd)/.83)**4; w.grid(np.stack([Xd,Yd,Zd],2),w.mat("2d2f34",CLOTH,.7),flip=True)
        w.tube([(x_,.862,.468-.045*np.exp(-((x_-.37)/.2)**4)*.6+.04*(abs(x_)/.83)**4) for x_ in np.linspace(-.80,.80,50)],.007,CH,6); w.grid(np.stack([np.stack([np.linspace(-.80,.12,30),np.full(30,yy),np.full(30,.452+zz)],1) for yy,zz in((.925,.0),(.905,-.006),(.875,-.002))]),TAN,flip=True)
        def scr(k,A_,B_):
            g=cr.LinearGradient(0,0,A_,B_); g.add_color_stop_rgba(0,*hx("16324a")); g.add_color_stop_rgba(1,*hx("0a1420")); k.set_source(g); k.paint(); k.set_line_width(B_*.05); k.set_source_rgba(*hx("3fa7ff")); k.move_to(A_*.1,B_*.9); k.curve_to(A_*.3,B_*.5,A_*.35,B_*.7,A_*.55,B_*.35); k.stroke(); text(k,"17:42",A_*.80,B_*.24,B_*.20,"ffffff","Fira Sans",True); text(k,"12°",A_*.80,B_*.52,B_*.18,"9fd0ff","Fira Sans",True)
        w.box((-.06,.945,.452),(.27,.135,.020),BK,.010,rot(-8)); w.sign((-.06,.945,.4405),.250,.118,scr,rot(8,180),px=700,wear=0,em=1.3,ro=.08)
        for x_ in(-.70,-.02,.72,.14): w.box((x_,.885 if abs(x_)<.2 else .905,.455 if abs(x_)<.6 else .485),(.13,.050,.02),BK,.008); [w.box((x_,(.885 if abs(x_)<.2 else .905)-.016+i*.011,.443 if abs(x_)<.6 else .473),(.118,.0035,.012),CH if i==0 else CARD,.001,k=2) for i in range(4)]
        def dl(mx,un,val,warn):
            def f(k,A_,B_):
                k.scale(A_/200,A_/200); k.arc(100,100,99,0,2*pi); k.set_source_rgba(*hx("0b0d12")); k.fill()
                for i in range(25): a=pi*.75+i/24*1.5*pi; q_=74 if i%4==0 else 82; k.set_line_width(4 if i%4==0 else 2); k.set_source_rgba(*hx("ffffff")); k.move_to(100+90*cos(a),100+90*sin(a)); k.line_to(100+q_*cos(a),100+q_*sin(a)); k.stroke()
                text(k,un,100,150,18,"9fd0ff","Fira Sans",True); a=pi*.75+val*1.5*pi; k.move_to(100,100); k.line_to(100+74*cos(a),100+74*sin(a)); k.set_line_width(6); k.set_source_rgba(*hx("ff4a2e")); k.stroke()
                if warn: k.arc(100,72,17,0,6.3); k.set_line_width(5); k.set_source_rgba(*hx("ff2a1a")); k.stroke(); text(k,"!",100,82,28,"ff2a1a","Archivo Black"); text(k,"BRAKE",100,128,20,"ff2a1a","Archivo Black")
            return f
        for x_,a in((.27,dl(0,"RPM",.3,0)),(.47,dl(0,"MPH",.5,1))): w.torus(.071,.006,CH,(x_,1.0,.448),rot(-14),36,8); w.sign((x_,1.0,.449),.14,.14,a,rot(14,180),px=420,wear=0,em=1.4,ro=.1)
        with w.push((.37,.93,.305),rot(-24)):
            w.torus(.182,.0165,w.mat("1d1e22",CLOTH,.55),n=72,k=16); [w.tube([(0,0,-.012),(q_*.10,-.012 if q_ else -.1,-.012),(q_*.172,-.01 if q_ else -.172,0)],np.array([.024,.017,.013]),CARD,10) for q_ in(-1,1,0)]
            if bag:
                a=np.linspace(-pi/2,pi/2,40); b=np.linspace(0,2*pi,70); ca=np.sign(np.cos(a))*np.abs(np.cos(a))**.55; Q=np.stack([.185*ca[:,None]*np.cos(b)*(1+.05*np.sin(5*b)),.20*ca[:,None]*np.sin(b)-.07-.05*np.repeat(np.cos(a)[:,None],70,1),-.055+.062*np.repeat(np.sin(a)[:,None],70,1)*(1+.35*np.sin(b*4+a[:,None]*6)*np.cos(a)[:,None])],2); w.grid(Q,w.mat("ebe7dc",CLOTH,.95),flip=True)
            else: pillow(w,(0,0,-.020),(.15,.12,.05),CARD)
        w.tube([(.27,.955,.36),(.16,.965,.33)],.010,BK,8); w.tube([(.47,.955,.36),(.58,.965,.33)],.010,BK,8)
        pillow(w,(-.02,.50,-.05),(.24,.40,.95),CARD,e=.3); w.box((-.02,.705,-.02),(.17,.012,.42),GB,.005); w.tube([(-.02,.70,.12),(-.02,.80,.135)],.012,CH,8); pillow(w,(-.02,.825,.138),(.055,.075,.06),BK); [w.torus(.040,.005,CH,(-.055+i*.075,.712,-.13),rot(90),24,8) for i in(0,1)]
        def seat(x_,z_,front=True):
            if front: pillow(w,(x_,.50,z_+.04),(.50,.17,.54),TAN,rot(-7)); pillow(w,(x_,.885,z_-.285),(.45,.66,.15),TAN,rot(-13)); [pillow(w,(x_+q_*.215,.535,z_+.03),(.11,.18,.50),CARD,rot(-7)) for q_ in(-1,1)]; [pillow(w,(x_+q_*.205,.86,z_-.235),(.11,.56,.17),CARD,rot(-13)) for q_ in(-1,1)]; [w.tube([(x_+q_,1.19,z_-.37),(x_+q_,1.27,z_-.39)],.007,CH,6) for q_ in(-.05,.05)]; pillow(w,(x_,1.30,z_-.385),(.27,.17,.10),CARD,rot(-10)); [w.tube([(x_-.13,y_,z_-.215-(y_-.8)*.23),(x_+.13,y_,z_-.215-(y_-.8)*.23)],.003,BK,5) for y_ in(.72,.80,.88,.96,1.04)]
        for x_ in(-.37,.37): seat(x_,-.12)
        pillow(w,(0,.50,-1.02),(1.30,.18,.50),TAN,rot(-6),e=.3); pillow(w,(0,.86,-1.33),(1.30,.62,.16),TAN,rot(-16),e=.3); [pillow(w,(x_,1.20,-1.45),(.25,.15,.09),CARD,rot(-12)) for x_ in(-.42,.42)]
        for sx in((-1,) if cut else(-1,1)):
            pillow(w,(sx*.80,.70,.12),(.07,.10,.62),TAN,e=.3); w.box((sx*.795,.80,.36),(.03,.028,.11),CH,.010); w.lathe([(.085,0),(.085,.012),(0,.016)],BK,30,c=(sx*.815,.46,.36),R=rot(0,0,90*sx)); w.box((sx*.775,.757,.22),(.04,.012,.12),GB,.004); [w.box((sx*.775,.766,.20+i*.035),(.022,.010,.024),CARD,.003,rot(8)) for i in range(2)]
        # the small things that make a cabin
        if bag or not cut:
            [w.box((q_*.108,-.004,-.024),(.050,.026,.010),BK,.005) if 0 else None for q_ in(-1,1)]
            with w.push((.37,.93,.305),rot(-24)): [w.box((q_*.112,.004,-.030),(.046,.030,.008),GB,.004) for q_ in(-1,1)]; [w.box((q_*.112+(i_-1)*.013,.004,-.0355),(.008,.012,.003),CH,.001,k=2) for q_ in(-1,1) for i_ in range(3)]; w.torus(.182,.0045,TAN,(0,0,-.013),n=72,k=8)
        [w.lathe([(.024,0),(.024,.016),(.020,.020),(0,.020)],CH,28,c=(-.15+i_*.09,.822,.500),R=rot(-90)) for i_ in range(3)]; [w.lathe([(.017,.0),(.017,.022),(0,.022)],BK,24,c=(-.15+i_*.09,.822,.500),R=rot(-90)) for i_ in range(3)]
        w.lathe([(.020,0),(.020,.008),(0,.008)],CH,26,c=(.175,.90,.470),R=rot(-90)); w.lathe([(.015,.0),(.015,.010),(0,.010)],w.mat("ff4a2e",GLOW,1,em=1.0),22,c=(.175,.90,.470),R=rot(-90))
        w.box((-.44,.80,.515),(.46,.17,.012),w.mat("3a3c43",CLOTH,.65),.008,rot(8)); w.box((-.44,.865,.500),(.10,.018,.014),CH,.005)
        pillow(w,(-.02,.735,.12),(.10,.07,.11),w.mat("1f2024",CLOTH,.9)); w.tube([(.055,.70,-.22),(.055,.735,-.10),(.055,.755,-.02)],np.array([.014,.013,.016]),BK,12)
        w.lathe([(.030,0),(.037,.105),(.039,.108),(.039,.118),(.030,.122),(0,.122)],w.mat("f2ead8",CLOTH,.7),32,c=(-.055,.715,-.13)); w.lathe([(.0345,.030),(.0365,.085)],w.mat("8a4b2a",CLOTH,.8),32,c=(-.055,.715,-.13))
        for sx in((-1,) if cut else(-1,1)):
            w.box((sx*.36,1.432,.235),(.42,.012,.15),w.mat("d5d0c5",CLOTH,.9),.006,rot(16),k=4); w.tube([(sx*.60,1.425,-.05),(sx*.585,1.392,-.08),(sx*.585,1.392,-.24),(sx*.60,1.425,-.27)],.009,HL,10); w.box((sx*.735,1.18,-.262),(.018,.10,.040),BK,.006,rot(0,0,sx*22)); w.tube([(sx*.725,1.17,-.268),(sx*.66,.96,-.30),(sx*.60,.70,-.33)],np.array([.004,.004,.004]),CARD,6)
            w.grid(np.array([[(sx*(.728-.0),1.17,-.285),(sx*.728,1.17,-.245)],[(sx*.60,.66,-.36),(sx*.60,.66,-.31)]]),w.mat("4a4d56",CLOTH,.8)); w.box((sx*.80,.40,.10),(.045,.16,.70),CARD,.02,k=4); w.tube([(sx*.785,.865,-.62),(sx*.785,.865,.55)],.0045,TAN,6); w.tube([(sx*.80,.945,-.95),(sx*.80,.945,.66)],.008,CH,8)
        w.box((0,1.462,-.05),(.16,.014,.10),w.mat("d5d0c5",CLOTH,.9),.005); w.box((0,1.453,-.05),(.09,.006,.05),w.mat("fff0d0",GLOW,1,em=2.2),.002)
        w.tube([(0,1.345,.385),(.002,1.30,.38),(.0,1.262,.378)],.0018,BK,5); [w.lathe([(.0,.0),(.030-.007*i_,-.030),(0,-.030)],w.mat("2f8f4a",CLOTH,.7),7,c=(0,1.262-.020*(2-i_),.378)) for i_ in(2,1,0)]
        pillow(w,(0,1.385,.40),(.25,.075,.035),BK); w.quad((0,1.385,.379),.225,.055,w.mat("b9c6d2",ro=.02,me=1,wear=0),rot(0,180))
        if cut: w.box((-.02,.62,1.50),(1.0,.36,.55),w.mat("7d838b",STEEL,.4,1),.05,k=4); pillow(w,(-.02,.83,1.48),(.70,.10,.42),BK); [w.tube([(-.3+i*.18,.80,1.70),(-.3+i*.18,.70,1.85),(-.1+i*.1,.55,1.88)],.025,s,8) for i in range(4)]; w.tube([(.3,.80,1.2),(.42,.90,1.4),(.40,.72,1.75)],.022,BK,8)
    if cutz is not None:
        base=w.st[-1]
        for k in range(n0_,len(w.f)):
            o=int(w.f[k].min()) if len(w.f[k]) else 0; offs=np.cumsum([0]+[len(q) for q in w.p]); P=w.p[k]; f=w.f[k]-offs[k]; q=(P[f].mean(1)-np.asarray(p))@np.asarray(R)/KS; kp=q[:,2]<cutz; w.f[k]=w.f[k][kp]; w.mi[k]=w.mi[k][kp]; w.hid[k]=w.hid[k][kp]
def damage_pt(x,y,z,d): m=float(sm(1.15,2.1,np.array(z)))*d; k=np.exp(-((x-.42)/.50)**2); return (x,y-.05*m*k,z-.24*m*k)
