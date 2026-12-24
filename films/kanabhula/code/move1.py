"""The first minute as a small, quick film to judge movement: python move1.py out.mp4 [fps] [from to]
One camera without a cut. Between two times the same person stays on the same spot of the picture while the world changes."""
import sys, time, subprocess, cast; from shots import *; import shots
from stickman.cinema import body as B
from scipy.interpolate import PchipInterpolator
from stickman.lettering import letters
W,H=640,360
# far trees with few, large leaves: this film is for movement only
_t,_b,_p=N.trunk_tree,N.bamboo,N.date_palm
N.trunk_tree=lambda seed=1,high=8.0,leaves=15000,spread=3.4,leaf=(.05,.12),**k:_t(seed,high,max(900,leaves//11),spread,(leaf[0]*2.9,leaf[1]*2.9),**k)
N.bamboo=lambda seed=1,culms=34,high=8.5:_b(seed,max(5,culms//4),high)
def ss(a,b,t): u=min(1,max(0,(t-a)/(b-a))); return u*u*(3-2*u)
def cur(t,*k):
    """A value that eases from one key to the next: (second, value), ..."""
    if t<=k[0][0]: return k[0][1]
    for (a,p),(b,q) in zip(k,k[1:]):
        if t<b: return p+(q-p)*ss(a,b,t)
    return k[-1][1]
class Cam:
    """Keys: second, centre x y z, distance, heading (0 from +z, 90 from +x), height angle, lens."""
    def __init__(s,*k): a=np.array(k,float); s.f=PchipInterpolator(a[:,0],a[:,1:],extrapolate=False); s.t0,s.t1=a[0,0],a[-1,0]
    def __call__(s,t):
        x,y,z,d,h,e,f=s.f(min(max(t,s.t0),s.t1)); h,e=radians(h),radians(e); c=np.array([x,y,z]); return c+d*np.array([cos(e)*sin(h),sin(e),cos(e)*cos(h)]),c,float(f)
def axes(eye,at): v=np.array(at)-eye; v[1]=0; v/=np.linalg.norm(v); return np.array([-v[2],0,v[0]]),-v
wob=lambda t,f,s=0:.6*sin(t*f+s)+.4*sin(t*f*1.73+s*2.1)
def face(t,seed=0,**k):
    b=(t*.31+seed*.37)%1; return Pose(**{**k,"lids":1.0}) if b<.035 and k.get("eyes","dot")!="happy" else Pose(**k)
def talk(t): return ("teeth","o","e","teeth","o")[int(t*7)%5]
def sheet(name,S,at,light,P,glow,px=780): return Sheet(draw_skel(name,S,P,px,light),tuple(at),TALL,FOOT,glow)
def thin(p,k=3,keep=400): return replace(p,meshes=[(m[0],m[1],m[2][::k]) if len(m[2])>keep else m for m in p.meshes])
# ---- where people stand
A0=np.array([-.33,.24,-1.5]); DAWN_AT=np.array([2.15,.115,1.75]); YS=np.array([-.92,0,1.05]); YB=np.array([.98,0,1.05]); DOOR=np.array([2.36,.34,-1.22]); SEAT=np.array([.12,.20,.44])
WALK0,V1=12.7,.60
def field_scene(t):
    if "field" not in KEEP:
        KEEP.clear(); p=field(.45); ms,hl=homefar(p); ms=p.meshes+far_trees(41,40,(26,46),(1.0,5.2),tone=.55); KEEP["field"]=(thin(replace(p,meshes=ms),5),hl)
    p,hl=KEEP["field"]; near=t>12; p=replace(p,meshes=p.meshes+KEEP["home"]) if near else p; hl=[replace(q,color=tuple(v*ss(12.6,15.5,t) for v in q.color)) for q in hl]; eye,at,fov=FIELD_CAM(t); r,c=axes(eye,at); a=A0.copy(); turn=cur(t,(4.9,25),(6.5,157)); head=cur(t,(3.4,0),(4.0,82),(5.2,78),(6.5,0)); hh=.80+.012*wob(t,9)+.02*sin(t*1.3)
    if t<WALK0+.45:
        call=ss(9.7,10.2,t)*(1-ss(12.0,12.5,t)); hl_=None if call<.02 else (.05+.17*call,.28+.87*call,.10-.03*call); S,_,h=B.body(t,r,c,turn,head,nod=-.05*call,lean=.13*call+.02,hands=((.42,hh-.04*call,.02),hl_),step=ss(4.9,5.2,t)*(1-ss(6.3,6.5,t))); f=B.flat(turn); hand=a+h[0]+f*.12
        if t>WALK0: S2,_=B.walk(t-WALK0,r,c,180,"walk"); S2=M.aim(S2,-13); S=B.mix(S,S2,ss(WALK0,WALK0+.45,t))
    if t>=WALK0:
        S2,d=B.walk(t-WALK0,r,c,180,"walk"); a=A0+np.array([-d,0,0]); a[1]=float(field.ground(np.array(a[0]),np.array(a[2])))*ss(0,1,d)+A0[1]*(1-ss(0,1,d)); S2=M.aim(S2,-13); f=B.flat(180+14*sin(t*.8)); S=S2 if t>=WALK0+.45 else S; hand=a+r*(S.wrn[0]+S.hdn[0]*.17)+np.array([0,S.wrn[1]-.03,0])
    call=10.2<t<10.9 or 11.2<t<11.9; P=face(t,1,brow=cur(t,(0,.75),(3.6,1.0)),lift=cur(t,(3.4,.3),(3.8,.6)),eyes="wide",mouth=talk(t) if call else "o" if 3.7<t<4.9 else "flat",prop="torch",gaze=(cur(t,(3.3,0),(3.6,-.8),(4.2,0)),0))
    fwd=f*6+np.array([.15*wob(t,7),-.85+.10*wob(t,8,1),.15*wob(t,6,2)]); hi=ss(13,17,t); L=[Lamp("sun",(-.55,.62,-.62),(a[0],0,-3),tuple(q*(1+2.4*hi) for q in(.050,.075,.130)),size=26+8*hi,haze=.55,blur=2.2),Lamp("spot",tuple(hand),tuple(hand+fwd),tuple(q*(1+.4*hi) for q in(52,40,23)),cone=13.5,soft=.9,haze=2.0,blur=1.5,reach=40),Lamp("spot",tuple(hand+np.array([0,.03,.03])),tuple(hand+f*.9-np.array([0,hand[1],0])+c*.5),(1.5,1.12,.64),cone=62,soft=1.0,haze=.10,blur=3,reach=9)]+(hl if near else [])
    away=float(f@c); K=Light(key=(.85 if f@r>0 else -.85,-.15,.45),key_c=tuple(q*(1 if away>-.3 else .45) for q in(1.10,.88,.60)),amb=(.15,.19,.29),rim=(-.85 if f@r>0 else .85,.45),rim_c=(.42,.58,.95),rim_k=1.0)
    return replace(p,lamps=L,sheets=[sheet("sajib",S,a,K,P,.72)],eye=tuple(eye),at=tuple(at),fov=fov,focus=float(np.linalg.norm(a+[0,1.2,0]-eye)),fog=p.fog*(1-.05*hi),fog_top=2.4-1.2*hi,fog_sky=p.fog_sky*(1+1.3*hi))
def beel_scene(t):
    if "beel" not in KEEP: KEEP.clear(); KEEP["beel"]=thin(beel(.45))
    p=KEEP["beel"]; eye,at,fov=BEEL_CAM(t); r,c=axes(eye,at); turn=cur(t,(22.7,-128),(24.4,28)); head=cur(t,(22.2,0),(23.0,34),(24.3,0),(25.2,0),(26.0,-14),(27.2,0)); sigh=ss(25.0,25.8,t)*(1-ss(26.0,27.0,t))
    S,_,_=B.body(t,r,c,turn,head,nod=-.16*sigh,step=ss(22.7,23.0,t)*(1-ss(24.1,24.4,t)),front=None); L=Light(key=(-.45,.42,.35),key_c=(.95,.72,.54),amb=(.43,.46,.55),rim=(-.85,.45),rim_c=(1.0,.73,.48),rim_k=1.35); P=face(t,2,brow=.85,lids=.22+.35*sigh,mouth="flat")
    return replace(p,sheets=[sheet("sajib_dawn",S,DAWN_AT,L,P,(.80,.85,.93))],eye=tuple(eye),at=tuple(at),fov=fov,focus=float(np.linalg.norm(DAWN_AT+[0,1.2,0]-eye)))
def yard_scene(t):
    if "yardlow" not in KEEP: KEEP.clear(); shots.Q=.45; q=YARD(); KEEP.clear(); KEEP["yardlow"]=thin(q)
    p=KEEP["yardlow"]; eye,at,fov=YARD_CAM(t); r,c=axes(eye,at); sh=[]
    # Sajib
    thrust=max(ss(28.8,29.1,t)*(1-ss(29.5,29.9,t)),ss(30.3,30.6,t)*(1-ss(31.0,31.4,t)),ss(33.4,33.7,t)*(1-ss(34.2,34.6,t)),ss(35.0,35.3,t)*(1-ss(36.6,37.0,t))); a=YS.copy(); tn=cur(t,(27.8,28),(28.8,10),(37.1,6),(38.1,146)); go=38.0
    if t<42.6:
        hr=None if thrust<.02 else (.08+.40*thrust,.30+(.72+.13*(t>33))*thrust,.05); S,_,_=B.body(t,r,c,tn,0,lean=.07*thrust,hands=(hr,None),step=ss(37.1,37.3,t)*(1-ss(37.9,38.1,t)),front="R" if thrust>.02 else None)
        if t>=go: S2,d=B.walk(t-go,r,c,146,"walk",.35,.82); S=B.mix(S,S2,ss(go,go+.4,t)); a=YS+B.flat(146)*d
        sp=28.7<t<32.2 or 33.2<t<37.0; sh.append(sheet("sajib_home",S,a,RAINS,face(t,3,brow=-.95,eyes="wide" if t>33 and t<37 else "dot",mouth=talk(t) if sp else "flat"),.96))
    # Baba
    b=YB.copy(); tb=cur(t,(37.4,166),(38.5,301)); w0,w1=38.4,41.35; dirn=DOOR-YB; full=float(np.hypot(dirn[0],dirn[2])); look=cur(t,(29.0,0),(29.6,0),(31.4,0),(32.2,-10),(34.0,-10),(36.8,0)); drop=ss(35.4,36.4,t)*(1-ss(37.2,37.8,t))
    if t<w0+.4: S,_,_=B.body(t,r,c,tb,look,nod=-.12*drop,step=ss(37.4,37.7,t)*(1-ss(38.2,38.5,t)),front=None,seed=3)
    if t>=w0: u=min(1,(t-w0)/(w1-w0)); u_=u+.0; S2,d=B.walk((t-w0),r,c,-58.7,"tired",.6); b=YB+dirn*[1,0,1]*u_; b[1]=.34*ss(-.45,-.80,b[2]) if False else .34*float(np.clip((-.42-b[2])/.42,0,1))**.8
    if w0<=t<w0+.4: S=B.mix(S,S2,ss(w0,w0+.4,t))
    elif w0+.4<=t<w1: S=S2
    if t>=w1-.3:
        ta=cur(t,(w1,-59),(w1+1.15,-198)); g=ss(42.2,43.0,t); S3,_,_=B.body(t,r,c,ta,cur(t,(43.4,0),(44.2,10)),nod=-.05,step=ss(w1,w1+.2,t)*(1-ss(w1+1,w1+1.15,t)),hands=(None,None if g<.02 else (.06+.34*g,.30+.70*g,.06)),front="L" if g>.02 else None,seed=3); S=B.mix(S,S3,ss(w1-.3,w1,t)) if t<w1 else S3
    K=RAINS if t<41 else replace(RAINS,key=(-.45,.55,.55),amb=(.46,.48,.51)); sh.append(sheet("baba",S,b,K,face(t,4,brow=cur(t,(33,.0),(36,.5),(43,.8)),lids=.14+.08*ss(42,44,t),mouth="flat"),.95))
    m=sh[0] if t<37.5 else sh[-1]; return replace(p,sheets=sh,eye=tuple(eye),at=tuple(at),fov=fov,focus=float(np.linalg.norm(np.array(m.at)+[0,1.2,0]-eye)))
def buswhole():
    """The bus of the film with an inside, windows one can fly through, and the road it runs on."""
    ms=[]; c=cabin(); s=c[1]; v=s[0].copy(); v[:,0]*=-1; v[:,3]*=-1; ms.append((v,s[1],s[2])); q=Soup(); cr,gn,mt,rd=hexc("cdbf98"),hexc("2f6f63"),hexc("8f8c84"),hexc("a83a2a"); w=2.36
    box=lambda a,b,c_,**k:q.box(a,b,c_,PLAIN,tr=.4,**k)
    box((0,.42,w),(7,.92,.07),cr); box((0,1.92,w),(7,.36,.07),cr); [box((.70-1.30*k,1.30,w),(.17,.94,.085),cr) for k in range(-2,4)]
    for x,sg in((3.5,1),(-3.5,-1)):
        box((x,.36,w/2),(.08,.98,w+.08),gn); box((x+sg*.01,.80,w/2),(.08,.12,w+.09),rd); box((x,1.95,w/2),(.08,.40,w+.08),gn); [box((x,1.32,z),(.09,.98,.14),cr) for z in(.03,w/2,w-.03)]
    for z in(.24,w-.24): q.box((3.56,.34,z),(.05,.27,.17),(5.2,.16,.06),GLOW,tr=1.0); q.box((3.555,.12,z),(.05,.11,.17),hexc("b5651d"),PLAIN,tr=.6)
    q.box((3.60,-.14,w/2),(.14,.17,w+.06),hexc("9a978c"),TIN); q.box((3.555,.36,w/2),(.03,.17,.62),hexc("d8b23a"),PLAIN,tr=.2); box((0,2.19,w/2),(7.1,.10,w+.1),cr*.9); box((0,-.16,w/2),(7,.26,w-.1),gn*.4)
    for z in(.62,1.18): q.tube([(3.62,.1,z),(3.62,2.4,z)],.018,mt,TIN,8)
    for i in range(8): q.tube([(3.62,.2+i*.28,.62),(3.62,.2+i*.28,1.18)],.014,mt,TIN,7)
    for x in np.arange(-3.3,3.4,1.1): q.tube([(x,2.24,.1),(x,2.55,.1),(x,2.55,w-.1),(x,2.24,w-.1)],.016,mt,TIN,7)
    for z in(.1,w/2,w-.1): q.tube([(-3.4,2.55,z),(3.4,2.55,z)],.016,mt,TIN,7)
    r=np.random.default_rng(4)
    for i in range(12): a,b=r.uniform(.24,.38),r.uniform(.16,.26); turned(q,(r.uniform(-2.6,3.0),2.26,r.uniform(.5,w-.5)),[(.02,0),(a,.03),(a*1.08,b),(a*.8,b*1.8),(.10,b*2.1),(.13,b*2.35),(.02,b*2.4)],hexc(r.choice(["8d7a52","6e5f42","9a8a68","4f5a5e"])),CLAY,28,i,.05)
    for x in(-2.4,2.2):
        for z in(.18,w-.18): a=np.linspace(0,2*pi,33)[:-1]; P=np.array([(.21,-.13),(.42,-.13),(.46,-.09),(.46,.09),(.42,.13),(.21,.13)]); q.grid(np.stack(np.broadcast_arrays(x+P[:,:1]*np.cos(a),-.66+P[:,:1]*np.sin(a),z+P[:,1:]),-1),np.zeros((6,32,2)),(.018,.017,.016),PLAIN,wrap=True)
    ms.append(q.done()); p=road(.45); mv=[]  # the road turns so that the bus drives towards -x; it slides past
    for i,m in enumerate(p.meshes):
        if i==2: continue
        o=[]; many=len(m[2])>1
        tree=1<len(m[2])<40 and np.median(np.abs(m[2][:,0]))<6
        if 1<len(m[2])<40 and np.median(np.abs(m[2][:,0]))<6: m=(m[0],m[1],m[2].copy()); m[2][:,0]+=np.where(m[2][:,0]>0,7.5,-3.6)  # trees stand back from the flying camera
        for rep in((0,-24.8,-49.6) if len(m[2])>40 else(0,-43.4) if tree else(0,)):
            R=m[2].copy(); X,Z=R[:,0].copy()-.56,R[:,2].copy()+rep; R[:,0],R[:,2]=Z,-X; R[:,1]-=1.10; R[:,3]+=pi/2; lx,lz=R[:,8].copy(),R[:,9].copy(); R[:,8],R[:,9]=lz,-lx; o.append(R)
        R=np.concatenate(o); mv.append((m[0],m[1],R[::4] if len(R)>400 else R,.12 if many and len(m[2])<40 and not tree else 1.0))
    return replace(p,sheets=[]),ms,mv
SPEED=3.0
def bus_scene(t):
    if "bus" not in KEEP: KEEP.clear(); KEEP["bus"]=buswhole()
    p,still,mv=KEEP["bus"]; eye,at,fov=BUS_CAM(t); r,c=axes(eye,at); go=(t-45.2)*SPEED; bump=.010*wob(t,11); off=(go-4,bump,0)
    head=cur(t,(45.6,-6),(46.8,4),(48.4,8),(49.8,40),(52,30),(56.4,40),(57.6,62),(59.2,66),(60,50)); S,_,_=B.body(t,r,c,178,head,nod=-.06*ss(46,47,t)*(1-ss(47,48,t))+.012*wob(t,11,1),sit=1,hands=((.25,.50,-.03),(.25,.50,-.03)),front=None,seed=1); a=SEAT+[0,bump*.6,0]
    inside=float(eye[2]>0); K=Light(key=(.25 if inside else -.4,.45,.40),key_c=(.70,.55,.40),amb=(.28,.30,.38),rim=(-.75,.5),rim_c=(.75,.68,.70),rim_k=1.1); P=face(t,5,brow=.75,lids=.15,mouth="flat")
    sp=ss(49,52,t)*(1-ss(56,58.5,t)); L=[Lamp("sun",(-.35,.50,-.80),(1.5*sp,0,0),(.50,.44,.46),size=14+14*sp,haze=.45,blur=4),Lamp("spot",(-.2,2.10,1.2),(.05,0,.7),(1.9,1.30,.65),cone=80,soft=1,haze=0,blur=5,reach=8),Lamp("spot",(3.75,.35,1.18),(12,-.7,1.0),(4.5,.36,.18),cone=70,soft=.8,haze=.35,blur=3,reach=26),Lamp("spot",(-3.8,.0,1.18),(-40,-.9,1.2),(300,240,150),cone=32,soft=.9,haze=1.5,blur=3,reach=60)]
    return replace(p,meshes=still+[(*m[:3],(off[0]*m[3],off[1],0)) for m in mv],lamps=L,sheets=[sheet("sajib",S,a,K,P,.60)],sky=KEEP.setdefault("dusk",dusk_sky()),sky_gain=.95,sky_turn=0,ambient=.80,fog=.046,fog_top=3.4,fog_floor=-1.1,fog_color=(.42,.48,.57),fog_sky=.42,wet=.5,eye=tuple(eye),at=tuple(at),fov=fov,focus=float(np.linalg.norm(a+[0,.9,0]-eye)) if sp<.5 else 6,exposure=1.45,grade=dict(DUSK))
# ---- one camera
FIELD_CAM=Cam((0,.25,1.22,-1.5,3.7,14,1,38),(3.0,.05,1.38,-1.5,2.7,3,1,36),(4.7,-.28,1.46,-1.5,2.15,-5,1,34),(6.2,-.40,1.42,-1.5,2.45,28,1,36),(7.9,-.80,1.28,-1.5,3.1,81,3,40),(8.6,-.80,1.27,-1.5,3.0,82,3,40),(10.9,-.55,1.26,-1.5,2.6,17,0,38),(12.9,-.60,1.20,-1.8,3.6,6,5,40),(16.0,.3,.7,-5.6,13.5,-15,13,43),(19.6,-1.3,.2,-4.6,15,-22,25,43))
T1,T2,T3=19.3,27.8,45.6
def end_of_walk(): 
    i,j,x=B._loop("walk"); S,d=B.walk(T1-WALK0,np.array([1.,0,0]),np.array([0,0,1.]),180,"walk"); return A0+np.array([-d,0,0])
def linked(cam,t,a,b,dy=0.0):
    """The same view of person b as cam gives of person a."""
    x=cam.f(min(max(t,cam.t0),cam.t1)); return (x[0]-a[0]+b[0],x[1]-a[1]+b[1]+dy,x[2]-a[2]+b[2],*x[3:])
E1=end_of_walk()
BEEL_CAM=Cam((T1,*linked(FIELD_CAM,T1,E1,DAWN_AT)),(20.2,3.9,.6,-2.0,14,-17,22,41),(22.6,1.85,1.15,1.1,4.3,4,6,39),(24.8,1.98,1.24,1.7,2.6,15,3,35),(T2+.4,2.20,1.30,1.75,2.15,19,2,35))
YARD_CAM=Cam((T2,*linked(BEEL_CAM,T2,DAWN_AT,YS)),(30.2,.08,1.05,.9,4.1,4,2,37),(32.0,.08,1.08,.9,4.0,2,2,37),(34.4,-.30,1.22,1.0,3.2,43,3,37),(37.3,-.25,1.24,1.0,3.1,39,3,37),(39.8,-.25,1.12,-.2,5.5,6,2,39),(41.6,.45,1.15,-.5,5.2,0,2,39),(44.6,2.20,1.42,-1.22,2.7,-10,3,36),(T3+.4,2.27,1.56,-1.22,1.85,-12,2,40))
BUS_CAM=Cam((T3,*linked(YARD_CAM,T3,DOOR,SEAT,-.332)),(47.9,.02,1.08,.40,1.78,-34,4,42),(48.9,.04,1.12,.38,1.62,-64,23,44),(50.0,.05,1.12,.35,1.36,-97,16,44),(51.4,.15,1.08,.30,2.05,-143,9,42),(53.8,1.3,.85,.7,5.7,-233,6,40),(55.2,1.0,.88,.75,5.9,-234,6,40),(58.0,.12,1.08,.32,2.75,-186,4,35),(61.2,.12,1.09,.34,2.15,-178,3,34))
SC=[(0,T1,field_scene),(T1,T2,beel_scene),(T2,T3,yard_scene),(T3,99,bus_scene)]; MIX=.25
LINES=[(a,b,x[2]) for x,(a,b) in zip(__import__("minute").S,[(0,3.2),(3.2,6.4),(6.4,9.4),(9.4,12.3),(12.3,16),(16,19.3),(19.3,22.8),(22.8,27.8),(27.8,32.5),(32.5,38.3),(38.3,42.3),(42.3,45.6),(45.6,50.2),(50.2,55.6),(55.6,61)])]
def caption(im,t):
    x=next((l for a,b,l in LINES if a<=t<b),None)
    if not x: return im
    from minute import wrap; o=im.astype(np.float32); ls=wrap(x,21,W-60)
    for i,l in enumerate(ls):
        m=np.asarray(letters(l,21,True),np.float32)/255; h,w=m.shape; y=H-14-h-(len(ls)-1-i)*29; X=(W-w)//2; pad=np.pad(m,4); s=cv2.GaussianBlur(cv2.dilate(pad,np.ones((3,3))),(0,0),1.6)[...,None]; r=o[y-4:y+h+4,X-4:X+w+4]; r*=1-.85*np.clip(s,0,1); o[y:y+h,X:X+w]=o[y:y+h,X:X+w]*(1-m[...,None])+245*m[...,None]
    return o.clip(0,255).astype("u1")
def run(out,fps,t0,t1):
    f=Film(W,H,1.0,shadow=1024,steps=36); f.quick=True; n0,n1=round(t0*fps),round(t1*fps); e=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-c:v","libx264","-crf","21","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE); prev=None; tm=time.time()
    def shot(sc,t): p=sc(t); im=f.shot(p,t); f.forget([q.pic for q in p.sheets]); return im
    # the seconds round a change are drawn place by place, so no place is built twice
    todo=[(i,i/fps) for i in range(n0,n1)]; tail={}
    for k,(a,b,sc) in enumerate(SC):
        mine=[(i,t) for i,t in todo if a-MIX<=t<b+MIX]
        if not mine: continue
        f.kept.clear(); KEEP.clear(); new={}
        for i,t in mine:
            im=shot(sc,t); ua=1 if k==0 else ss(a-MIX,a+MIX,t)
            if i in tail: im=cv2.addWeighted(tail.pop(i),1-ua,im,ua,0)
            if t>=b-MIX and k<3: new[i]=im
            else: e.stdin.write(caption(im,t).tobytes())
            if (i-n0)%60==0: print(i,round(t,1),round(time.time()-tm),flush=True)
        tail=new
    e.stdin.close(); e.wait()
def grid(ts,out):
    f=Film(W,H,1.0,shadow=1024,steps=36); f.quick=True; o=[]; last=None
    for t in ts:
        sc=next(s for a,b,s in SC if a<=t<b)
        if sc is not last: f.kept.clear(); KEEP.clear(); last=sc
        q=time.time(); im=caption(f.shot(sc(t),t),t).copy(); print(t,round(time.time()-q,2),flush=True); cv2.putText(im,f"{t:.1f}",(8,22),0,.6,(255,255,255),2); o.append(im)
    while len(o)%4: o.append(o[-1]*0)
    cv2.imwrite(out,np.vstack([np.hstack(o[i:i+4]) for i in range(0,len(o),4)])[...,::-1])
if __name__=="__main__":
    if sys.argv[1]=="grid": grid([float(x) for x in sys.argv[3:]],sys.argv[2])
    else: run(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else 15,float(sys.argv[3]) if len(sys.argv)>3 else 0,float(sys.argv[4]) if len(sys.argv)>4 else 61)
