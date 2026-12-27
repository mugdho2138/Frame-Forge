"""Don't Grab Your Phone, the moving film. python3 movie.py SET f0 f1 step W H tw th SPP OUTDIR   (SET: main pedal bath switch)"""
import sys,os; A=sys.argv[1:]; SETN=A[0]; F0,F1,FS,WW,HH,TW,TH,SP=[int(x) for x in A[1:9]]; OUT=A[9]; sys.argv=["x","0",str(WW),str(HH),str(SP),"/tmp/none.png"]; FPS=30
src=open("final.py").read(); exec(compile(src[:src.index("\nif N in(1,2,4,5,8):")],"final","exec")); from stage import Stage; from scipy.interpolate import PchipInterpolator as PCH; import crew
os.makedirs(OUT,exist_ok=True); W,H=WW,HH; B=Stage(w)
def K(t,*k): a=np.array([[q[0],*np.atleast_1d(q[1])] for q in k],float); v=PCH(a[:,0],a[:,1:])(np.clip(t,a[0,0],a[-1,0])); return float(v[0]) if v.shape==(1,) else v
def S(t,a,b): u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def path(t,ks):   # ks: (time, eye fn/point, look-at, fov). smooth, never stops at a key
    T=np.array([k[0] for k in ks]); g=lambda v:np.asarray(v() if callable(v) else v,float); V=np.array([np.r_[g(k[1]),g(k[2]),k[3]] for k in ks]); t=min(max(t,T[0]),T[-1]); i=min(max(int(np.searchsorted(T,t,"right"))-1,0),len(T)-2); h=T[i+1]-T[i]; u=(t-T[i])/h
    def m(j): return np.zeros(7) if j in(0,len(T)-1) else np.where((V[j+1]-V[j])*(V[j]-V[j-1])>0,1,.35)*(V[j+1]-V[j-1])/(T[j+1]-T[j-1])
    q=(2*u**3-3*u*u+1)*V[i]+(u**3-2*u*u+u)*h*m(i)+(-2*u**3+3*u*u)*V[i+1]+(u**3-u*u)*h*m(i+1); return q[:3],q[3:6],q[6]
def sphere(n):   # unit balls with n rings, for particles
    a=np.linspace(0,pi,n+1); b=np.linspace(0,2*pi,2*n,endpoint=False); P=np.array([[sin(x)*cos(y),cos(x),sin(x)*sin(y)] for x in a for y in b]); m=2*n; F=[]
    for i in range(n):
        for j in range(m): p,q=i*m+j,i*m+(j+1)%m; F+=[[p,q,q+m],[p,q+m,p+m]]
    return P,np.array(F)
class Drops:
    def __init__(s,name,n,ring,mat): s.n=n; s.name=name; s.S,F=sphere(ring); m=len(s.S); 
    @staticmethod
    def make(name,n,ring,mat):
        d=Drops(name,n,ring,mat); m=len(d.S); _,F=sphere(ring)
        with B.part(name): w.add(np.tile(d.S*1e-4,(n,1))+np.array([0,-90,0]),np.tile(d.S,(n,1)),np.zeros((n*m,2)),(F[None]+np.arange(n)[:,None,None]*m).reshape(-1,3),mat)
        return d
    def put(d,c,r,st=(1,1,1)):
        c=np.asarray(c,"f4")[:d.n]; r=np.asarray(r,"f4")[:len(c)]; q=np.full((d.n,3),(0,-90,0),"f4"); q[:len(c)]=c; e=np.full(d.n,1e-4,"f4"); e[:len(c)]=r; B.mesh(d.name,(q[:,None]+d.S[None]*np.array(st,"f4")*e[:,None,None]))
def gridF(n,m): i,j=(q.ravel() for q in np.meshgrid(range(n-1),range(m-1),indexing="ij")); a=i*m+j; return np.concatenate([np.c_[a,a+1,a+m+1],np.c_[a,a+m+1,a+m]])
WM=lambda:w.mat("2a8fa0",WATER,.02,wear=0,fr=0)
def waves(x,z,t,amp):   # deep water: speed of each wave follows its length
    q=np.random.default_rng(3); h=0
    for i in range(9): a=q.uniform(-.9,.9)+.4; f=.55*1.55**i*2.2; h=h+np.sin((x*sin(a)+z*cos(a))*f-t*math.sqrt(9.8*f)*.55+q.uniform(0,6.3)+.6*np.sin(x*f*.32+i))*.052/1.42**i
    return h*amp
def text_c(u,t,y=None,sc=1.,a=1.):
    def dr(c): c.translate(W/2,H*CY-W*.02); c.scale(sc,sc); c.select_font_face("Archivo Black"); c.set_font_size(W*.066); e=c.text_extents(t); c.move_to(-e[2]/2-e[0],W*.02); c.text_path(t); c.set_line_join(cr.LINE_JOIN_ROUND); c.set_line_width(W*.017); c.set_source_rgb(.04,.04,.06); c.stroke_preserve(); c.set_source_rgb(1,1,1); c.fill()
    sprite(u,dr,0,H*(CY-.09),W,H*(CY+.06))
