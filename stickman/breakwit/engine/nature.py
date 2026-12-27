"""Trees, grass, stones, water plants and a fish. Leaves are cut-out pictures on many small cards."""
from realcar import *
FOL=7
def tex(w,draw,A,B,seed=0):
    sf=cr.ImageSurface(cr.FORMAT_ARGB32,A,B); k=cr.Context(sf); draw(k,A,B,np.random.default_rng(seed)); a=rgba(sf).copy(); m=a[...,3]>40; a[~m,:3]=a[m,:3].mean(0) if m.any() else 0; return w.mat("ffffff",PIC,.85,tex=w.pic(a),wear=0,fr=0,sc=FOL)
def frond(c0,c1):
    def d(k,A,B,g):
        k.set_line_cap(cr.LINE_CAP_ROUND)
        def needles(x0,y0,x1,y1,n,l):
            for i in range(n):
                t=(i+g.random())/n; x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; a=math.atan2(y1-y0,x1-x0)
                for s in(-1,1): b=a+s*g.uniform(.55,.95); q=l*(1-.45*t)*g.uniform(.75,1.1); m=g.random(); k.set_source_rgb(*[u*(1-m)+v*m for u,v in zip(hx(c0)[:3],hx(c1)[:3])]); k.set_line_width(A*.013); k.move_to(x,y); k.line_to(x+q*cos(b),y+q*sin(b)); k.stroke()
        k.set_source_rgb(*hx("4a3524")[:3]); k.set_line_width(A*.022); k.move_to(A/2,B); k.line_to(A/2,B*.05); k.stroke()
        for i in range(15):
            t=i/15; y=B*(1-.92*t); L_=A*.50*(1-t)**.65+A*.05
            for s in(-1,1): needles(A/2,y,A/2+s*L_*.86,y-L_*.62,int(15*(1-t)+6),A*.085)
        needles(A/2,B*.98,A/2,B*.03,60,A*.10)
    return d
def leaves(cols):
    def d(k,A,B,g):
        for i in range(170):
            r=A*.42*g.random()**.55; a=g.uniform(0,6.3); x,y=A/2+r*cos(a),B/2+r*sin(a); c=hx(cols[g.integers(len(cols))]); m=g.uniform(.72,1.2); k.save(); k.translate(x,y); k.rotate(g.uniform(0,6.3)); s=A*g.uniform(.040,.062); k.move_to(-s,0); k.curve_to(-s*.4,-s*.75,s*.5,-s*.6,s*1.1,0); k.curve_to(s*.5,s*.6,-s*.4,s*.75,-s,0); k.set_source_rgb(*[min(1,q*m) for q in c[:3]]); k.fill(); k.restore()
    return d
def tuft(cols):
    def d(k,A,B,g):
        for i in range(64):
            x=A*g.uniform(.10,.90); h=B*g.uniform(.45,.97)*(1-.55*abs(x/A-.5)); l=A*g.uniform(-.13,.13)+(x-A/2)*.25; wd=A*g.uniform(.010,.017); c=hx(cols[g.integers(len(cols))]); gr=cr.LinearGradient(0,B,0,B-h); gr.add_color_stop_rgb(0,*[q*.45 for q in c[:3]]); gr.add_color_stop_rgb(1,*[min(1,q*1.15) for q in c[:3]]); k.set_source(gr); k.move_to(x-wd,B); k.curve_to(x-wd*.8,B-h*.5,x+l*.4,B-h*.8,x+l,B-h); k.curve_to(x+l*.4+wd,B-h*.75,x+wd,B-h*.5,x+wd,B); k.close_path(); k.fill()
    return d
class Cards:
    def __init__(s): s.P,s.N,s.U,s.S=[],[],[],[]
    def quad(s,P,N,v0,v1,seed): s.P.append(P); s.N.append(N); s.U.append(np.tile(np.array([[0,v0],[1,v0],[1,v1],[0,v1]],float),(len(P),1,1))); s.S.append(np.repeat(seed,4))
    def put(s,w,m):
        if not s.P: return
        P=np.concatenate(s.P).reshape(-1,3); N=np.concatenate(s.N).reshape(-1,3); N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6); U=np.concatenate(s.U).reshape(-1,2); q=np.arange(0,len(P),4); w.add(P,N,U,np.concatenate([np.c_[q,q+1,q+2],np.c_[q,q+2,q+3]]),m,seed=np.concatenate(s.S))
