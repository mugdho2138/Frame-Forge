"""studio3d kit: bevelled, worn, lit things + ink people. Metres, y up, camera looks where you say."""
import ctypes,numpy as np,cairocffi as cr,cv2,math,time,os
from math import sin,cos,pi,radians
L=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),"libtrace.so"))
PAINT,WOOD,CONC,STEEL,PIC,SOIL,GRASS,GLOW,CLOTH,ROCK=range(10)
def lin(c):
    if isinstance(c,str): c=[int(c[i:i+2],16)/255 for i in(0,2,4)]
    return np.asarray(c,float)**2.2
def nz(v): v=np.asarray(v,float); return v/max(1e-12,np.linalg.norm(v))
def rot(x=0,y=0,z=0):
    a,b,c=radians(x),radians(y),radians(z)
    return np.array([[cos(b),0,sin(b)],[0,1,0],[-sin(b),0,cos(b)]])@np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])@np.array([[cos(c),-sin(c),0],[sin(c),cos(c),0],[0,0,1]])
def _cube(k):
    ang=np.concatenate([np.linspace(-45,0,k),np.linspace(0,45,k)]); sg=np.r_[-np.ones(k),np.ones(k)]; n=2*k; F=[]; Dd=[]; Ss=[]; f=[]; o=0
    t=np.tan(np.radians(ang))
    for ax in range(3):
        for s in(-1,1):
            u,v=[(1,2),(2,0),(0,1)][ax]; A,B=np.meshgrid(t,t,indexing="ij"); SA,SB=np.meshgrid(sg,sg,indexing="ij")
            d=np.zeros((n,n,3)); d[...,ax]=s; d[...,u]=A; d[...,v]=B; q=np.zeros((n,n,3)); q[...,ax]=s; q[...,u]=SA; q[...,v]=SB
            Dd.append((d/np.linalg.norm(d,axis=2,keepdims=True)).reshape(-1,3)); Ss.append(q.reshape(-1,3))
            i,j=(x.ravel() for x in np.meshgrid(range(n-1),range(n-1),indexing="ij")); a=o+i*n+j; f+=[np.c_[a,a+n,a+n+1],np.c_[a,a+n+1,a+1]]; o+=n*n
    return np.concatenate(Dd),np.concatenate(Ss),np.concatenate(f)