def show(c,t,lk,expo,seed,ink=.10,sat=1.2,wt=None):
    L.water_time.argtypes=[ctypes.c_float]; L.water_time(float(t if wt is None else wt)); d,al,no,dp=B.trace(c,TW,TH,SP,lk,seed); global WET; WET=cv2.resize((np.abs(al-np.array((.25,.5,.55))).max(2)<.05).astype('u1'),(W,H),interpolation=cv2.INTER_NEAREST)
    if (TW,TH)!=(W,H): d=np.maximum(cv2.resize(d,(W,H),interpolation=cv2.INTER_CUBIC),0); no=cv2.resize(no,(W,H)); dp=cv2.resize(dp,(W,H),interpolation=cv2.INTER_NEAREST)
    u=np.ascontiguousarray(finish(w,c,(d,al,no,dp),expo,sat,vig=.10,ink=ink)); 
    if (TW,TH)!=(W,H): b=cv2.GaussianBlur(u,(0,0),1.1*W/TW); u=np.ascontiguousarray(cv2.addWeighted(u,1.45,b,-.45,0))
    return u,np.ascontiguousarray(dp.astype("f4"))
YAW=25; G9=9.8; V0=10.5; TE=.90
def ah(d,side=0.): v=HIT+UD*d+np.array([UD[1],-UD[0]])*side; return v
def car_at(T,lv=None):   # story time -> place, turn. 0 = the rail, TE = the water
    if T<0: d=V0*T; q=on_road(-d,0,.04); sl=(on_road(-d+1.3)[1]-on_road(-d-1.3)[1])/2.6; j=.006*sin(T*31)+.004*sin(T*47); return np.array((q[0],q[1]+j,q[2])),rot(0,YAW)@rot(math.degrees(math.atan(sl)),0,.5*sin(T*13)),
    v1=V0*.86; x=v1*min(T,TE)+(v1*.42*(1-math.exp(-max(0,T-TE)/.42))); g_=max(0,min(T,TE)-.12); y0=3.02-.5*G9*g_**2*1.02; pit=2+24*min(1,max(0,T-.08)/(TE-.08))**1.4; rol=-7*S(T,.05,TE)
    if T>TE:
        s=T-TE; yf=-.98*KS; e=y0; vy=-G9*.78*.42; om=3.9; z=1.15; k=vy+z*(e-yf); y0=yf+math.exp(-z*s)*((e-yf)*cos(om*s)+k/om*sin(om*s)); pit=7+math.exp(-.95*s)*(19*cos(2.9*s)+9*sin(2.9*s)); rol=-7*math.exp(-.8*s)*cos(2.3*s)+1.2*sin(s*1.5)*S(s,.6,2); y0+=.035*sin(s*1.9)*S(s,1,3); pit+=1.0*sin(s*1.25)*S(s,1,3)
    q=ah(x); return np.array((q[0],y0,q[1])),rot(0,YAW)@rot(pit,0,rol)
FC=ah(V0*.86*TE+V0*.86*.42)   # where it floats
wd=json=None; import json; WORDS=json.load(open("audio/words.json"))
def caps():
    out=[]
    for a,b,t in WORDS:
        ws=t.split(); g=[]; i=0
        while i<len(ws):
            n=1
            while i+n<len(ws) and n<3 and len(" ".join(ws[i:i+n+1]))<=15 and not ws[i+n-1][-1] in ",.?": n+=1
            g.append(" ".join(ws[i:i+n])); i+=n
        L_=[len(x.replace(" ",""))+1.2+(1.5 if x[-1] in ",." else 0) for x in g]; s=sum(L_); q=a
        for x,l in zip(g,L_): e=q+(b-a)*l/s; out.append((q,e,x.strip(".,").lower())); q=e
    for i in range(len(out)-1): out[i]=(out[i][0],min(out[i+1][0],out[i][1]+.30),out[i][2])
    return out
CAPS=caps()
def caption(u,t):
    for a,b,x in CAPS:
        if a-.02<=t<b: q=(t-a+.02)/.10; text_c(u,x,sc=1 if q>=1 else .86+.14*(1-(1-q)**3)+.05*sin(q*pi)); return
def pose(who,t,base,**kw):   # breath, blinks, small life
    d=dict(base); d.update(kw); bl=(t*.9)%2.6; 
    if bl<.10 and d.get("eyes")!="shut": d["lids"]=1.0
    if "gaze" in d: d["gaze"]=(d["gaze"][0]+.05*sin(t*2.3),d["gaze"][1]+.04*sin(t*1.7))
    return P(who,**d)
exec(open("set_"+SETN+".py").read())
if __name__=="__main__":
    t00=time.time()
    for f in range(F0,F1,FS):
        fn=f"{OUT}/{f:05d}.jpg"
        if os.path.exists(fn): continue
        q=time.time(); u=frame(f/FPS)
        if u is None: continue
        cv2.imwrite(fn+".tmp.jpg",u[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96]); os.replace(fn+".tmp.jpg",fn); print(f,round(time.time()-q,1),flush=True)
    print("done",round(time.time()-t00),flush=True)
