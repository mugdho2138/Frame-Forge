"""The first minute of the final script as a small film, to judge movement: python move2.py run out.mp4 [fps] [from to] | grid out.jpg t t t
One camera, no cut. Night at the boat; fog becomes the title, the title becomes the sun; the field; a palm trunk passes close
to the lens and hides the way to the beel; the camera goes into the red blindfold and comes out of it in the yard.
Heads: turn never changes its sign, so hair and gamcha never jump. At the boat the head does not move at all."""
import sys, time, subprocess, cv2
import opening as OPN; from opening import *
import move1 as M1; from move1 import ss, cur, Cam, axes, thin, linked, wob
from stickman.cinema import rig
from stickman.lettering import letters as cap_letters
W,H=640,360; OPN.Q=.45; D2=lambda e,a:float(np.linalg.norm(np.array(e,float)-np.array(a,float)))
T_FIELD,T_BEEL,T_YARD,END=25.0,43.2,54.5,63.5; WIPE=.62
LINES=[(3.3,5.8,"গলাটা: সজীব... বাড়ি চল, বাপ।"),(6.3,8.7,"সজীব: তুমি আমার বাবা না।"),(12.3,14.7,"গলাটা: বাপরে চিনলি না, সজীব?"),(15.2,18.1,"সেই রাতে আমার বাবার গলা ভোর পর্যন্ত আমাকে ডেকেছে।"),(18.4,20.3,"আমি যাইনি।"),
 (25.7,28.3,"বন্ধু: শক্ত কইরা বান্ধ! আজকে সজীব সোজা বিলে গিয়া পড়ব!"),(28.6,31.0,"সজীব: এই মাঠ আমারে চেনে রে। দেখ খালি!"),(32.0,33.4,"বন্ধু: ডাইনে, সজীব!"),(33.5,35.2,"বন্ধু: না না, বাঁয়ে!"),(36.4,38.9,"বন্ধু (বাবার গলা নকল করে): ও সজীব! এইদিকে আয়, বাপ!"),(39.3,41.7,"সজীব: ধুর! আব্বার গলা নকল করা এত সোজা?"),
 (46.6,49.4,"বন্ধু (দূর থেকে): ওরে, ওরে তো কানাভুলায় ধরছে!"),(50.2,53.2,"বাবা: এইদিকে আয়, বাপ। এইদিকে।"),(59.4,63.1,"হাজার গলার ভিড়েও ওই একটা গলা আমি চিনতাম।")]