CUBE={k:_cube(k) for k in(2,3,4)}
class World:
    def __init__(s): s.p,s.n,s.uv,s.sd,s.f,s.mi,s.hid=[],[],[],[],[],[],[]; s.o=0; s.m=[]; s.mk={}; s.tx=[]; s.st=[(np.eye(3),np.zeros(3))]; s.r=np.random.default_rng(5); s.people=[]
    def mat(s,c,kind=PAINT,ro=.45,me=0,wear=.5,sc=1,em=0,tex=0,fr=1):
        k=(tuple(lin(c)),kind,ro,me,wear,sc,em,tex,fr)
        if k not in s.mk: s.mk[k]=len(s.m); s.m.append([*k[0],ro,me,kind,tex,em,wear,sc,fr,0])
        return s.mk[k]
    def push(s,p=(0,0,0),R=None,k=1): A,t=s.st[-1]; s.st.append((A@(np.eye(3) if R is None else R)*k,A@np.asarray(p,float)+t)); return s
    def pop(s): s.st.pop()
    def __enter__(s): return s
    def __exit__(s,*a): s.pop()
    def add(s,p,n,uv,f,m,edge=None,hid=0,seed=None):
        A,t=s.st[-1]; p=np.asarray(p,float).reshape(-1,3); n=np.asarray(n,float).reshape(-1,3); k=np.linalg.norm(A[:,0])
        s.p.append(p@A.T+t); s.n.append(n@A.T/k); s.uv.append(np.asarray(uv,float).reshape(-1,2)); e=np.zeros(len(p)) if edge is None else edge
        s.sd.append(np.c_[np.full(len(p),s.r.random() if seed is None else seed),e]); f=np.asarray(f).reshape(-1,3); s.f.append(f+s.o); s.mi.append(np.full(len(f),m)); s.hid.append(np.full(len(f),hid,"i1")); s.o+=len(p); return s
    def box(s,c,d,m,r=.012,R=None,k=3):
        D,S,F=CUBE[k]; h=np.asarray(d,float)/2; r=min(r,h.min()*.98); p=S*(h-r)+D*r; ed=(1-np.abs(D).max(1))/(1-.577); ed=np.clip(ed*2.2,0,1)
        a=int(np.argmax(h)); q=np.abs(S); b,c2=[(1,2),(0,2),(0,1)][a]; uv=np.c_[p[:,a],p[:,b]+p[:,c2]*1.0]
        with s.push(c,R): s.add(p,D,uv,F,m,ed)
        return s
    def grid(s,P,m,closed=False,flip=False,edge=None,seed=None):
        P=np.asarray(P,float)
        if closed: P=np.concatenate([P,P[:,:1]],1)
        a,b,_=P.shape; du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1)
        if closed: dv[:,0]=dv[:,-1]=(P[:,1]-P[:,-2])/2
        n=np.cross(du,dv)*(-1 if flip else 1); l=np.linalg.norm(n,axis=2,keepdims=True); n=n/np.maximum(l,1e-12)
        lu=np.r_[0,np.linalg.norm(np.diff(P[:,b//2],axis=0),axis=1).cumsum()]; lv=np.r_[0,np.linalg.norm(np.diff(P[a//2],axis=0),axis=1).cumsum()]
        uv=np.stack(np.meshgrid(lu,lv,indexing="ij"),-1); i,j=(x.ravel() for x in np.meshgrid(range(a-1),range(b-1),indexing="ij")); q=i*b+j
        return s.add(P,n,uv,np.concatenate([np.c_[q,q+b,q+b+1],np.c_[q,q+b+1,q+1]]),m,None if edge is None else np.repeat(edge,b),seed=seed)
    def tube(s,pts,r,m,n=12,cap=True):
        pts=np.asarray(pts,float); r=np.broadcast_to(np.asarray(r,float),len(pts)).copy()
        if cap: e=nz(pts[1]-pts[0]); g=nz(pts[-1]-pts[-2]); pts=np.concatenate([[pts[0]-e*1e-5]*1,pts,[pts[-1]+g*1e-5]]); r=np.r_[1e-5,r,1e-5]
        d=np.gradient(pts,axis=0); 
        if cap: d[0]=d[1]=pts[2]-pts[1]; d[-1]=d[-2]=pts[-2]-pts[-3]
        x=np.cross(d[0],(0,1,0) if abs(nz(d[0])[1])<.9 else(1,0,0)); a=np.arange(n)*2*pi/n; P=[]
        for p,q,w in zip(pts,d,r): q=nz(q); x=nz(x-q*(x@q)); y=np.cross(q,x); P.append(p+w*(np.cos(a)[:,None]*x+np.sin(a)[:,None]*y))
        if cap:
            s.grid(P[1:-1],m,True,True)
            for z in(0,-1):
                q=nz(d[z])*(1 if z else -1); c=pts[z]; ring=np.asarray(P[1 if z==0 else -2]); s.add(np.r_[[c],ring],np.tile(q,(n+1,1)),np.r_[[c[:2]],ring[:,:2]],[[0,1+i,1+(i+1)%n] for i in range(n)],m)
            return s
        return s.grid(P,m,True,True)
    def lathe(s,prof,m,n=32,c=(0,0,0),R=None,a0=0,a1=2*pi,sharp=True):
        """prof (radius,height) list; axis y. sharp: every segment is its own face"""
        full=abs(a1-a0-2*pi)<1e-6; a=np.linspace(a0,a1,n+1); r=np.asarray(prof,float)
        with s.push(c,R):
            segs=[r[i:i+2] for i in range(len(r)-1)] if sharp else [r]; sd=s.r.random()
            for g in segs: s.grid(np.stack([g[:,:1]*np.cos(a),np.repeat(g[:,1:],n+1,1),g[:,:1]*np.sin(a)],2),m,seed=sd,edge=np.array([1.]*2) if len(g)==2 and np.linalg.norm(g[1]-g[0])<.03 else None)
        return s
    def torus(s,R0,r,m,c=(0,0,0),R=None,n=48,k=12,a0=0,a1=2*pi):
        a=np.linspace(a0,a1,n+1)[:,None]; b=np.linspace(0,2*pi,k+1)[None]
        with s.push(c,R): s.grid(np.stack([(R0+r*np.cos(b))*np.cos(a),(R0+r*np.cos(b))*np.sin(a),np.broadcast_to(r*np.sin(b),(n+1,k+1))],2),m)
        return s
    def ball(s,c,r,m,n=20): 
        a=np.linspace(-pi/2,pi/2,n//2+1); r=np.broadcast_to(np.asarray(r,float),3); b=np.linspace(0,2*pi,n+1)
        u=np.stack([np.cos(a)[:,None]*np.cos(b),np.repeat(np.sin(a)[:,None],n+1,1),np.cos(a)[:,None]*np.sin(b)],2)
        with s.push(c): s.add(u*r,u/r/np.linalg.norm(u/r,axis=2,keepdims=True),np.zeros((u.shape[0]*u.shape[1],2)),[t for i in range(n//2) for j in range(n) for t in((i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1),(i*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1))],m)
        return s
    def bolt(s,c,r,m,R=None):
        """hex bolt on washer, axis +z"""
        with s.push(c,(np.eye(3) if R is None else R)@rot(90)):
            s.lathe([(r*1.55,0),(r*1.55,r*.22),(r*1.45,r*.3),(0,r*.3)],m,16); t=s.r.random()*6
            s.lathe([(r,r*.3),(r,r*.95),(r*.82,r*1.15),(0,r*1.15)],m,6,a0=t,a1=t+2*pi)
        return s
    def pic(s,img): h,w=img.shape[:2]; s.tx.append(np.ascontiguousarray(img,"u1")); return len(s.tx)-1
    def quad(s,c,w,h,m,R=None,hid=0):
        with s.push(c,R): s.add([[-w/2,-h/2,0],[w/2,-h/2,0],[w/2,h/2,0],[-w/2,h/2,0]],[[0,0,1]]*4,[[0,0],[1,0],[1,1],[0,1]],[[0,1,2],[0,2,3]],m,hid=hid)
        return s
    def sign(s,c,w,h,draw,R=None,px=600,wear=1,em=0,ro=.5):
        """draw(k,W,H) paints with cairo on a W x H picture"""
        W_,H_=(int(px*w/h),px) if w>=h else (max(8,int(px*w/h)),px); sf=cr.ImageSurface(cr.FORMAT_ARGB32,W_,H_); k=cr.Context(sf); draw(k,W_,H_)
        t=s.pic(rgba(sf)); return s.quad(c,w,h,s.mat("ffffff",PIC,ro,0,wear,1,em,t),R)
    def lamp(s,c,w,h,col,power,R=None): return s.quad(c,w,h,s.mat(col,GLOW,1,em=power),R)
def rgba(sf):
    a=np.frombuffer(sf.get_data(),"u1").reshape(sf.get_height(),sf.get_stride()//4,4).astype(float); al=np.maximum(a[...,3:],1)/255; return np.dstack([np.clip(a[...,2::-1]/al,0,255),a[...,3]]).astype("u1")
def hx(c,a=1): return (int(c[:2],16)/255,int(c[2:4],16)/255,int(c[4:6],16)/255,a)
def text(k,s,x,y,size,col="221a18",font="Anton",bold=False,mid=True,sx=1):
    k.save(); k.select_font_face(font,cr.FONT_SLANT_NORMAL,cr.FONT_WEIGHT_BOLD if bold else cr.FONT_WEIGHT_NORMAL); k.set_font_size(size); e=k.text_extents(s); k.translate(x-(e[2]/2+e[0])*sx*mid,y); k.scale(sx,1); k.move_to(0,0); k.set_source_rgba(*hx(col)); k.show_text(s); k.restore()
def rr(k,x,y,w,h,r):
    k.new_sub_path(); k.arc(x+w-r,y+r,r,-pi/2,0); k.arc(x+w-r,y+h-r,r,0,pi/2); k.arc(x+r,y+h-r,r,pi/2,pi); k.arc(x+r,y+r,r,pi,1.5*pi); k.close_path()
class Cam:
    def __init__(s,eye,at,fov,ap=0,focus=None):
        s.eye=np.array(eye,float); s.f=nz(np.array(at,float)-s.eye); s.r=nz(np.cross(s.f,(0,1,0))); s.u=np.cross(s.r,s.f); s.fov=radians(fov); s.ap=ap; s.foc=focus or np.linalg.norm(np.array(at)-s.eye)
    def proj(s,p,W,H): d=np.asarray(p,float)-s.eye; z=d@s.f; k=H/2/math.tan(s.fov/2)/z; return W/2+d@s.r*k,H/2-d@s.u*k,k,z
def render(w,cam,W,H,spp,sun=(.4,.8,.4),sunc=(0,0,0),sunr=.02,zen=(.10,.27,.70),hor=(.55,.75,.95),gain=1,fogc=(0,0,0),fog=0,frost=0):
    for q in w.people:  # shadows of ink people
        S=560; m=q["span"]; sf=cr.ImageSurface(cr.FORMAT_ARGB32,S,S); k=cr.Context(sf); k.translate(S/2,S*.9); k.scale(S/m,S/m); q["draw"](k); t=w.pic(rgba(sf)); R=np.c_[cam.r,(0,1,0),np.cross(cam.r,(0,1,0))]
        w.quad(np.array(q["at"])+np.array([0,m*.4,0]),m,m,w.mat("ffffff",PIC,.8,tex=t),R,hid=1)
    p,n,uv,sd=[np.concatenate(x).astype("f4") for x in(w.p,w.n,w.uv,w.sd)]; f=np.concatenate(w.f).astype("u4").copy(); mi=np.concatenate(w.mi).astype("i4").copy(); hid=np.concatenate(w.hid).copy(); ms=np.array(w.m,"f4")
    c=np.concatenate([cam.eye,cam.r,cam.u,cam.f,[cam.fov,cam.ap,cam.foc],sun,sunc,[sunr],zen,hor,[gain],fogc,[fog,frost]]).astype("f4")
    P=lambda a:a.ctypes.data_as(ctypes.c_void_p); o,al,no=[np.zeros((H,W,3),"f4") for _ in range(3)]; dp=np.zeros((H,W),"f4")
    tw=np.array([x.shape[1] for x in w.tx] or[1],"i4"); th=np.array([x.shape[0] for x in w.tx] or[1],"i4"); tp=(ctypes.c_void_p*max(1,len(w.tx)))(*[x.ctypes.data for x in w.tx])
    t=time.time(); L.render(len(p),P(p),P(n),P(uv),P(sd),len(f),P(f),P(mi),P(hid),P(ms),len(w.tx),P(tw),P(th),tp,P(c),W,H,spp,P(o),P(al),P(no),P(dp)); t1=time.time()
    from pyoidn import denoise
    o=np.ascontiguousarray(o); al=np.clip(al,0,1); 
    try: d=np.asarray(denoise(o,albedo=al,normal=no,hdr=True))
    except TypeError: d=np.asarray(denoise(color=o,albedo=al,normal=no))
    print(f"{len(f)} tris, trace {t1-t:.0f}s, denoise {time.time()-t1:.0f}s",flush=True); return d,al,no,dp
def finish(w,cam,res,expo=1,sat=1.12,ink=.22,caption=None,cap_y=.705,bloom=.10,tint=(1,1,1),vig=.16):
    d,al,no,dp=res; H,W=dp.shape; x=np.maximum(d,0)*expo*np.array(tint)
    b=cv2.GaussianBlur(cv2.resize(np.maximum(x-1.0,0).clip(0,6).astype("f4"),(W//4,H//4),interpolation=cv2.INTER_AREA),(0,0),W/90); x=x+bloom*cv2.resize(b,(W,H))*2
    a=x*(2.51*x*.62+.03)/(x*(2.43*.62*x+.59)+.14)*1.0 if False else (x*.75*(2.51*x*.75+.03))/(x*.75*(2.43*x*.75+.59)+.14); a=np.clip(a,0,1)**(1/2.2)
    g=a@np.array([.3,.59,.11]); a=np.clip(g[...,None]+(a-g[...,None])*sat,0,1)
    # painter's edge: thin dark line where depth or facing jumps
    z=np.log(np.maximum(dp,.05)).astype("f4"); e=np.abs(cv2.Laplacian(z,cv2.CV_32F,ksize=1)); e=np.clip((e-.012)*22,0,1); en=np.linalg.norm(cv2.Sobel(no,cv2.CV_32F,1,0,ksize=1),axis=2)+np.linalg.norm(cv2.Sobel(no,cv2.CV_32F,0,1,ksize=1),axis=2); en=np.clip((en-.55)*.9,0,1)
    a=a*(1-ink*np.maximum(e,en*.7)[...,None]); a=(a*255).astype("u1")
    for q in sorted(w.people,key=lambda q:-cam.proj(q["at"],W,H)[3]):
        X,Y,k,Z=cam.proj(q["at"],W,H); sf=cr.ImageSurface(cr.FORMAT_ARGB32,W,H); c=cr.Context(sf); c.translate(X,Y); c.scale(k,k); q["draw"](c); s=np.frombuffer(sf.get_data(),"u1").reshape(H,W,4).astype("f4")/255
        mask=cv2.GaussianBlur((dp>Z-q.get("bias",.05)).astype("f4"),(0,0),.6)[...,None]
        if q.get("front"): mask=1
        col=s[...,2::-1]*np.array(q.get("light",(1,1,1))); a=(a*(1-s[...,3:]*mask)+np.clip(col,0,1)*mask*255).clip(0,255)
    yy,xx=np.mgrid[:H,:W]; v=1-vig*np.clip(((xx/W-.5)**2*1.6+(yy/H-.5)**2*1.5)*2.2,0,1); a=(a*v[...,None]).clip(0,255).astype("u1")
    if caption:
        sf=cr.ImageSurface(cr.FORMAT_ARGB32,W,H); c=cr.Context(sf); c.select_font_face("Archivo Black"); c.set_font_size(W*.068); e=c.text_extents(caption); c.move_to(W/2-e[2]/2-e[0],H*cap_y); c.text_path(caption); c.set_line_join(cr.LINE_JOIN_ROUND); c.set_line_width(W*.016); c.set_source_rgb(.05,.04,.06); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.fill(); s=np.frombuffer(sf.get_data(),"u1").reshape(H,W,4)/255.; a=(a*(1-s[...,3:])+s[...,2::-1]*255).astype("u1")
    return a
# ---------------------------------------------------------------- ink people. local metres, y DOWN, feet at 0
INK="20151c"
def limb(k,pts,w,col,o=.018):
    def path():
        k.move_to(*pts[0])
        if len(pts)==3: a,b,c=pts; t=.72; k.line_to(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t); k.curve_to(*b,*b,b[0]+(c[0]-b[0])*(1-t),b[1]+(c[1]-b[1])*(1-t)); k.line_to(*c)
        else: [k.line_to(*p) for p in pts[1:]]
    k.set_line_cap(cr.LINE_CAP_ROUND); k.set_line_join(cr.LINE_JOIN_ROUND)
    path(); k.set_line_width(w+2*o); k.set_source_rgba(*hx(INK)); k.stroke(); path(); k.set_line_width(w); k.set_source_rgba(*hx(col)); k.stroke()
def fillink(k,col,o=.02): k.set_source_rgba(*hx(col)); k.fill_preserve(); k.set_line_width(o); k.set_source_rgba(*hx(INK)); k.set_line_join(cr.LINE_JOIN_ROUND); k.stroke()
def hand(k,p,a,skin,grip=True,r=.047):
    k.save(); k.translate(*p); k.rotate(a); rr(k,-r*1.0,-r*.95,r*2.1,r*1.9,r*.85); fillink(k,skin,.018)
    k.set_line_width(.011)
    for i in(-.35,.25): k.move_to(r*1.02,r*i); k.line_to(r*.35,r*i); k.stroke()
    k.move_to(-r*.3,-r*.8); k.curve_to(r*.1,-r*1.5,r*.9,-r*1.3,r*.55,-r*.45); fillink(k,skin,.015); k.restore()
def boot(k,p,d,col="2a2430"):
    x,y=p; k.save(); k.translate(x,y); k.scale(d,1); k.move_to(-.055,-.10); k.line_to(.05,-.10); k.curve_to(.06,-.05,.17,-.06,.17,0); k.line_to(-.06,0); k.close_path(); fillink(k,col,.018); k.set_source_rgba(*hx("5a5162")); k.set_line_width(.012); k.move_to(-.045,-.018); k.line_to(.15,-.018); k.stroke(); k.restore()
def person(k,q):
    """q: hip,neck,head (centre),tilt,arms [(shoulder..hand)],legs, look, mouth, brow, skin, hair, suit, scarf"""
    skin,suit,sh=q["skin"],q["suit"],q["suit2"]; hip,neck,head=map(np.array,(q["hip"],q["neck"],q["head"])); d=q.get("face",1); R=q.get("R",.235)
    def arm(a): 
        S,E,Hd=a["p"]; limb(k,a["p"],.066,suit); v=np.array(Hd)-np.array(E); u=v/np.linalg.norm(v); c=np.array(Hd)-u*.035; limb(k,[tuple(c-u*.02),tuple(c)],.074,sh,.016); hand(k,tuple(np.array(Hd)+u*.03),a.get("a",math.atan2(v[1],v[0])),skin)
    for a in q["arms"]:
        if a.get("back"): arm(a)
    for g in q["legs"]: limb(k,g["p"],.082,suit if not g.get("back") else sh); boot(k,(g["p"][2][0],g["p"][2][1]+.05),g.get("d",d))
    # torso: a bean between neck and hip
    v=hip-neck; ln=np.linalg.norm(v); k.save(); k.translate(*neck); k.rotate(math.atan2(v[1],v[0])-pi/2)
    w0,w1=.115,.135
    def tor(): k.move_to(-w0,.03); k.curve_to(-w0*.9,-.045,w0*.9,-.045,w0,.03); k.curve_to(w1*1.1,ln*.4,w1*1.05,ln*.8,w1*.95,ln+.02); k.curve_to(w1*.6,ln+.07,-w1*.6,ln+.07,-w1*.95,ln+.02); k.curve_to(-w1*1.05,ln*.8,-w1*1.1,ln*.4,-w0,.03); k.close_path()
    tor(); k.set_source_rgba(*hx(suit)); k.fill(); k.save(); tor(); k.clip(); k.set_source_rgba(*hx(sh)); k.move_to(d*-.05,-.1); k.curve_to(d*-.09,ln*.5,d*-.05,ln,d*-.02,ln+.1); k.line_to(d*-.3,ln+.1); k.line_to(d*-.3,-.1); k.fill()
    k.set_source_rgba(*hx("ffffff",.10)); k.rectangle(d*.085-.012,.05,.024,ln*.8); k.fill()
    k.set_source_rgba(*hx("e9c46a")); k.set_line_width(.009); k.move_to(d*.02,.03); k.line_to(d*.02,ln*.86); k.stroke(); k.set_source_rgba(*hx("3a2a20")); k.rectangle(-.2,ln*.84,.4,.05); k.fill(); k.set_source_rgba(*hx("e9c46a")); rr(k,d*.02-.028,ln*.835,.056,.06,.01); k.set_line_width(.012); k.stroke(); k.restore()
    # chest pocket and patch
    k.set_source_rgba(*hx(INK)); k.set_line_width(.008); rr(k,d*.055-.03,ln*.30,.065,.075,.01); k.stroke(); k.arc(d*-.055,ln*.33,.036,0,2*pi); fillink(k,q.get("patch","f4b83f"),.01); k.move_to(d*-.055,ln*.33-.022); k.line_to(d*-.055+.014,ln*.33+.016); k.line_to(d*-.055-.014,ln*.33+.016); k.close_path(); k.set_source_rgba(*hx("b8322a")); k.fill()
    tor(); k.set_source_rgba(*hx(INK)); k.set_line_width(.022); k.stroke()
    k.move_to(-.10,-.02); k.curve_to(-.05,.055,.05,.055,.10,-.02); k.curve_to(.06,-.06,-.06,-.06,-.10,-.02); fillink(k,q["scarf"],.016); k.move_to(d*.0,.02); k.line_to(d*.065,.105); k.line_to(d*-.015,.10); k.close_path(); fillink(k,q["scarf"],.014); k.restore()
    # head
    k.save(); k.translate(*head); k.rotate(q.get("tilt",0)); k.scale(R,R)
    k.set_line_width(.09); q.get("behind",lambda k,q,d:0)(k,q,d)
    k.arc(-d*.93,.12,.17,0,2*pi); fillink(k,skin,.08)
    def hd(): k.move_to(-.96,-.1); k.curve_to(-1.0,-1.05,1.0,-1.05,.98,-.1); k.curve_to(1.02,.55,.62,.98,0,.98); k.curve_to(-.62,.98,-1.0,.55,-.96,-.1); k.close_path()
    hd(); k.set_source_rgba(*hx(skin)); k.fill(); k.save(); hd(); k.clip()
    k.set_source_rgba(*hx(q["skin2"],.75)); k.move_to(-d*.45,-1.2); k.curve_to(-d*.95,.2,-d*.6,.9,d*.5,1.02); k.line_to(-d*1.3,1.3); k.line_to(-d*1.3,-1.2); k.fill()
    for x in(-.42,.62): 
        g=cr.RadialGradient(d*x,.40,0,d*x,.40,.24); g.add_color_stop_rgba(0,*hx("ee6a4f",.42)); g.add_color_stop_rgba(1,*hx("ee6a4f",0)); k.set_source(g); k.paint()
    k.restore(); hd(); k.set_source_rgba(*hx(INK)); k.set_line_width(.095); k.stroke()
    lx,ly=q.get("look",(0,0)); op=q.get("open",1)
    for i,x in enumerate((-.22,.44)):
        x*=d; er=.235; k.save(); k.translate(x,-.03); k.save(); k.scale(1,1.12); k.arc(0,0,er,0,2*pi); k.restore(); k.set_source_rgb(1,1,1); k.fill_preserve(); k.save(); k.clip_preserve(); k.new_path(); k.arc(lx*.12,ly*.13,.105*q.get("pup",1),0,2*pi); k.set_source_rgba(*hx(INK)); k.fill(); k.arc(lx*.12+.04,ly*.13-.045,.034,0,2*pi); k.set_source_rgb(1,1,1); k.fill()
        lid=1-op
        if lid>0: k.rectangle(-er*1.2,-er*1.2,er*2.4,er*2.4*lid); k.set_source_rgba(*hx(skin)); k.fill(); k.set_source_rgba(*hx(INK)); k.set_line_width(.06); k.move_to(-er,-er*1.2+er*2.4*lid); k.line_to(er,-er*1.2+er*2.4*lid); k.stroke()
        k.restore(); k.save(); k.scale(1,1.12); k.new_path(); k.arc(0,0,er,0,2*pi); k.restore(); k.set_line_width(.062); k.set_source_rgba(*hx(INK)); k.stroke(); k.restore()
        b=q.get("brow",0); by=-.40-q.get("up",0)*.08; s=1 if i else -1; k.set_line_cap(cr.LINE_CAP_ROUND); k.set_line_width(.10); k.set_source_rgba(*hx(q.get("browc",INK))); k.move_to(x-.2,by+(b*.13*s*d*-1)*-1*-1); k.curve_to(x-.07,by-.05,x+.07,by-.05,x+.2,by-(b*.13*s*d*-1)*-1*-1); k.stroke()
    k.set_line_width(.055); k.set_source_rgba(*hx(INK)); k.move_to(d*.14,.17); k.curve_to(d*.26,.22,d*.24,.30,d*.12,.29); k.stroke()
    mx=d*.12; mo=q.get("mouth","flat"); k.set_line_width(.06)
    if mo=="grit": rr(k,mx-.27,.47,.54,.24,.09); fillink(k,"ffffff",.06); k.set_line_width(.035); [ (k.move_to(mx-.27+.108*j,.48),k.line_to(mx-.27+.108*j,.70),k.stroke()) for j in range(1,5)]; k.move_to(mx-.26,.59); k.line_to(mx+.26,.59); k.stroke()
    elif mo=="o": k.save(); k.translate(mx,.58); k.scale(.13,.16); k.arc(0,0,1,0,2*pi); k.restore(); fillink(k,"6d1f25",.06)
    elif mo=="smile": k.move_to(mx-.25,.48); k.curve_to(mx-.12,.68,mx+.14,.68,mx+.27,.46); k.stroke()
    elif mo=="grin": k.move_to(mx-.30,.44); k.curve_to(mx-.1,.52,mx+.12,.52,mx+.32,.42); k.curve_to(mx+.27,.80,mx-.22,.82,mx-.30,.44); k.close_path(); fillink(k,"ffffff",.06)
    elif mo=="wob": k.move_to(mx-.24,.56); k.curve_to(mx-.12,.44,mx-.06,.68,mx+.04,.56); k.curve_to(mx+.1,.48,mx+.16,.62,mx+.24,.54); k.stroke()
    else: k.move_to(mx-.18,.55); k.line_to(mx+.2,.53); k.stroke()
    q["hair"](k,q,d)
    for x,y in q.get("sweat",[]):
        k.move_to(x,y-.17); k.curve_to(x+.03,y-.06,x+.10,y-.02,x+.08,y+.05); k.arc(x,y+.04,.08,0,pi); k.curve_to(x-.10,y-.02,x-.03,y-.06,x,y-.17); fillink(k,"8fd6f5",.045)
    k.restore()
    for a in q["arms"]:
        if not a.get("back"): arm(a)
def strands(k,ps,col,w=.035):
    k.set_source_rgba(*hx(col)); k.set_line_width(w); k.set_line_cap(cr.LINE_CAP_ROUND)
    for a,b,c in ps: k.move_to(*a); k.curve_to(*b,*b,*c); k.stroke()
def hair_ash(k,q,d):  # sandy side-swept quiff
    k.save(); k.scale(d,1); k.move_to(-1.04,.02); k.curve_to(-1.22,-.55,-1.02,-1.12,-.45,-1.18); k.curve_to(-.15,-1.52,.72,-1.58,1.12,-1.18); k.curve_to(1.0,-1.12,.98,-1.08,1.08,-.98); k.curve_to(1.02,-.72,.70,-.62,.38,-.66); k.curve_to(0,-.62,-.40,-.62,-.66,-.40); k.curve_to(-.72,-.22,-.76,-.05,-.80,.06); k.curve_to(-.88,.14,-.98,.12,-1.04,.02); k.close_path(); fillink(k,"e0a04a",.095)
    strands(k,[((-.92,-.30),(-.95,-.75),(-.42,-.98)),((-.70,-.55),(-.35,-1.0),(.30,-1.10)),((-.30,-.76),(.2,-1.1),(.86,-1.12)),((.1,-.76),(.5,-.86),(.92,-.92))],"a9682a",.045); strands(k,[((-.55,-.92),(-.1,-1.30),(.55,-1.32)),((-.86,-.52),(-.84,-.75),(-.62,-.92))],"f6c878",.05); k.restore()
def hair_bo(k,q,d):  # short curls, moustache, round glasses
    k.save(); k.scale(d,1); r=np.random.default_rng(3); k.move_to(-1.0,.05)
    a=np.linspace(pi*1.02,pi*2.0,9); P=[(1.12*cos(t),-.12+1.12*sin(t)*.98) for t in a]
    for (x0,y0),(x1,y1) in zip(P,P[1:]): mx,my=(x0+x1)/2,(y0+y1)/2+.12; l=math.hypot(mx,my); k.curve_to(x0+mx/l*.20,y0+my/l*.20,x1+mx/l*.20,y1+my/l*.20,x1,y1)
    k.curve_to(1.0,-.42,.8,-.58,.55,-.60); k.curve_to(.1,-.72,-.4,-.66,-.68,-.42); k.curve_to(-.76,-.2,-.78,-.05,-.80,.05); k.close_path(); fillink(k,"33222a",.095)
    for i in range(16):
        t=r.uniform(pi*1.08,pi*1.92); l=r.uniform(.80,1.08); x,y=l*cos(t),-.1+l*sin(t); k.arc(x,y,.075,t,t+3.6); k.set_source_rgba(*hx("5d4450")); k.set_line_width(.035); k.stroke()
    k.restore(); mx=d*.12; k.move_to(mx,.36); k.curve_to(mx+.2,.32,mx+.42,.42,mx+.40,.54); k.curve_to(mx+.2,.52,mx+.1,.50,mx,.46); k.curve_to(mx-.1,.50,mx-.2,.52,mx-.38,.54); k.curve_to(mx-.38,.42,mx-.2,.32,mx,.36); fillink(k,"33222a",.05)
    k.set_source_rgba(*hx("c9772b"))
    for x in(-.22,.44): k.arc(d*x,-.03,.315,0,2*pi); k.set_line_width(.06); k.stroke()
    k.move_to(d*.095,-.05); k.line_to(d*.125,-.05); k.stroke(); k.move_to(d*-.53,-.04); k.line_to(d*-.9,-.02); k.stroke()
ASH=dict(skin="f6c9a0",skin2="e0a27c",suit="2f4f9e",suit2="223a7c",scarf="e2483d",hair=hair_ash,browc="8a5220",patch="f4b83f")
BO=dict(skin="8a5638",skin2="6b3f29",suit="2f4f9e",suit2="223a7c",scarf="f2b632",hair=hair_bo,browc="20151c",patch="f4b83f")