def upright(C,x,y,z,wd,h,g,lean=.12):
    n=len(x)
    for t in(0,1):
        a=g.uniform(0,pi,n)+t*pi/2; dx=np.c_[np.cos(a),0*a,np.sin(a)]*wd[:,None]/2; b=np.c_[x,y,z]; up=np.c_[g.uniform(-lean,lean,n),np.ones(n),g.uniform(-lean,lean,n)]*h[:,None]; P=np.stack([b-dx,b+dx,b+dx+up,b-dx+up],1); N=np.tile(np.array([0,1.,.15]),(n,4,1)); C.quad(P,N,0,1,g.random(n))
def fir(C,W_,x,y,z,h,g,hi=False):
    n=26 if hi else 15; nb=9 if hi else 7; t=(np.arange(n)+.5)/n; t=np.repeat(t,nb); az=np.tile(np.arange(nb)*2*pi/nb,n)+np.repeat(g.uniform(0,6.3,n),nb)+g.uniform(-.25,.25,n*nb); R_=h*.215*(1-t)**.80*g.uniform(.80,1.15,n*nb)+h*.018; y0=y+h*(.10+.90*t); o=np.c_[np.cos(az),0*az,np.sin(az)]; T_=np.c_[-np.sin(az),0*az,np.cos(az)]; up=.42*t-.10; p0=np.c_[np.full_like(az,x),y0,np.full_like(az,z)]; p1=p0+o*(R_*.55)[:,None]+np.c_[0*az,R_*.55*up,0*az]; p2=p0+o*R_[:,None]+np.c_[0*az,R_*(up-.30),0*az]; wd=(R_*.52+h*.012)[:,None]; sd=g.random(len(az))
    for roll in((0,.75) if hi else (.35,)):
        for sg in((1,-1) if hi and roll else (1,)):
            D_=T_*cos(roll)+np.array([0,1.,0])*sin(roll)*sg; nn=o*.55+np.array([0,.75,0])
            for a,b,v0,v1,k0,k1 in((p0,p1,0,.5,.75,1.),(p1,p2,.5,1,1.,.80)): C.quad(np.stack([a-D_*wd*k0,a+D_*wd*k0,b+D_*wd*k1,b-D_*wd*k1],1),np.repeat(nn[:,None],4,1),v0,v1,sd)
    W_.tube([(x,y-.5,z),(x,y+h*.5,z),(x,y+h*1.0,z)],np.array([h*.022,h*.014,h*.002]),W_.mat("4b382a",WOOD,.9,fr=0),8)
def broad(C,W_,x,y,z,h,g,n=230):
    bl=[(g.normal(0,.13)*h,h*g.uniform(.48,.82),g.normal(0,.13)*h,h*g.uniform(.17,.26)) for _ in range(7)]
    for bx,by,bz,r in bl:
        m=n//7; v=g.normal(0,1,(m,3)); v/=np.linalg.norm(v,axis=1,keepdims=True); c=np.array([x+bx,y+by,z+bz])+v*r*g.uniform(.72,1.02,(m,1))*np.array([1,.85,1]); a=np.cross(v,g.normal(0,1,(m,3))); a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(v,a); q=v*.55; a=a+q*g.uniform(-.7,.7,(m,1)); s_=h*g.uniform(.055,.085,(m,1)); C.quad(np.stack([c-a*s_-b*s_,c+a*s_-b*s_,c+a*s_+b*s_,c-a*s_+b*s_],1),np.repeat((v+np.array([0,.45,0]))[:,None],4,1),0,1,np.clip(.35+.45*v[:,1]+g.uniform(-.2,.2,m),0,1))
        W_.tube([(x,y+h*.28,z),(x+bx*.5,y+by*.75,z+bz*.5),(x+bx,y+by,z+bz)],np.array([h*.018,h*.011,h*.004]),W_.mat("5b4836",WOOD,.9,fr=0),7)
    W_.tube([(x,y-.5,z),(x+.01*h,y+h*.2,z),(x,y+h*.45,z)],np.array([h*.030,h*.022,h*.014]),W_.mat("5b4836",WOOD,.9,fr=0),9)