def talk(t,a,b,rest):
    """Lips of the one who speaks: shapes follow each other softly, with short rests between the words."""
    if not a+.05<t<b-.12: return rest
    k=int((t-a)*6.5); return ("o","teeth","e","o","flat","teeth","e","teeth","o","flat")[(k*7+k//3)%10]
def lids(t,seed,base=0.0):
    b=(t*.27+seed*.37)%1; return max(base,1.0 if .010<b<.034 else .55 if b<.044 else 0) if b<.044 else base
# ---- recorded steps, seen from any side without a jump
def seen(name,i,v,up=.6):
    v=float(np.clip(v,-4,78)); a=int(v//4)*4; f=lambda q:(lambda L:B.mix(L[min(int(i),len(L)-1)],L[min(int(i)+1,len(L)-1)],i-int(i)))(B._walk(name,float(max(q,0)),False,False,up)); return B.mix(f(a),f(a+4),(v-a)/4)
VX=lambda n:(lambda x:np.abs(x-x[0]))(M.play(n,view=0.0)[1])
_leg=lambda n:np.array([[*s.ankf,*s.ankn,*s.kneef,*s.kneen] for s in M.play(n,view=0.0)[0]])
def chain():
    """From standing into a run and back to standing, joined where the legs agree. For every frame: [(clip, frame, share)], and metres."""
    a,b,c=_leg("start_run"),_leg("run_fast"),_leg("run"); xa,xb,xc=VX("start_run"),VX("run_fast"),VX("run"); X=5
    i=min(((np.abs(a[60:65]-b[q:q+5]).mean(),q) for q in range(0,22)))[1]; e,j,k=min((np.abs(b[p:p+5]-c[q:q+5]).mean(),p,q) for p in range(i+8,31) for q in range(3,16))
    seg=[("start_run",26,60+X,xa),("run_fast",i,j+X,xb),("run",k,62,xc)]; out=[]; dist=[]; d=0.0
    for s,(n,p,q,x) in enumerate(seg):
        for f in range(p,q):
            u=(f-p)/X
            if s and u<1: o=out[len(out)-X+(f-p)] ; o[:]=[(o[0][0],o[0][1],1-u),(n,f,u)]; continue
            out.append([(n,f,1.0)]); d+=x[f]-x[f-1] if len(out)>1 else 0; dist.append(d)
    return out,np.array(dist)
CH,CX=chain()
def run_pose(q,v):
    q=min(max(q,0),len(CH)-1.001); i=int(q); g=lambda k:(lambda o:seen(o[0][0],o[0][1],v) if len(o)==1 else B.mix(seen(o[0][0],o[0][1],v),seen(o[1][0],o[1][1],v),o[1][2]))(CH[k]); return B.mix(g(i),g(i+1),q-i),float(np.interp(q,np.arange(len(CX)),CX))
RUN=float(CX[-1]); RATE=27.0; RT=len(CX)/RATE
def give(S,near=None,far=None,un=0.0,uf=0.0,arc=0.0):
    """Hands on their way to a place: share 0 hangs, 1 is there."""
    if near is not None and un>.01:
        n=M.reach(S,near=near); m=M.reach(S,near=(S.wrn[0]+(n.wrn[0]-S.wrn[0])*un+arc*sin(pi*un),S.wrn[1]+(n.wrn[1]-S.wrn[1])*un)); k=ss(0,.25,un); mx=lambda a,b:tuple(p+(q-p)*k for p,q in zip(a,b)); S=replace(S,eln=mx(S.eln,m.eln),wrn=mx(S.wrn,m.wrn),hdn=norm_(S.hdn,n.hdn,un))
    if far is not None and uf>.01: n=M.reach(S,far=far); S=replace(S,elf=M.reach(S,far=(S.wrf[0]+(n.wrf[0]-S.wrf[0])*uf,S.wrf[1]+(n.wrf[1]-S.wrf[1])*uf)).elf,wrf=(S.wrf[0]+(n.wrf[0]-S.wrf[0])*uf,S.wrf[1]+(n.wrf[1]-S.wrf[1])*uf),hdf=norm_(S.hdf,n.hdf,uf))
    return S
def norm_(a,b,u): p,q=np.arctan2(a[1],a[0]),np.arctan2(b[1],b[0]); d=(q-p+pi)%(2*pi)-pi; p+=d*u; return (float(cos(p)),float(sin(p)))
def upright(t,r,c,face,step=0,seed=0,nod=0,**k): return B.body(t,r,c,face=face,step=step,seed=seed,nod=nod,front="R",life=.35,**k)[0]
PX=[1.0]
def put(name,S,look,at,eye,light=SUN,glow=1.0,blind=None):
    """blind: height of the gamcha over the eyes, free to slide."""
    if blind is not None: rig.PEOPLE["_sajib"]=replace(CAST_["sajib_untie"],blind=float(blind)); name="_sajib"
    d=max(.45,D2(eye,(at[0],at[1]+1.1,at[2]))); px=int(np.clip(2300*H/360/d,420,2600)); SEEN.append((name,S,at)); return Sheet(draw_skel(name,S,look,px,light),tuple(at),TALL,FOOT,glow)
CAST_=rig.PEOPLE
# ---- the night ------------------------------------------------------------------------------------------------------
def _ny():
    if "night" not in KEEP: KEEP.clear(); KEEP["night"]=thin(nightbeel(),6)
    return KEEP["night"],nightbeel.y
def night_scene(t):
    p,y=_ny(); x,z=AT
    if not hasattr(night_scene,"cam"): night_scene.cam=Cam((0,x+.08,y+.70,z,2.75,9,6,36),(2.6,x+.05,y+.72,z,2.95,6,6,36),(5.2,x-.30,y+.86,z-.1,4.6,-7,8,41),(8.0,x+.03,y+.84,z,2.05,0,4,37),(9.6,x-.10,y+.87,z,1.90,2,4,36),(11.0,x-.24,y+.89,z,1.82,4,4,36),(13.4,x+.22,y+.89,z,1.84,4,4,36),(15.2,x+.14,y+.88,z,2.05,5,4,36),(18.8,x-.10,y+.92,z,4.4,9,5,38),(22.0,x-.25,y+1.75,z-.5,6.3,8,3,40),(25.4,x-.30,y+2.1,z-.8,6.0,8,1,40))
    eye,at,fov=night_scene.cam(t); f=ss(16.4,21.4,t)
    g=cur(t,(9.4,0),(9.75,-.75),(11.0,-1.0),(12.7,1.0),(15.0,1.0),(15.6,.1)); g=round(g*25)/25; br=sin(t*2*pi/3.4)
    lid=round(max(lids(t,2) if t<9 or 14.9<t<16 else 0,ss(16.0,16.9,t))*20)/20; m=talk(t,6.3,8.5,"flat"); m={"teeth":"e"}.get(m,m)
    look=P_(turn=.10,eyes="wide",brow=.95,lift=round(cur(t,(3.2,.35),(3.6,.6),(5.6,.4),(15.5,.4),(16.5,.05))*20)/20,mouth=m,gaze=(g,.03),lids=lid); px=int(2600*H/360/max(1.6,D2(eye,(x,y+.8,z)))); px=round(px/60)*60
    k=(repr(look),px)
    if KEEP.get("hk")!=k: KEEP["hk"]=k; KEEP["h"]=huddle("sajib",look,px,LOW,1.0)
    sh=[]
    if t<22.6: sh.append(Sheet(KEEP["h"],(x,y-.012,z),TALL,FOOT,.92*(1-.0*f)))
    u=(t%3.4)/3.4; a=ss(.45,.60,u)*(1-ss(.70,1.0,u))
    if a>.02 and t<16.5: sh.append(puff((x+.10+.16*u,y+.655+.04*u,z+.12),.12+.16*u,.20*a,1+int(t/3.4)))
    return replace(p,sheets=sh,eye=tuple(eye),at=tuple(at),fov=fov,focus=D2(eye,(x,y+.8,z)) if t<17 else 6,fog=.10+.75*f**2.2,fog_top=2.3+3.4*f,fog_sky=.016+.030*f,fog_color=(.42,.58,.86))
TL={}
def white(w,x,y): return (np.clip(w*2.0-np.hypot(x*.8+.35,y+.45)*.85,0,1)*(1-w)+w)[...,None]*min(1,w*4)
def title_on(im,t):
    """The name comes out of the fog in patches, hangs there, and the whole picture whitens into sunlight."""
    if t<20.6: return im
    if "L" not in TL:
        k=3; L=letters("কানাভুলা",W*k,H*k,int(H*k*.42)); L=cv2.resize(L.astype("f4"),(W,H),interpolation=cv2.INTER_AREA); TL["L"]=np.roll(L,-int(H*.02),0); n=noise(H,W*2,9,2.7); n=((n-n.mean())/n.std()).astype("f4"); a=np.linspace(0,1,W*2)[None]; TL["n"]=n*np.sqrt(np.minimum(1,4*a*(1-a)))
    n=TL["n"]; s=(t-20.6)*9; j=int(s); nn=n[:,W//4+j:W//4+j+W]*(1-(s-j))+n[:,W//4+j+1:W//4+j+1+W]*(s-j); z=1+.012*(t-20.6); L=cv2.warpAffine(TL["L"],np.array([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]),(W,H),flags=cv2.INTER_LINEAR)
    k=np.clip((ss(21.0,22.7,t)*3.4-1.2+n[:,W//3:W//3+W]*.55),0,1)[...,None]; L=L*k; a=im.astype("f4")/255; b=ss(20.6,22.4,t); y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j]
    a=a*(1+.16*b*nn[...,None])*(1-.34*b*np.clip(x*x*.8+y*y*1.1,0,1.5))[...,None]; g=cv2.GaussianBlur(L[...,3],(0,0),H*.055)+.6*cv2.GaussianBlur(L[...,3],(0,0),H*.02); a=a+g[...,None]*np.array([.075,.11,.17]); a=a*(1-L[...,3:4])+L[...,:3]
    f=np.clip(.08+.34*(nn+.25)*np.clip((y+.18)*1.5,0,1),0,.55)[...,None]*b; a=a*(1-f)+np.array([.11,.155,.235])*f; w=ss(23.8,25.0,t)
    if w>0: r=white(w,x,y); a=a*(1-r)+np.array([1.0,.955,.86])*r
    return (np.clip(a,0,1)*255).astype("u1")
# ---- the field ------------------------------------------------------------------------------------------------------
Z0=-1.30; HOPX=.32; SX0=2.35-RUN-HOPX; T_S,T_R,T_M,T_T=31.15,31.75,32.05,32.35; WALK=41.75
field(.1,False)  # its ground is known from here on
gy=lambda x,z:float(np.average([y_(field.ground,x+d,z) for d in np.linspace(-.45,.45,9)],weights=[1,2,3,4,4,4,3,2,1]))
FR=dict(rafiq=(1.47-HOPX,-1.42,T_R),milon=(.68-HOPX,-1.60,T_M),tota=(-.30,-1.72,T_T))
def field_scene(t):
    if "field" not in KEEP: KEEP.clear(); KEEP["field"]=thin(golden(field(OPN.Q,False)),4)
    p=KEEP["field"]; eye,at,fov=FIELD_CAM(t); r,c=axes(eye,at); v=np.degrees(np.arcsin(np.clip(c[0],-1,1))); sh=[]
    def runner(name,x0,z,t0,face0,face1,look,stand_near=None,stand_far=None,un=0,uf=0,blind=None,seed=0,hop=False,nod=0):
        q=(t-t0)*RATE; go_on=0<=q<len(CX)-1; f0=face0+(8-face0)*ss(t0-.35,t0+.12,t) if t<t0+.5 else 8+(face1-8)*ss(t0+RT-.25,t0+RT+.5,t); S=None; dx=0
        st=max(ss(t0-.35,t0-.25,t)*(1-ss(t0,t0+.1,t)),ss(t0+RT-.2,t0+RT-.1,t)*(1-ss(t0+RT+.4,t0+RT+.5,t)))*.6
        base=lambda:give(upright(t,r,c,f0,step=st if t<t0 or t>t0+RT-.1 else 0,seed=seed,nod=nod),stand_near,stand_far,un,uf)
        if q<=0: S=base()
        elif go_on:
            S,dx=run_pose(q,v)
            if blind is not None:
                k=ss(.1,.5,t-t0)*(1-ss(RT-.8,RT-.2,t-t0)); S=give(S,(.45,1.10+.03*sin(t*9),12),(.30,1.02,8),k*.9,k*.55)
            if t<t0+.22: S=B.mix(base(),S,ss(t0,t0+.22,t))
            if t>t0+RT-.4: S=B.mix(S,base(),ss(t0+RT-.4,t0+RT,t))
        else: S,dx=base(),RUN
        a,b=-1.02,.60; dx+=HOPX*float(np.clip((x0+dx-a)/(b-HOPX-a),0,1)) if hop else 0; x=x0+dx; y=gy(x,z)
        if hop and a<x<b: u=(x-a)/(b-a); y=max(gy(a,z)*(1-u)+gy(b,z)*u+4*.22*u*(1-u),y); w=ss(0,.3,u)*(1-ss(.68,1,u)); S=B.mix(S,give(seen("run_fast",20,v),(.45,1.12,12),(.30,1.05,8),.9,.55),w*.9)
        look=replace(look,nod=0); return put(name,replace(S,nod=round(S.nod*.0+nod,3),roll=0.0),look,(x,y-.012,z),eye,blind=blind)
    # the friends
    for n,(xe,z,t0) in FR.items():
        x0=xe-RUN; sd={"rafiq":1,"milon":2,"tota":3}[n]; un=uf=0; nr=fr=None; m="smile"; br=.25; gz=(.35,0)
        if n=="rafiq":
            tie=ss(27.7,28.5,t); tug=.018*sin(t*7)*(1-ss(27.2,27.5,t)); dn=.135*ss(26.7,27.3,t)
            if t<31: nr,fr=(.565+tug,1.335-dn*.5,55),(.55-tug,1.44-dn*.6,40); un=uf=1-tie
            else:
                k=ss(35.9,36.35,t)*(1-ss(39.0,39.5,t)); nr,fr,un=(.235,1.10,82),None,k
            m=talk(t,36.4,38.8,"grin" if 28<t<35.6 or 39<t<41 else "smile"); br=-.05 if 36<t<39 else .25
        if n=="milon": m=talk(t,25.7,28.2,"smile") if t<29 else talk(t,33.5,35.0,"grin" if 31.5<t<35.4 or 38.9<t<41 else "smile"); nr,un=(.34,1.02,45),ss(25.7,26.1,t)*(1-ss(28.2,28.7,t))
        if n=="tota": m=talk(t,32.0,33.3,"grin" if 31.5<t<36 or 38.7<t<41 else "smile"); 
        far=t>T_BEEL+1; sh.append(runner(n,x0,z,t0,52-sd*3,46,P_(mouth=m,brow=br,gaze=gz,lids=lids(t,sd,.04)),nr,fr,un,uf,seed=sd))
    # Sajib
    bl=.125*(1-ss(26.7,27.3,t)); hear=ss(36.5,37.0,t)
    look=P_(mouth=talk(t,28.6,30.8,"grin") if t<32 else talk(t,39.3,41.5,"smile" if t<36.3 else "grin"),brow=.3,lift=.3,lids=max(ss(26.4,26.7,t),lids(t,4)),gaze=(.25,0)); ges=max(ss(29.6,30.0,t)*(1-ss(30.7,31.1,t)),.9*ss(39.5,39.9,t)*(1-ss(41.0,41.5,t)))
    if t<WALK: f1=cur(t,(36.6,20),(37.5,66),(41.0,66),(41.75,14)); sh.append(runner("sajib_untie",SX0,Z0,T_S,62,f1,look,(.40,1.00,30),None,ges,0,blind=bl,seed=0,hop=True))
    else:
        S,d=walker(t,r,c); x=2.35+d; sh.append(put("",S,look,(x,gy(x,Z0)-.012,Z0),eye,blind=0.0))
    clear=1-ss(25.0,27.2,t); return replace(p,sheets=sh,eye=tuple(eye),at=tuple(at),fov=fov,focus=D2(eye,at),fog=.010+.16*clear,fog_sky=.55+.5*clear)
STOP=45.75
def walker(t,r,c,face=8):
    """Blind steps: slow, both hands feeling ahead. The same walk goes on from the field to the beel."""
    v=np.degrees(np.arcsin(np.clip(B.flat(face)@c,-1,1))); i,j,x=B._loop("walk"); q=i+(t-WALK)*27; k=0
    while q>=j: q-=j-i; k+=1
    S=seen("walk",q,v,.6); d=float(np.interp(q,np.arange(len(x)),x)+k*(x[j]-x[i])-x[i]); u=ss(WALK+.1,WALK+.7,t); S=give(S,(.46,1.03+.035*sin(t*3.1),12),(.38,.94+.03*sin(t*2.6+1),6),u,u*.9)
    if t<WALK+.35: S=B.mix(upright(t,r,c,14),S,ss(WALK,WALK+.35,t))
    return replace(S,nod=0.0,roll=0.0),d
def farend(): return walker(STOP,np.array([1.,0,0]),np.array([0,0,1.]))[1]
DSTOP=farend(); DB=walker(T_BEEL,np.array([1.,0,0]),np.array([0,0,1.]))[1]
FIELD_CAM=Cam((24.9,SX0-.42,1.03,Z0,2.55,2,6,42),(27.6,SX0-.44,1.02,Z0,2.70,3,5,42),(30.6,SX0-.62,.92,Z0,3.95,-3,5,42),(31.6,SX0-.10,.92,Z0,4.10,-6,4,42),(33.1,.0,.95,Z0,4.10,-9,2,42),(34.9,1.75,.95,Z0,3.75,-5,2,42),(36.6,1.62,1.02,Z0-.1,3.05,4,4,42),(38.8,1.70,1.06,Z0-.1,2.80,8,4,42),(40.6,2.22,1.06,Z0,2.70,8,4,42),(41.8,2.55,1.02,Z0,2.85,5,4,42),(43.2,2.35+DB+.32,.98,Z0,3.25,0,5,42),(44.4,2.35+DB+1.0,.98,Z0,3.4,-4,5,42))
# ---- the beel -------------------------------------------------------------------------------------------------------
BX,BZ=.70,1.36; EYE=1.408
def beel_at(t): x=BX-(DSTOP-walker(min(t,STOP),np.array([1.,0,0]),np.array([0,0,1.]))[1]); return np.array([x,0,BZ])
BF=np.array([2.35+DB,gy(2.35+DB,Z0),Z0])
def beel_scene(t):
    if "gbeel" not in KEEP: KEEP.clear(); KEEP["gbeel"]=thin(goldbeel(),4)
    p=KEEP["gbeel"]; eye,at,fov=BEEL_CAM(t); r,c=axes(eye,at); a=beel_at(t); y=float(beel.ground(np.array(a[0]),np.array(a[2]))); a[1]=max(y,.01)-.012
    face=cur(t,(STOP,10),(STOP+.5,20),(50.5,20),(51.7,60)); feel=1-ss(47.2,48.4,t); hh=.98+.05*sin(t*2.2)
    def rest(): return give(upright(t,r,c,face,step=.45*ss(50.6,50.8,t)*(1-ss(51.5,51.7,t)),nod=0),(.44,hh,8),(.36,.90,4),feel,.85*feel)
    if t<STOP: S,_=walker(t,r,c); S=B.mix(S,rest(),ss(STOP-.4,STOP,t)) if t>STOP-.4 else S
    else: S=rest()
    m="grin" if t<45.0 else "o" if 45.9<t<46.8 else "flat" if t<51.2 else "smile"
    return replace(p,sheets=[put("",S,P_(mouth=m),a,eye,blind=0.0)],eye=tuple(eye),at=tuple(at),fov=fov,focus=D2(eye,(a[0],eye[1],a[2])))
def head_at(a,y): return (a[0]+.055,y+EYE,a[2])
_f0=FIELD_CAM.f(T_BEEL); _b0=beel_at(T_BEEL)
def beel_cam():
    KEEP.clear(); beel(.1,(-3.4,-.20,-3.6,.42),(0,.02),()); g=lambda q:max(float(beel.ground(np.array(q[0]),np.array(q[2]))),.01); y0=g(_b0); a=beel_at(99); y1=g(a); hx=head_at(a,y1); f=lambda t:(lambda x:(x[0]-BF[0]+_b0[0],x[1]-BF[1]+y0,x[2]-BF[2]+_b0[2],*x[3:]))(FIELD_CAM.f(t)); beel_cam.y=y1
    return Cam((42.4,*f(42.4)),(T_BEEL,*f(T_BEEL)),(45.4,.62,.90,1.1,4.3,-14,8,42),(47.4,.72,.95,1.1,4.0,-17,7,41),(50.2,.76,1.12,1.3,2.75,-10,4,39),(51.9,.75,1.22,BZ,1.95,-6,2,38),(53.2,hx[0],hx[1]-.05,hx[2],.95,-5,1,37),(54.25,*hx,.18,-4,0,37),(55.6,*hx,.17,-4,0,37))
BEEL_CAM=beel_cam()
# ---- the yard -------------------------------------------------------------------------------------------------------
YZ=1.50; YX0,YX1=-.62,.90; W0=55.7
def yard_scene(t):
    if "gyard" not in KEEP: KEEP.clear(); q=yard(OPN.Q,True); KEEP["gyard"]=thin(golden(q,(-.40,.42,.80),2.9,ambient=.70,fog=.012,wet=.1,exposure=.95))
    p=KEEP["gyard"]; eye,at,fov=YARD_CAM(t); r,c=axes(eye,at); face=cur(t,(55.2,60),(55.8,10),(58.0,10),(58.9,44)); base=lambda:upright(t,r,c,face,step=.45*max(ss(55.3,55.45,t)*(1-ss(55.6,55.75,t)),ss(58.1,58.25,t)*(1-ss(58.7,58.85,t))))
    v=np.degrees(np.arcsin(np.clip(B.flat(10)@c,-1,1))); i,j,x=B._loop("walk"); L=YX1-YX0; q=0; d=0.0; w1=W0+YT
    if W0<=t<w1:
        q=i+(t-W0)*28; k=0
        while q>=j: q-=j-i; k+=1
        d=float(np.interp(q,np.arange(len(x)),x)+k*(x[j]-x[i])-x[i]); S=seen("walk",q,v,.6)
        S=B.mix(base(),S,ss(W0,W0+.3,t)) if t<W0+.3 else B.mix(S,base(),ss(w1-.35,w1,t)) if t>w1-.35 else S; S=replace(S,nod=0.0,roll=0.0)
    else: S=base(); d=0 if t<W0 else L
    up=ss(58.7,59.2,t); push=ss(59.15,59.6,t); down=ss(61.0,61.8,t); S=give(S,(-.385,1.285+.075*push,66),None,up*(1-down),0,arc=-.16); a=(YX0+d,-.012,YZ)
    s=put("",S,P_(mouth="smile",brow=.35,lift=.3,lids=max(1-ss(59.4,59.75,t),lids(t,1,.03)),gaze=(.55,-.02)),a,eye,blind=.122*push)
    b=(2.36,.34-.012,-1.40); wv=ss(56.6,57.2,t); Sb=give(upright(t,r,c,122,seed=5),(-.385,1.06,95+5*sin(t*4)*(1-ss(60,61,t))),None,wv,0)
    fb=put("baba_blue",Sb,P_(mouth="smile",brow=.15,lids=lids(t,6,.18),gaze=(-.45,-.15)),b,eye,glow=.96)
    return replace(p,sheets=[fb,s],eye=tuple(eye),at=tuple(at),fov=fov,focus=D2(eye,(a[0],eye[1],a[2])))
def _yt():
    i,j,x=B._loop("walk"); t=0
    while True:
        q=i+t*28; k=0
        while q>=j: q-=j-i; k+=1
        if np.interp(q,np.arange(len(x)),x)+k*(x[j]-x[i])-x[i]>=YX1-YX0: return t
        t+=.01
YT=_yt()
_h=head_at((YX0,0,YZ),-.012)
YARD_CAM=Cam((53.6,*_h,.18,-4,0,37),(54.66,*_h,.18,-4,0,37),(55.3,_h[0]+.03,_h[1]-.06,_h[2],.95,-4,1,38),(56.8,.10,1.02,.95,3.35,-3,4,42),(58.6,1.05,1.12,.55,3.55,-2,4,43),(61.0,1.42,1.20,.35,3.05,-2,4,43),(63.6,1.50,1.23,.35,2.75,-1,4,43))
# ---- the film -------------------------------------------------------------------------------------------------------
SC=[(0,T_FIELD,night_scene),(T_FIELD,T_BEEL,field_scene),(T_BEEL,T_YARD,beel_scene),(T_YARD,END+1,yard_scene)]; TR=[0,WIPE,.16]  # half the length of each change
def trunk():
    b=cv2.imread(str(__import__("stickman.cinema.world",fromlist=["TEX"]).TEX/"bark.jpg"))[...,::-1]; w=int(W*.46); h=int(H*1.0); b=cv2.resize(b,(w,int(b.shape[0]*w/b.shape[1])),interpolation=cv2.INTER_AREA); b=np.tile(b,(h//b.shape[0]+1,1,1))[:h].astype("f4")/255; y,x=np.mgrid[0:h,-1:1:w*1j]; e=.93+.05*np.sin(y/h*9)+.02*np.sin(y/h*31); n=np.sqrt(np.clip(1-(x/e)**2,0,1)); li=.24+.66*np.clip(-.75*x+.45*n,0,1); c=b*li[...,None]*np.array([.85,.62,.42])*1.0; a=np.clip((e-np.abs(x))*w*.5/7,0,1); q=np.dstack([c*a[...,None],a]); return cv2.GaussianBlur(np.pad(q,((0,0),(30,30),(0,0))),(0,0),3.2*W/640)
def wipe(a,b,u):
    """The camera passes a palm trunk that stands close to the lens; behind it one place becomes the other."""
    if "tr" not in TL: TL["tr"]=trunk().astype("f4")
    T=TL["tr"]; w=T.shape[1]; cx=(1+.5*w/W-u*(1+w/W))*W; X,Y=np.mgrid[0:1,0:W][1],None; o=np.where(np.arange(W)[None,:,None]<cx,a,b).astype("f4")/255; M_=np.array([[1,0,cx-w/2],[0,1,0]]); q=cv2.warpAffine(T,M_,(W,H),borderMode=cv2.BORDER_CONSTANT); q=cv2.blur(q,(max(1,int(W*.035)),1)); return ((o*(1-q[...,3:])+q[...,:3]).clip(0,1)*255).astype("u1")
def finish(im,t):
    im=title_on(im,t) if t<T_FIELD else im
    if T_FIELD<=t<T_FIELD+1.3: w=1-ss(T_FIELD,T_FIELD+1.25,t); y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j]; r=white(w,x,y); im=((im/255.*(1-r)+np.array([1.0,.955,.86])*r)*255).astype("u1")
    return im
def caption(im,t):
    x=next((l for a,b,l in LINES if a<=t<b),None)
    if not x: return im
    a,b=next((a,b) for a,b,l in LINES if a<=t<b); k=ss(a,a+.18,t)*(1-ss(b-.18,b,t)); z=int(19*H/360); ws,ls=x.split(),[""]
    for w in ws:
        q=(ls[-1]+" "+w).strip()
        if np.asarray(cap_letters(q,z,True)).shape[1]>W*.86: ls.append(w)
        else: ls[-1]=q
    o=im.astype("f4")
    for i,l in enumerate(ls):
        m=np.pad(np.asarray(cap_letters(l,z,True),np.float32)/255,6); h,w=m.shape; y=H-int(8*H/360)-h-(len(ls)-1-i)*int(z*1.35); X=(W-w)//2; s=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3))),(0,0),1.8)[...,None]; r=o[y:y+h,X:X+w]; r*=1-.85*k*np.clip(s,0,1); r[:]=r*(1-k*m[...,None])+245*k*m[...,None]
    return o.clip(0,255).astype("u1")
def film(): f=Film(W,H,1.0,shadow=1024,steps=36); f.quick=True; return f
def frame(f,sc,t):
    if sc is night_scene and t>22.6 and 'fog' in KEEP: return finish(KEEP['fog'],t)  # nothing but fog behind the name
    p=sc(t); im=f.shot(p,t).copy()
    if sc is night_scene and t>22.6: KEEP['fog']=im
    f.forget([q.pic for q in p.sheets if q.pic is not KEEP.get("h")]); return finish(im,t)
def run(out,fps,t0,t1):
    f=film(); n0,n1=round(t0*fps),round(t1*fps); e=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-c:v","libx264","-crf","18","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE); tm=time.time(); tail={}
    for k,(a,b,sc) in enumerate(SC):
        lo=a-(TR[k-1] if k else 0); hi=b+(TR[k] if k<3 else 0); mine=[i for i in range(n0,n1) if lo<=i/fps<hi]
        if not mine: continue
        f.kept.clear(); KEEP.clear(); new={}
        for i in mine:
            t=i/fps; im=frame(f,sc,t)
            if i in tail: u=(t-lo)/(2*TR[k-1]); o=tail.pop(i); im=wipe(o,im,u) if TR[k-1]==WIPE else cv2.addWeighted(o,1-u,im,u,0)
            if k<3 and t>=b-TR[k]: new[i]=im
            else: e.stdin.write(caption(im,t).tobytes())
            if (i-n0)%60==0: print(i,round(t,1),round(time.time()-tm),flush=True)
        tail=new
    e.stdin.close(); e.wait(); print("FILM",out,round(time.time()-tm),flush=True)
def grid(ts,out,cols=4):
    f=film(); o=[]; last=None
    for t in ts:
        sc=next(s for a,b,s in SC if a<=t<b)
        if sc is not last: f.kept.clear(); KEEP.clear(); last=sc
        q=time.time(); im=caption(frame(f,sc,t),t); print(t,round(time.time()-q,2),end=" ",flush=True); im=im.copy(); cv2.putText(im,f"{t:.2f}",(8,22),0,.6,(255,255,255),2); o.append(im)
    while len(o)%cols: o.append(o[-1]*0)
    cv2.imwrite(out,np.vstack([np.hstack(o[i:i+cols]) for i in range(0,len(o),cols)])[...,::-1]); print()
if __name__=="__main__":
    if sys.argv[1]=="grid": grid([float(x) for x in sys.argv[3:]],sys.argv[2])
    else:
        a=sys.argv
        if len(a)>6: W,H=int(a[6]),int(a[7])
        run(a[2],int(a[3]) if len(a)>3 else 15,float(a[4]) if len(a)>4 else 0,float(a[5]) if len(a)>5 else END)