def rock(w,c,s_,m,g,n=20):
    a=np.linspace(-pi/2,pi/2,n//2+2); b=np.linspace(0,2*pi,n+1); A,B=np.meshgrid(a,b,indexing="ij"); D_=np.stack([np.cos(A)*np.cos(B),np.sin(A),np.cos(A)*np.sin(B)],2); f=1
    for q in range(5): v=g.normal(0,1,3); v/=np.linalg.norm(v); f=f+.17*np.sin((D_@v)*g.uniform(2,5)+g.uniform(0,6.3))/(1+.35*q)
    for _ in range(3): v=g.normal(0,1,3); v/=np.linalg.norm(v); h=D_@v*f; f=np.where(h>.80,f*.80/np.maximum(h,.01),f)
    w.push(c,rot(0,g.uniform(0,360))); w.grid(D_*f[...,None]*np.asarray(s_),m,flip=True); w.pop()
# the hill road: a long straight comes down the slope, then a tight left bend over the river. HIT is where a car without brakes meets the rail
AN=np.radians(25); UD=np.array([np.sin(AN),np.cos(AN)]); HIT=np.array([0.,-7.1]); RC_=14.; RO=RC_+2.75; ST=HIT-UD*math.sqrt(RO**2-RC_**2); CN=ST+RC_*np.array([np.cos(AN),-np.sin(AN)])
def road():
    a0=math.atan2(*(ST-CN)[::-1]); q=np.arange(0,2.35,.02); arc=CN+RC_*np.c_[np.cos(a0-q),np.sin(a0-q)]; e=arc[-1]-arc[-2]; e/=np.linalg.norm(e); pre=ST-UD*np.arange(78,0,-.3)[:,None]; post=arc[-1]+e*np.arange(.3,70,.3)[:,None]; P=np.concatenate([pre,arc,post]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]-78; y=2.98+.095*np.log1p(np.exp(-(s-2)/2.))*2.-.030*np.maximum(0,s-14); return P,s,y
RP,RS,RY=road(); from scipy.spatial import cKDTree; RT=cKDTree(RP)
RD=np.gradient(RP,axis=0); RD/=np.linalg.norm(RD,axis=1,keepdims=True); RN=np.c_[-RD[:,1],RD[:,0]]   # to the outside of the bend
if (RN[np.argmin(abs(RS-10))]@(CN-RP[np.argmin(abs(RS-10))]))>0: RN=-RN
def rpt(s,o=0.,h=0.): i=np.array([np.interp(s,RS,RP[:,k]+RN[:,k]*0) for k in(0,1)]); m=np.array([np.interp(s,RS,RN[:,k]) for k in(0,1)]); p=i+m*o; return np.array((p[0],float(np.interp(s,RS,RY))+h,p[1]))
def outz(x): d=np.clip(1-((x-CN[0])/(RO+1.2))**2,0,1); return np.where(np.abs(x-CN[0])<RO+1.2,CN[1]+(RO+1.2)*np.sqrt(d),-60)
def land(w,broken=True,near=True):
    g=np.random.default_rng(8); up=lambda z:2.98; X,Z=np.meshgrid(np.linspace(-62,62,560),np.linspace(6,-95,500),indexing="ij"); d,ix=RT.query(np.c_[X.ravel(),Z.ravel()]); d=d.reshape(X.shape); yr=RY[ix].reshape(X.shape); zb=np.maximum(-7.0,outz(X)); k=np.exp(-np.linspace(-3,3,41)**2); k/=k.sum(); z1=np.maximum(-7.0,outz(X[:,0])); z1=np.convolve(np.pad(z1,20,mode="edge"),k,"valid"); zb=z1[:,None]+3.9; t=np.clip((zb-Z)/3.9,0,1); base=-3.2+t*t*(3-2*t)*6.1; n_=sum(np.sin(X*f*.7+i*1.7+np.sin(Z*f))*np.cos(Z*f*.8+i)*a for i,(f,a) in enumerate(((.3,.35),(.8,.2),(1.9,.10),(4.1,.05),(9,.025),(17,.012)))); u=np.clip((zb-3.9-Z-3)/75,0,1); Y=base+n_*(.55+u*3)+u**1.05*36*(.60+.40*np.sin(X*.055+1.2)+.2*np.sin(X*.17)); m=1-sm(3.3,7.5,d); Y=Y*(1-m)+(yr-.05)*m; k0=(d<3.3)
    Y=np.where(Y<-.9,(Y+.9)*4.2-.9,Y); G=np.stack([X,Y,Z],2); from_=np.arange; i,j=(q.ravel() for q in np.meshgrid(range(559),range(499),indexing="ij")); a=i*500+j; du=np.gradient(G,axis=0); dv=np.gradient(G,axis=1); nn=np.cross(du,dv); nn/=np.linalg.norm(nn,axis=2,keepdims=True); nn*=np.sign(nn[...,1:2]); dirt=((Y<.50+.25*np.sin(X*1.3)+.12*np.sin(X*4.1))&(Z>zb-4.2))|((d>2.6)&(d<3.45)); mk=dirt[:-1,:-1].ravel()
    for q,m in((mk,w.mat("85705a",SOIL,.95,fr=0)),(~mk,w.mat("4d6a30",GRASS,.95,fr=0))): w.add(G,nn,np.stack([X,Z],2),np.concatenate([np.c_[a,a+500,a+501][q],np.c_[a,a+501,a+1][q]]),m,seed=.4)
    from scipy.interpolate import RegularGridInterpolator as RG; hy_=RG((X[:,0],-Z[0]),Y); hy=lambda x,z:hy_(np.c_[np.atleast_1d(x),-np.atleast_1d(z)])
    asph=w.mat("3b3d42",CONC,.9,wear=.9,fr=0); yl=w.mat("d9b43a",CLOTH,.8,fr=0); wh=w.mat("d2d2cb",CLOTH,.8,fr=0)
    def rib(o0,o1,h,m,s0=-78,s1=1e9,k_=2): q=(RS>=s0)&(RS<=s1); P=RP[q];N_=RN[q];y_=RY[q]; w.grid(np.stack([np.stack([P[:,0]+N_[:,0]*o,y_+h,P[:,1]+N_[:,1]*o],1) for o in np.linspace(o0,o1,k_)],1),m); w.grid(np.stack([np.stack([P[:,0]+N_[:,0]*o,y_+h,P[:,1]+N_[:,1]*o],1) for o in np.linspace(o0,o1,k_)],1),m,flip=True) if 0 else None
    rib(-2.95,2.95,.02,asph,k_=10); [rib(o-.05,o+.05,.027,yl) for o in(-.10,.10)]; [rib(o-.055,o+.055,.027,wh) for o in(-2.62,2.62)]
    for _ in range(700): s0=g.uniform(-45,45); o=g.choice([-1,1])*g.uniform(2.95,3.7); q=g.uniform(.012,.05); w.ball(rpt(s0,o,-.02),(q,q*.6,q),w.mat(g.choice(["8a8378","6d6a66"]),ROCK,.9,fr=0),6)
    dr=lambda x,z:RT.query(np.c_[np.atleast_1d(x),np.atleast_1d(z)])[0]; zbf=lambda x:np.interp(x,X[:,0],zb[:,0])
    # plants
    cf=[tex(w,frond(a_,b_),256,512,i_) for i_,(a_,b_) in enumerate((("1f4a2b","3c7a40"),("234f38","4a8a56"),("2c5226","5a8a3a")))]; CF=[Cards() for _ in cf]; cl=[tex(w,leaves(c_),256,256,i_) for i_,c_ in enumerate((("3f6f2a","5b8f38","77a845"),("4f7a2e","86a83e","a3b94c")))]; CL=[Cards() for _ in cl]; ct=[tex(w,tuft(c_),320,220,i_) for i_,c_ in enumerate((("4f7a2f","6d9a3c","8bb04c"),("5f8436","93a94a","b4b65c")))]; CT=[Cards() for _ in ct]
    k=0
    while k<210:
        x,z=g.uniform(-46,46),g.uniform(-72,-9)
        if dr(x,z)[0]<5.2 or z>zbf(x)-6.5: continue
        hi=z>-30; h=g.uniform(4.5,8.5); y=float(hy(x,z)[0]); k+=1
        if g.random()<.27: broad(CL[g.integers(2)],w,x,y,z,h*.80,g,420 if hi else 200)
        else: fir(CF[g.integers(3)],w,x,y,z,h*1.15,g,hi)
    for _ in range(120):   # bushes
        x,z=g.uniform(-26,26),g.uniform(-30,3); 
        if dr(x,z)[0]<4.1 or float(hy(x,z)[0])<.8 or abs(x-.6)<2.6 and z>-9: continue
        y=float(hy(x,z)[0]); r=g.uniform(.25,.60); m=70; v=g.normal(0,1,(m,3)); v/=np.linalg.norm(v,axis=1,keepdims=True); v[:,1]=np.abs(v[:,1]); c=np.array([x,y,z])+v*r*np.array([1.2,.9,1.2]); a_=np.cross(v,g.normal(0,1,(m,3))); a_/=np.linalg.norm(a_,axis=1,keepdims=True); b_=np.cross(v,a_); a_=a_+v*g.uniform(-.6,.6,(m,1)); s_=r*.42; CL[g.integers(2)].quad(np.stack([c-a_*s_-b_*s_,c+a_*s_-b_*s_,c+a_*s_+b_*s_,c-a_*s_+b_*s_],1),np.repeat((v+np.array([0,.4,0]))[:,None],4,1),0,1,np.clip(.2+.6*v[:,1],0,1))
    N_=52000 if near else 20000; x=g.uniform(-25,27,N_); z=np.where(g.random(N_)<.55,zbf(x)-g.uniform(.6,4.6,N_),g.uniform(-40,-8,N_)); y=hy(x,z); k=(y>.55)&(dr(x,z)>3.45); bare=(np.abs(x)<1.35)&(z>-6.8)&(z<-5.3)&broken&(g.random(N_)<.75); k&=~bare; x,y,z=x[k],y[k]-.03,z[k]; h=g.uniform(.16,.34,len(x))*np.where(z<-13,1.35,1); c_=g.integers(0,3,len(x)); [upright(CT[i_],x[q],y[q],z[q],h[q]*1.7,h[q],g) for i_,q in((0,c_<2),(1,c_==2))]
    for C,m in list(zip(CF,cf))+list(zip(CL,cl))+list(zip(CT,ct)): C.put(w,m)
    rk=[w.mat(c_,ROCK,.85,fr=0) for c_ in("7d8186","6c7078","958f84")]
    for _ in range(170): x=g.uniform(-26,26); z=float(zbf(x))-g.uniform(-.4,1.7); q=g.uniform(.08,.50); rock(w,(x,float(hy(x,z)[0])+q*.12,z),(q,q*.62,q*.85),rk[g.integers(3)],g)
    return hy,up
def far(w):   # the other side of the river
    g=np.random.default_rng(3); X,Z=np.meshgrid(np.linspace(-150,150,240),np.linspace(34,170,120),indexing="ij"); t=np.clip((Z-36)/90,0,1); Y=-1.5+t**.9*46*(.55+.35*np.sin(X*.035+2)+.18*np.sin(X*.09+Z*.03))+np.clip((Z-36)/6,0,1)*2; w.grid(np.stack([X,Y,Z],2),w.mat("55713c",GRASS,.95,fr=0),flip=True); c=[tex(w,frond("234f38","4a8a56"),128,256,3)]; C=Cards(); 
    for _ in range(520): i,j=g.integers(0,240),int(g.integers(6,112)); fir(C,w,X[i,j],Y[i,j],Z[i,j],g.uniform(6,11),g)
    C.put(w,c[0])
def riverbed(w,y=-3.4,R_=11,seed=2,z0=-13,z1=6,dense=1.):
    g=np.random.default_rng(seed); X,Z=np.meshgrid(np.linspace(-26,26,420),np.linspace(-30,14,360),indexing="ij"); Y=y+.28*np.sin(X*.5+np.sin(Z*.4))+.10*np.sin(X*1.7+Z*1.1)+.020*np.sin(Z*9+1.5*np.sin(X*1.2)+X)+.008*np.sin(Z*23+X*5); w.grid(np.stack([X,Y,Z],2),w.mat("c2aa7c",SOIL,.95,fr=0),flip=True)
    f=lambda x,z:y+.28*np.sin(x*.5+np.sin(z*.4))+.10*np.sin(x*1.7+z*1.1)
    M=[w.mat(c_,ROCK,.8,fr=0) for c_ in("6b6a60","8a8272","565f5c","9a8f7a","4e5a4a","77715f")]
    for _ in range(int(900*dense)): x,z=g.uniform(-R_,R_),g.uniform(z0,z1); q=g.uniform(.018,.075); w.ball((x,f(x,z)+q*.3,z),(q*g.uniform(.8,1.4),q*.6,q),M[g.integers(6)],8)
    for _ in range(int(170*dense)): x,z=g.uniform(-R_,R_),g.uniform(z0,z1); q=g.uniform(.10,.24)*(1+1.4*(g.random()<.16)); rock(w,(x,f(x,z)+q*.18,z),(q*1.15,q*.62,q),M[g.integers(6)],g,22)
    pl=[w.mat(c_,CLOTH,.7,fr=0) for c_ in("3c7a34","5a8f35","2f5f38","7a8a3a")]
    for _ in range(int(85*dense)):
        x,z=g.uniform(-R_,R_),g.uniform(z0,z1-1.5); hh=g.uniform(.5,1.7)
        for j in range(int(g.integers(9,17))):
            a=g.uniform(0,6.3); h=hh*g.uniform(.5,1.1); r0=g.uniform(0,.13); t=np.linspace(0,1,12); sw=.20*h*np.sin(t*g.uniform(2,3.6)+g.uniform(0,1))+.26*h*t**2; cx=x+r0*cos(a)+sw; cz=z+r0*sin(a)+.10*h*np.sin(t*3+a); cy=f(x,z)-.03+h*t*(1-.10*t); wd=.020*(1-t**2.2)+.002; b=g.uniform(0,3.1); P=np.stack([np.stack([cx-wd*cos(b),cy,cz-wd*sin(b)],1),np.stack([cx,cy+.004,cz+.004],1),np.stack([cx+wd*cos(b),cy,cz+wd*sin(b)],1)],1); w.grid(P,pl[g.integers(4)])
    for x,z,l,a in((-2.4,-4.8,2.8,.5),(3.2,-6.2,2.2,2.4)): w.tube([(x+l*q*cos(a),f(x+l*q*cos(a),z+l*q*sin(a))+.10+.05*np.sin(q*7),z+l*q*sin(a)) for q in np.linspace(0,1,14)],np.linspace(.13,.05,14),w.mat("4a3b2b",WOOD,.9,fr=0),14)
    return f
def fish3(w,c,R,k=1.,seed=0):
    A,B=1200,700
    def d(q,A,B):
        g=np.random.default_rng(5); gr=cr.LinearGradient(0,0,0,B)
        for t,c_ in((0,"efe6cf"),(.22,"e6d9ae"),(.42,"a9a45c"),(.60,"66733a"),(.80,"3c4a2a"),(1,"2c3822")): gr.add_color_stop_rgb(1-t,*hx(c_)[:3])
        q.set_source(gr); q.paint()
        for i in range(6): x=A*(.34+.095*i); q.move_to(x-A*.020,0); q.curve_to(x-A*.030,B*.3,x+A*.002,B*.55,x+A*.008,B*.72); q.curve_to(x+A*.030,B*.5,x+A*.028,B*.3,x+A*.030,0); q.close_path(); q.set_source_rgba(*hx("1e2a1a",.55)); q.fill()
        for i in range(58):
            for j in range(26): x=A*(.27+i*.0125+(j%2)*.00625); y=B*(.06+j*.034); q.new_sub_path(); q.arc(x,y,B*.021,-1.35,1.35); q.set_line_width(2.0); q.set_source_rgba(*hx("20281a",.42)); q.stroke(); q.new_sub_path(); q.arc(x-2.5,y,B*.017,-1.0,.4); q.set_line_width(1.6); q.set_source_rgba(1,1,.85,.25); q.stroke()
        for _ in range(260): x,y=A*g.uniform(.02,.95),B*g.uniform(.0,.45); q.arc(x,y,g.uniform(1.5,5),0,6.3); q.set_source_rgba(*hx("1a2014",.45)); q.fill()
        q.move_to(A*.255,B*.12); q.curve_to(A*.305,B*.35,A*.300,B*.65,A*.235,B*.90); q.set_line_width(9); q.set_source_rgba(*hx("2a2c1c",.85)); q.stroke(); q.move_to(A*.248,B*.14); q.curve_to(A*.295,B*.35,A*.290,B*.65,A*.228,B*.88); q.set_line_width(4); q.set_source_rgba(*hx("f0e3a8",.6)); q.stroke()
        q.move_to(A*.29,B*.44); q.curve_to(A*.5,B*.38,A*.75,B*.46,A*.98,B*.5); q.set_line_width(4); q.set_source_rgba(*hx("20281a",.6)); q.stroke()
        q.move_to(A*.0,B*.60); q.curve_to(A*.05,B*.60,A*.09,B*.64,A*.115,B*.70); q.set_line_width(8); q.set_source_rgba(*hx("2a1c14",.95)); q.stroke()
    sf=cr.ImageSurface(cr.FORMAT_ARGB32,A,B); d(cr.Context(sf),A,B); sk=w.mat("ffffff",PIC,.22,tex=w.pic(rgba(sf)),wear=0,fr=0)
    H_=pc((0,.018),(.03,.060),(.10,.120),(.22,.170),(.38,.190),(.55,.165),(.72,.105),(.86,.055),(.94,.042),(1,.045)); u=np.concatenate([np.linspace(0,.08,20),np.linspace(.08,1,60)[1:]]); a=np.linspace(-pi/2,pi/2,40); 
    with w.push(c,R,k):
        for s_ in(-1,1):
            h=H_(u)[:,None]; P=np.stack([np.repeat((u-.5)[:,None],40,1),h*np.sin(a)[None]*np.where(np.sin(a)<0,.92,1.05)[None]+.012*np.sin(u*3)[:,None],s_*h*.46*np.cos(a)[None]**.85*np.clip(1.1-.6*u,.35,1)[:,None]],2); n=np.cross(np.gradient(P,axis=0),np.gradient(P,axis=1)); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9); n=np.where((n[...,2:3]*s_)<0,-n,n); i,j=(q.ravel() for q in np.meshgrid(range(len(u)-1),range(39),indexing="ij")); b=i*40+j; w.add(P,n,np.stack([np.repeat(u[:,None],40,1),np.repeat((np.sin(a)*.5+.5)[None],len(u),0)],2),np.concatenate([np.c_[b,b+40,b+41],np.c_[b,b+41,b+1]]),sk)
        def fin(pts,rays,col,z=0,rz=0,ry=0,o=(0,0,0)):
            def dr(q,A_,B_,g):
                f=lambda p:(p[0]*A_,(1-p[1])*B_); q.move_to(*f(pts[0])); [q.line_to(*f(p_)) for p_ in pts[1:]]; q.close_path(); gr=cr.LinearGradient(0,B_,0,0); c_=hx(col); gr.add_color_stop_rgb(0,*[v*.55 for v in c_[:3]]); gr.add_color_stop_rgb(1,*[min(1,v*1.15) for v in c_[:3]]); q.set_source(gr); q.fill_preserve(); q.clip()
                for i in range(rays): t=i/(rays-1); q.move_to(A_*(.25+.5*t) if o[1]!=9 else 0,B_); q.line_to(A_*(t*1.3-.05),0); q.set_line_width(3); q.set_source_rgba(*hx("2a2414",.55)); q.stroke()
            return tex(w,dr,300,260)
        w.quad((-.02,.225,0),.40,.17,fin([(0,0),(.10,.75),(.22,1),(.40,.80),(.62,.62),(.85,.42),(1,.05),(1,0)],15,"8a7a34")); w.quad((.20,-.150,0),.18,.12,fin([(0,1),(1,1),(.95,.55),(.55,0),(.25,.3)],8,"d0702a")); w.quad((.565,.012,0),.20,.30,fin([(0,.40),(.35,.72),(.95,1),(.72,.5),(.95,0),(.35,.28),(0,.60)],12,"c8702c")); w.quad((-.10,-.05,.090),.19,.12,fin([(0,.45),(.35,1),(1,.72),(.85,.25),(.35,0),(0,.35)],9,"d98a3a"),rot(0,-32,-22)); w.quad((-.08,-.185,.03),.15,.11,fin([(0,1),(.7,1),(1,.35),(.6,0)],7,"d0702a"),rot(18,0,0))
        for s_ in(-1,1): e=(-.375,.040,s_*.062); w.ball(e,(.031,.031,.018),w.mat("d8b13c",ro=.08,wear=0,fr=0),24); w.ball((e[0]-.003,e[1]-.002,e[2]+s_*.010),(.0185,.0185,.012),w.mat("08080a",ro=.02,wear=0,fr=0),20); w.ball((e[0]-.010,e[1]+.009,e[2]+s_*.0205),(.0045,.0045,.002),w.mat("ffffff",GLOW,1,em=1.6),10); w.torus(.031,.0035,w.mat("2c3822",CLOTH,.6,fr=0),e,None,30,8)
