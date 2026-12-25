"""The first film of Kanabhula, scenes 1 to 4, timed by the recorded voices.
python film1.py shots DIR W H FPS [name ...] | cut DIR out.mp4 W H FPS | grid out.jpg W H t t t
How it is cut (after the usual rules of film editing): the voice of the caller leads the picture to him (J-cut), a line may run
on over the one who listens (L-cut); inside a scene the change is a short dissolve, between scenes a long one; months pass in
black, and the rain of the new place is heard before it is seen. Lips run two frames ahead of the sound, ম ব প close them."""
import sys, json, time, subprocess, cv2, numpy as np
from pathlib import Path
from fix import *; import move2 as M2; from move1 import ss, cur, axes, thin; from move2 import lids, letters, D2
from stickman.lettering import letters as cap_letters
from scipy.interpolate import PchipInterpolator
W,H=960,450; OPN.Q=1.0; V=json.load(open(RS.parents[1]/"voices"/"lips.json"))
AT_=[2.4,7.2,12.0,15.2,26.6,31.7,41.0,43.8,46.2,52.2,54.6,57.9,61.0,65.4,70.2,79.3,95.2,105.6,111.9]; END=121.0
SAY=[(a,a+v["dur"],v) for a,v in zip(AT_,V)]
CAP=["সজীব... বাড়ি চল, বাপ।","তুমি আমার বাবা না।","বাপরে চিনলি না, সজীব?","সেই রাতে আমার বাবার গলা ভোর পর্যন্ত আমাকে ডেকেছে।|আমি যাইনি।","ও সজীব! ভাত জুড়ায়া যায়।|এইদিকে আয়, বাপ।|এইদিকে।","হাজার গলার ভিড়েও ওই একটা গলা আমি চিনতাম।|মা মারা যাওয়ার পর ওই বাড়িতে ছিলাম শুধু আমরা দুজন।","খাস না ক্যান, বাপ?|শরীর খারাপ?","আব্বা, একটা কথা কইতাম।","আগে খা। কথা তো আর পলাইয়া যাইতেছে না।","ব্যাগ গুছাইছস ক্যান, বাপ?","ঢাকায় একটা কাজ পাইছি, আব্বা।|আজকেই যাইতেছি।","আজকেই?|আমারে একবার কইলিও না?","কইলে আপনি যাইতে দিতেন না।","ঢাকা অনেক বড় শহর, বাপ।|ওইখানে পথ হারাইলে তোরে ডাকব কে?","আমি আর ছোট নাই, আব্বা!|আপনার ডাক আমার আর লাগব না!","ভেবেছিলাম, বাবা একবার ডাকবেন।|ডাকলেই আমি ফিরে যেতাম।|বাবা ডাকেননি।","আব্বা, কেমন আছেন?|এর পরে কী লিখব, ছয় মাসেও খুঁজে পাইনি।|একটা চিঠিও পাঠানো হয়নি।","সজীব... বাড়ি আয়, বাপ।","চাদরটা বাবার জন্য।|আমি যে ফিরছি, সেটা তাঁকে জানাইনি।|ভেবেছিলাম, চমকে দেব।"]
def chunks():
    """Each sentence stands as long as it is spoken: the longest rests of the voice are its borders."""
    o=[]
    for (a,b,v),c in zip(SAY,CAP):
        q=c.split("|"); L=v["lips"]; runs=[]; k=0
        while k<len(L):
            j=k
            while j<len(L) and L[j][0]=="_": j+=1
            if j-k>1 and k>4 and j<len(L)-4: runs.append((j-k,k,j))
            k=max(j,k+1)
        cutp=sorted(sorted(runs)[-(len(q)-1):],key=lambda r:r[1]) if len(q)>1 else []; assert len(cutp)==len(q)-1,(c,runs); s=a-.05
        for i,x in enumerate(q): e=a+(cutp[i][1]/30+.18) if i<len(q)-1 else b+.25; o.append((s,e,x)); s=a+cutp[i][2]/30-.10 if i<len(q)-1 else 0
    return o
CH=chunks()
def lip(T,who,rest="flat"):
    """(shape, how far open) of the one who speaks now; everybody else keeps the lips still."""
    for a,b,v in SAY:
        if v["who"]==who and a-.08<T<b:
            L=v["lips"]; m,o=L[min(len(L)-1,max(0,int((T+.066-a)*30)))]
            if m=="_": return ("flat" if a+.1<T<b-.2 else rest),1.0
            if m=="m": return "m",1.0
            o=.35 if o<.42 else .6 if o<.68 else .85 if o<.9 else 1.0
            if v["text"].startswith("আমি আর ছোট") and m=="a" and o>.8: m="shout"
            return m,o
    return rest,1.0
R2=lambda v,n=20:round(v*n)/n
PIC={}
def look(T,who,rest="flat",seed=1,lid=0.0,gaze=(0,0),brow=.3,**k): m,o=lip(T,who,rest); return P_(mouth=m,open=o,lids=R2(lids(T,seed,lid),6),gaze=(R2(gaze[0],12),R2(gaze[1],12)),brow=R2(brow,8),**k)
def pic(fn,key,px):
    k=(key,px)
    if k not in PIC: PIC[k]=fn(px)
    return PIC[k]
LADDER=(300,420,580,800,1100,1500,1900)
def PXF(eye,at,fov):
    """Drawing size of a figure, in few steps: a slow camera must not ask for a new drawing at every frame."""
    w=1.12*H*TALL/(2*D2(eye,(at[0],at[1]+1.0,at[2]))*np.tan(np.radians(fov)/2)); return next((q for q in LADDER if q>=w),LADDER[-1])
def br(T,s=0): return 1+.0016*sin(T*1.75+s)   # breath: the whole figure, too small to be a movement
def sit_(T,name,lk,at,cam,light,glow=1.0,**k): p=PXF(cam[0],at,cam[2]); return Sheet(pic(lambda px:crossed(name,lk,px,light,**k),(name,repr(lk),repr({a:b for a,b in k.items() if a!="cloth"})),p),at,TALL*br(T,len(name)),FOOT,glow)
def sk(T,name,S,lk,at,cam,light,glow=1.0,gam=False,breath=True): SEEN.append((name,S,at)); p=PXF(cam[0],at,cam[2]); return Sheet(pic(lambda px:(shoulder if gam else draw_skel)(name,S,lk,px,light),(name,gam,repr(lk),repr(S)),p),tuple(at),TALL*(br(T,len(name)) if breath else 1),FOOT,glow)
def path(*k): a=np.array(k,float); f=PchipInterpolator(a[:,0],a[:,1:],extrapolate=False); return lambda T:(lambda v:(v[:3],v[3:6],float(v[6])))(f(min(max(T,a[0,0]),a[-1,0])))
def ax(e,a): d=np.array([e[0]-a[0],0,e[2]-a[2]]); d/=np.linalg.norm(d); return np.array([d[2],0,-d[0]]),d
def up_(at,e,face,n=(-88,-78),f=(-92,-82),t=.3,**k): r,d=ax(e,at); w=np.degrees(np.arctan2(d[2],d[0]))-90; S=B.body(t,r,d,face=face+w,life=.4,**k)[0]; S=hang(S,"n",*n) if n else S; return hang(S,"f",*f) if f else S
def show(p,cam,sh,focus,**k): p=replace(p,grade={**p.grade,"grain":0.0}); return replace(p,sheets=[Sheet(footshadow(4.2,.62,120),(a[0],a[1]-.045,a[2]-.012),.125,0,1) for _,_,a in SEEN]+sh,eye=tuple(cam[0]),at=tuple(cam[1]),fov=cam[2],focus=focus,**k)
mixa=lambda a,b,u:tuple(round(x+(y-x)*u) for x,y in zip(a,b))
# ==== 1. the boat ====
def night(T):
    p=NB(); y=nightbeel.y; x,z=AT
    if not hasattr(night,"c"):
        g=lambda t,ex,ey,ez,ax_,ay,az,f:(t,x+ex,y+ey,z+ez,x+ax_,y+ay,z+az,f)
        night.c=path(g(0,.50,.95,2.95,.08,.68,-.2,37),g(2.7,.30,.96,2.50,.02,.74,-.2,37),g(4.4,.22,.98,2.40,-1.02,.84,-.2,38),g(5.3,.20,.98,2.38,-1.06,.84,-.2,38),g(7.0,.10,.99,1.95,.03,.83,-.2,37),g(9.0,.06,.99,1.80,.02,.86,-.2,36),g(12.1,.02,.99,1.72,.02,.87,-.2,36),g(13.7,-.04,.99,1.78,.76,.88,-.2,37),g(14.4,-.04,.99,1.80,.78,.88,-.2,37),g(16.4,.05,1.02,2.5,.0,.80,-.2,37),g(19.5,.0,1.35,4.6,-.1,1.05,-.6,39),g(22.5,-.1,1.9,6.0,-.2,1.75,-1.0,40),g(25.4,-.1,2.1,6.0,-.2,2.0,-1.0,40))
    c=night.c(T); f=ss(16.6,21.4,T); gz=cur(T,(2.5,.0),(2.8,-.95),(5.6,-.95),(6.6,-.35),(8.9,-.35),(9.2,-1.0),(9.6,-1.0),(11.6,1.0),(14.3,1.0),(15.1,.1)); lid=max(0,ss(16.0,16.9,T)); lk=look(T,"S","flat",2,lid,(gz,.03),.95,turn=.10,eyes="wide",lift=R2(cur(T,(2.4,.35),(2.8,.6),(5.6,.45),(12.0,.45),(12.3,.6),(15.5,.4),(16.5,.05)),10)); sh=[]
    if T<22.6: px=PXF(c[0],(x,y-.2,z),c[2]); sh.append(Sheet(pic(lambda q:huddle("sajib",lk,q,LOW,1.0),repr(lk),px),(x,y-.012,z),TALL*br(T*1.5),FOOT,.92))
    u=(T%3.4)/3.4; a=ss(.45,.60,u)*(1-ss(.70,1.0,u))
    if a>.02 and T<16.5: sh.append(puff((x+.10+.16*u,y+.655+.04*u,z+.12),.12+.16*u,.20*a,1+int(T/3.4)))
    return replace(p,grade={**p.grade,"grain":0.0},sheets=sh,eye=tuple(c[0]),at=tuple(c[1]),fov=c[2],focus=D2(c[0],(x,y+.8,z)) if T<17 else 6,fog=.105+.75*f**2.2,fog_top=2.3+3.4*f,fog_sky=.016+.030*f)
# ==== 2. father calls ====
FC=path((24,1.50,1.62,1.30,2.02,1.46,-1.36,41),(31,1.44,1.62,.66,2.08,1.50,-1.36,39))
def father(T):
    p=YS(); c=FC(T); a=(2.36,.328,-1.36); r,d=ax(c[0],a); w=np.degrees(np.arctan2(d[2],d[0]))-90; u=ss(25.9,26.5,T); S=B.body(.3,r,d,face=118+w,life=.4)[0]; S=M2.give(S,(-.315,1.165,75),None,u,0) if u<.999 else M.reach(S,(-.315,1.165,75),None)
    return show(p,c,[sk(T,"baba_blue",S,look(T,"B","smile",6,.08,(-.75,.05),.35,lift=.2),a,c,EVB,.95)],D2(c[0],(a[0],1.6,a[2])))
_i,_j,_=B._loop("walk"); _x=np.abs(M.play("walk",upright=1.0,view=14)[1]); _x=_x-_x[_i]; GO=31.0
gyw=lambda x,z:float(np.mean([y_(field.ground,x+o,z) for o in np.linspace(-.5,.5,11)]))-.012
def stepped(T,rate=1.0):
    q=max(0,round((T-GO)*30*rate*2)/2); k=0
    while q>=_j-_i: q-=_j-_i; k+=1
    i=int(q); u=q-i; A=B.stroll(_i+i); C=B.stroll(_i+(i+1 if _i+i+1<_j else 0)); return B.mix(A,C,round(u*2)/2),float(np.interp(_i+q,np.arange(len(_x)),_x)+k*_x[_j])
def son(T):
    p=GF(); z=-1.6; S,d=stepped(T); x=-2.7+d; a=(x,gyw(x,z),z); lead=.22+.45*ss(30.8,33,T); ez=.95+1.45*ss(30.7,34,T); c=(np.array([x+.95,1.30+.10*ss(31,34,T),ez]),np.array([x+lead,a[1]+.98+.05*ss(31,34,T),z]),42.0); u=ss(GO,GO+.45,T)
    if u<1: S=B.mix(up_(a,c[0],24),S,u)
    sm=T>30.2; return show(p,c,[sk(T,"sajib_play",S,look(T,"S","smile" if sm else "flat",4,.0,(cur(T,(29.0,.1),(29.5,.75)),.05),.35,lift=.3),a,c,SUN,1.0,True,False)],D2(c[0],(a[0],1.2,z)))
# ==== 3. the meal and the quarrel ====
MC=path((38,2.32,1.26,2.05,2.32,.92,-1.0,41),(44,2.33,1.22,1.45,2.34,.90,-1.0,39),(50,2.40,1.20,1.10,2.42,.92,-1.0,39)); SA,BA=(1.82,VY-.006,-1.00),(2.86,VY-.006,-1.00)
def meal_(T):
    p=YE("eat",PL,JG); c=MC(T); w=T*2.1; h=ss(.1,.6,sin(w)*.5+.5)*(1 if T<40.6 or 44.5<T<46 else .35); r=(R2(.215+.020*h*sin(w),100),R2(.235+.05*h,50))
    s=sit_(T,"sajib_play",look(T,"S","flat",4,.30,(.30,-.8 if T<41.6 else -.55),.65,turn=.42,nod=-.25),SA,c,EVE); b=sit_(T,"baba_blue",look(T,"B","smile",6,.14,(-.60,-.15),.30,turn=-.42),BA,c,EVB,.97,right=r,left=(-.150,.215),cloth=onshoulder); return show(p,c,[BG(),s,b],2.9)
def tells_(k):
    C={"a":path((43,2.22,1.24,1.42,2.24,1.00,-1.0,40),(46.5,2.18,1.22,1.28,2.20,1.01,-1.0,40)),"b":path((54,1.86,1.34,1.72,2.20,1.20,-1.0,43),(58,1.80,1.33,1.56,2.16,1.21,-1.0,43)),"c":path((60,1.78,1.33,1.58,2.14,1.21,-1.0,43),(64.5,1.72,1.31,1.42,2.10,1.22,-1.0,43))}[k]
    def f(T):
        p=YE("eat" if k=="a" else "eat2",PL,JG if k=="a" else None); c=C(T); g=dict(a=(cur(T,(43.4,.2),(43.8,.5)),cur(T,(43.4,-.7),(44.0,-.15),(45.4,-.15),(45.9,-.6))),b=(.55,cur(T,(54.3,.45),(55.0,.05),(56.2,.40),(57.0,.40))),c=(.5,cur(T,(60.8,.40),(61.4,-.1),(62.6,-.55))))[k]
        # father stays where he is, in every picture of this talk
        if k=="a": b=sit_(T,"baba_blue",look(T,"B","smile",6,.14,(-.60,-.05),.30,turn=-.42),BA,c,EVB,.97,right=(.215,.235),left=(-.150,.215),cloth=onshoulder)
        else: at=(2.84,VY-.012,-1.04); b=sk(T,"baba_blue",up_(at,(2.5,1.45,1.95),126,(-88,-97),(-94,-101)),look(T,"B","sad" if k=="c" else "flat",6,.10,(-.62,-.45),.95 if k=="c" else .75,prop="jug"),at,c,EVB,.96,True)
        return show(p,c,[BG(),b,sit_(T,"sajib_play",look(T,"S","flat",4,.20,g,.68,turn=.38),SA,c,EVE,1.0,right=(.215,.240))],2.3)
    return f
BC=path((49,2.44,1.42,1.95,2.30,1.08,-1.0,41),(54,2.50,1.46,1.55,2.38,1.16,-1.0,41)); BC2=path((57,2.40,1.52,1.30,2.62,1.40,-1.0,40),(61,2.42,1.52,1.10,2.64,1.42,-1.0,39))
def bag_(T):
    p=YE("eat2",PL,None); far=T>56; c=(BC2 if far else BC)(T); at=(2.84,VY-.012,-1.04); S=up_(at,(2.5,1.45,1.95),126,(-88,-97),(-94,-101)); see=ss(50.5,50.9,T); g=(-.62,-.45) if far else (cur(T,(50.4,-.35),(50.8,-.80),(52.0,-.80),(52.5,-.6)),cur(T,(50.4,-.25),(50.8,-.70),(52.0,-.65),(52.5,-.5)))
    b=sk(T,"baba_blue",S,look(T,"B","sad" if far and T>60.2 else "flat" if far or T>51.1 else "smile",6,.08,g,(.95 if far else .25+.5*see),prop="jug"),at,c,EVB,.96,True); s=sit_(T,"sajib_play",look(T,"S","flat",4,.05,(.6,.55 if T>51.2 else -.4),.9 if T>51.2 else .6,turn=.40),SA,c,EVE,1.0,right=(.215,.240)); return show(p,c,[BG(),s,b],2.5 if far else 2.9)
AC=path((63,1.60,1.42,3.10,1.52,1.10,.2,41),(70.4,1.74,1.42,2.66,1.68,1.16,.2,40))
def ask_(T):
    p=YS(); c=AC(T); u=R2(ss(64.9,65.8,T)*(1-ss(69.2,69.9,T)),12); s=sk(T,"sajib_go",up_(SQ,c[0],60),look(T,"S","flat",4,.14,(cur(T,(66,-.45),(66.6,.35),(68,.35),(68.6,-.45)),-.2),.35),SQ,c,EVE); b=sk(T,"baba_blue",up_(FQ,c[0],124,mixa((-90,-98),(-100,-172),u),(-88,-100)),look(T,"B","flat",6,.12,(-.55,.05),.95),FQ,c,EVB,.97,True); return show(p,c,[s,b],2.1)
HC=path((69,1.34,1.40,3.15,1.38,1.10,.2,43),(75.4,1.24,1.40,2.72,1.24,1.14,.2,41))
def shout_(T):
    p=YS(); c=HC(T); u=R2(ss(70.1,70.6,T)*(1-ss(73.6,74.4,T)),12); hot=ss(69.8,70.2,T); s=sk(T,"sajib_go",up_(SQ,c[0],40,mixa((-88,-78),(-62,20),u),(-84,-60)),look(T,"S","flat",9,.02,(cur(T,(69.5,-.4),(70.0,.5)),.05),.3-1.25*hot,eyes="wide" if T>69.9 else "dot"),SQ,c,EVE); b=sk(T,"baba_blue",up_(FQ,c[0],128,(-90,-98),(-88,-96)),look(T,"B","flat",6,.08,(-.5,0),.5+.4*ss(70.3,70.9,T),eyes="wide" if T>70.6 else "dot"),FQ,c,EVB,.97,True); return show(p,c,[s,b],2.4)
SC_=path((74,1.62,1.41,2.92,1.52,1.12,.3,41),(79.2,1.72,1.41,2.62,1.58,1.14,.3,40))
def silent_(T):
    p=YS(); c=SC_(T); u=R2(ss(75.6,76.8,T),14); b=sk(T,"baba_blue",up_(FQ,c[0],118,mixa((-88,-98),(-82,-162),u),(-90,-98)),look(T,"B","sad" if T>75.6 else "flat",6,cur(T,(75.6,.10),(77.0,.34)),(-.45+.2*ss(76.2,77,T),-.55*ss(76.2,77,T)),.95,prop="gfist"),FQ,c,EVB,.95); s=sk(T,"sajib_go",up_(SQ,c[0],40,(-88,-78),(-84,-60)),look(T,"S","flat",9,cur(T,(75.2,.02),(76.4,.26)),(cur(T,(75.4,.45),(76.4,-.35)),cur(T,(75.4,.05),(76.4,-.45))),cur(T,(75.2,-.9),(76.6,.35)),eyes="wide" if T<75.8 else "dot"),SQ,c,EVE); return show(p,c,[s,b],2.1)
WC=path((78,.95,1.34,4.9,1.02,1.08,-.2,41),(82,.55,1.33,4.95,.70,1.08,-.2,41),(87,.70,1.36,5.0,1.10,1.10,-.4,38)); HD=124; S0=np.array([.86,-.012,.80])
def walkoff(T):
    p=YS(); c=WC(T); e0=np.array([.62,1.33,4.95]); r,d=ax(e0,(-.1,0,1.8)); t1=80.6; q=min(T,t1)-78.0+max(0,T-83.6); S,m=B.walk(q,r,d,HD,"walk",.9,1.0); S=replace(S,nod=0.0,roll=0.0); a=S0+B.flat(HD)*m; w=0 if T<t1-.35 else ss(t1-.35,t1,T) if T<83.6 else 1-ss(83.6,83.95,T)
    if w>0: S=B.mix(S,up_(tuple(a),e0,HD,(-94,-102),(-90,-98)),w)
    st=t1+.3<T<83.5; s=sk(T,"sajib_go",S,look(T,"S","flat",4,.22,(.85 if st else -.3,.05 if st else -.1),.65 if st else .1),tuple(a),c,EVE,.88); b=sk(T,"baba_blue",up_(FQ,e0,122,(-82,-162),(-90,-98)),look(T,"B","sad",6,.25,(-.75,0),.95,prop="gfist"),FQ,c,EVB,.94); return show(p,c,[b,s],D2(c[0],a) if T<84 else 5.5)
def stand_door(e): a=(2.36,.328,-1.36); r,d=ax(e,a); w=np.degrees(np.arctan2(d[2],d[0]))-90; return M.reach(B.body(.3,r,d,face=124+w,life=.4)[0],(-.40,1.02,95),None)
PLC=path((85,2.32,1.22,1.05,2.32,.40,-.85,42),(90.5,2.32,1.00,.50,2.32,.36,-.85,40))
def plates(T): return show(YE("eat2",PL,None),PLC(T),[],1.7)
# ==== 4. six months ====
RM=path((93.5,.50,1.42,2.75,.40,1.10,-1.0,43),(99.4,.38,1.38,2.05,.16,1.04,-1.0,42),(101.4,.36,1.38,1.95,.18,1.04,-1.0,42),(103.3,.45,1.46,1.55,.55,1.42,-1.35,34),(106.9,.45,1.46,1.45,.55,1.42,-1.35,34),(108.8,-.42,1.32,2.45,-.30,1.05,-.9,43),(111.5,-.52,1.30,2.30,-.38,1.06,-.9,42))  # one camera through all the seasons: only light and paper change
def seat(e,at,face,near,far): r,d=ax(e,at); w=np.degrees(np.arctan2(d[2],d[0]))-90; S=B.body(.3,r,d,face=face+w,sit=1,front="R",life=.3)[0]; return M.reach(S,near,far)
def rain_(T):
    p=ROOM("rain"); c=RM(T); at=(-.33,.0,-.60); wr=T<97.3 or 99.2<T<100.4; k=R2(.5+.5*sin(T*7.5),4) if wr else .5; g=(.55,-.70) if wr or T<97.6 else (.75,.30); S=seat(np.array([.42,1.36,2.35]),at,34,(.525+.035*((T-94)%2.2/2.2 if wr else .5)//.007*.007,.735+.008*k,-30),(.44,.69,-8))
    if "rain" not in PIC: PIC["rain"]=[rain(520,s) for s in range(2,8)]
    return show(p,c,[Sheet(PIC["rain"][int(T*15)%6],(.55,-.2,-2.4),3.6,0,.95),sk(T,"sajib_play",S,look(T,"S","flat",4,.30 if wr else .1,g,.7,prop="pen"),at,c,RL["rain"])],3.0)
def autumn_(T):
    p=ROOM("autumn"); c=RM(T); at=(-.33,.0,-.60); u=R2(ss(101.7,102.3,T),10); S=seat(np.array([.42,1.36,2.35]),at,34+12*0,(.33-.03*u,.78+.02*u,40),(.42+.05*u,.80+.02*u,120)); return show(p,c,[sk(T,"sajib_play",S,look(T,"S","sad",4,.26,(.2,-.75),.85,prop="paper"),at,c,RL["autumn"])],3.2)
def dark(T):
    p=ROOM("night"); c=RM(T); e=np.array([-.55,1.30,2.70])
    if "bed" not in KEEP: r25()
    if "ml" not in PIC: PIC["ml"]=[lie("milon",(-2.46,.43,-.70),RL["night"],600,.62),lie("tota",(1.72,.43,-.45),RL["night"],600,.55)]
    at=(-1.02,-.05,-.02); S=seat(e,at,58,(.20,.62,-20),(.34,.60,-30)); SEEN.clear(); s=sk(T,"sajib_mess",S,look(T,"S","o" if T<109.4 else "flat",4,.0,(.85,.25),.9,lift=.6,eyes="wide"),at,c,RL["night"]); SEEN.clear(); return replace(show(p,c,PIC["ml"]+[s],3.0),meshes=p.meshes+[KEEP["bed"]])
STC=path((109.5,.06,1.42,3.45,.34,1.06,-.4,42),(121.5,.04,1.40,2.45,.10,1.14,-.4,40))
def stall_(T):
    KEEP.get("stall") or r26(); p=KEEP["stall"]; SEEN.clear(); c=STC(T); e=np.array([.10,1.38,3.05]); a=(-.42,0,.42); S=M.reach(up_(a,e,50,None,None),(.40,.92,15),(.52,.86,10)); v=(1.12,.0,-.98); sm=T>116.2
    return show(p,c,[sk(T,"vendor",up_(v,e,116),look(T,"-","smile",7,.1,(-.6,-.05),.2),v,c,WINT,.92),sk(T,"sajib_day",S,look(T,"S","smile" if sm else "flat",4,.22,(.55,-.55),.35 if sm else .5,prop="folded"),a,c,WINT)],D2(c[0],(a[0],1.2,a[2])))
def black(T): return None
# name: from, to, picture, and which place it needs; where two overlap, one dissolves into the other
F1=[("night",0,25.0,night),("father",25.0,29.75,father),("son",29.30,39.8,son),("meal1",38.5,43.45,meal_),("tellsa",43.15,46.15,tells_("a")),("meal2",45.85,50.0,meal_),("bag1",49.45,54.35,bag_),("tellsb",54.05,57.6,tells_("b")),("bag2",57.3,60.75,bag_),("tellsc",60.45,64.2,tells_("c")),("ask",63.1,69.95,ask_),("shout",69.65,75.0,shout_),("silent",74.7,78.9,silent_),("walkoff",78.2,86.7,walkoff),("plates",85.5,90.0,plates),("rain",94.0,100.9,rain_),("autumn",99.5,104.6,autumn_),("dark",103.2,111.2,dark),("stall",109.8,END,stall_)]
PLACE=dict(night=0,father=1,ask=1,shout=1,silent=1,walkoff=1,son=2,meal1=3,meal2=3,tellsa=3,bag1=4,bag2=4,tellsb=4,tellsc=4,plates=4,rain=5,autumn=6,dark=7,stall=8)
HOW=dict(meal1="trunk",ask="dip")
def enc(out,w,h,fps,q="16",extra=()): return subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r",str(fps),"-i","-",*extra,"-c:v","libx264","-crf",q,"-preset","medium" if extra else "veryfast","-pix_fmt","yuv420p" if extra else "yuv444p","-movflags","+faststart",str(out)],stdin=subprocess.PIPE)
def film_(): big=W>=1200; f=Film(W,H,1.35 if big else 1.0,shadow=3072 if big else 1024,steps=14 if big else 30); f.quick=True; f.many,f.grass_shadow=(12,True) if big else (1,False); return f
def draw(f,fn,T): SEEN.clear(); return f.shot(fn(T),T)
def shots(d,fps,names):
    d=Path(d); d.mkdir(parents=True,exist_ok=True); f=film_(); tm=time.time(); last=None
    want={x.split(":")[0]:tuple(map(int,x.split(":")[1].split("/"))) if ":" in x else (0,1) for x in names}   # night:0/3 is the first third of it
    for n,a,b,fn in sorted([s for s in F1 if not names or s[0] in want],key=lambda s:PLACE[s[0]]):
        k,m=want.get(n,(0,1)); n_=f"{n}.{k}of{m}"
        if (d/f"{n_}.mp4").exists(): continue
        if PLACE[n]!=last: f.kept.clear(); KEEP.clear(); last=PLACE[n]
        PIC.clear(); i0,i1=round(a*fps),round(b*fps); i0,i1=i0+(i1-i0)*k//m,i0+(i1-i0)*(k+1)//m; e=enc(d/f"_{n_}.mp4",W,H,fps,"10"); im=None; t0=time.time()
        for i in range(i0,i1):
            T=i/fps
            if not(n=="night" and T>22.7 and im is not None): im=draw(f,fn,T).copy()
            e.stdin.write(im.tobytes())
        e.stdin.close(); e.wait(); f.forget([v for v in PIC.values() if isinstance(v,np.ndarray)]); (d/f"_{n_}.mp4").rename(d/f"{n_}.mp4"); print(n_,i1-i0,"frames",round(time.time()-t0),"s, all",round(time.time()-tm),len(PIC),"drawings",flush=True)
# ---- the cut
def put(im,text,size,cx,y,k,col=(245,243,236),shadow=True,left=False):
    if k<=0: return
    m=np.pad(np.asarray(cap_letters(text,int(size),True),np.float32)/255,int(size*.3)); h,w=m.shape; X=int(cx if left else cx-w/2); Y=int(y-h/2); c=max(0,-Y); m=m[c:]; Y+=c; m=m[:im.shape[0]-Y]; h=len(m); r=im[Y:Y+h,X:X+w].astype("f4"); s=cv2.GaussianBlur(m,(0,0),size*.10)[...,None]*(.75*k if shadow else 0); r=r*(1-np.clip(s*1.4,0,.85)); im[Y:Y+h,X:X+w]=(r*(1-k*m[...,None])+np.array(col)*k*m[...,None]).clip(0,255).astype("u1")
def finish(im,T,n):
    if n=="night": M2.W,M2.H=W,H; return M2.title_on(im,T)
    if n=="father" and T<26.3: w=1-ss(25.0,26.25,T); y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j]; r=M2.white(w,x,y); im=((im/255.*(1-r)+np.array([1.0,.955,.86])*r)*255).astype("u1")
    if n=="father": im=im.copy(); put(im,"চলনবিল, ১৯৯৬",H*.062,W*.06,H*.86,ss(26.0,26.6,T)*(1-ss(28.6,29.2,T)),left=True)
    return im
BAR=lambda:round(W*9/16-H)//2
def whole(pics,T):
    """pics: [(name, start, end, picture)] of this moment, the older first."""
    if not pics: im=np.zeros((H,W,3),"u1")
    else:
        im=finish(pics[0][3],T,pics[0][0])
        for n,a,b,q in pics[1:]:
            e=pics[0][2]; u=ss(a,e,T); q=finish(q,T,n); h=HOW.get(n)
            if h=="trunk": M2.W,M2.H=W,H; im=M2.wipe(im,q,(T-a)/(e-a))
            elif h=="dip": im=cv2.convertScaleAbs(im,alpha=1-ss(0,.5,(T-a)/(e-a))) if (T-a)/(e-a)<.5 else cv2.convertScaleAbs(q,alpha=ss(.5,1,(T-a)/(e-a)))
            else: im=cv2.addWeighted(im,1-u,q,u,0)
    k=ss(0,1.0,T)*(1-ss(88.2,89.9,T) if T<90 else ss(94.0,95.5,T))*(1-ss(119.2,120.8,T))
    if k<1: im=cv2.convertScaleAbs(im,alpha=k)
    if 90<=T<94: im=im.copy(); put(im,"ছয় মাস পর",H*.14,W/2,H*.5,ss(90.7,91.6,T)*(1-ss(93.1,93.9,T)),(226,222,210),False)
    b=BAR(); o=np.zeros((H+2*b,W,3),"u1"); o[b:b+H]=im
    for a,e,x in CH:
        if a<=T<e: put(o,x,b*.58,W/2,b+H+b*.47,ss(a,a+.12,T)*(1-ss(e-.12,e,T)),shadow=False)
    return o
def cut(d,out,fps):
    d=Path(d); R={}; fw=W*H*3; e=enc(out,W,H+2*BAR(),fps,"17",("-i",str(d/"sound.wav"),"-c:a","aac","-b:a","192k","-shortest")); tm=time.time()
    for i in range(round(END*fps)):
        T=i/fps; P=[]
        for n,a,b,_ in F1:
            if round(a*fps)<=i<round(b*fps):
                if n not in R: (d/f"{n}.txt").write_text("".join(f"file '{q.name}'\n" for q in sorted(d.glob(f"{n}.*of*.mp4")))); R[n]=subprocess.Popen(["ffmpeg","-v","error","-f","concat","-safe","0","-i",str(d/f"{n}.txt"),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE,bufsize=fw*2)
                P.append((n,a,b,np.frombuffer(R[n].stdout.read(fw),"u1").reshape(H,W,3)))
        e.stdin.write(whole(P,T).tobytes())
    e.stdin.close(); e.wait(); print("FILM",out,round(time.time()-tm),"s",flush=True)
def grid(ts,out,cols=4):
    f=film_(); O={}; last=None
    for T,s in sorted(((T,s) for T in ts for s in F1 if s[1]<=T<s[2]),key=lambda q:(PLACE[q[1][0]],q[0])):
        if PLACE[s[0]]!=last: f.kept.clear(); KEEP.clear(); last=PLACE[s[0]]; PIC.clear()
        q=time.time(); O.setdefault(T,[]).append((s[0],s[1],s[2],draw(f,s[3],T).copy())); print(s[0],T,round(time.time()-q,1),flush=True)
    r=[]
    for T in ts: im=whole(sorted(O.get(T,[]),key=lambda q:q[1]),T); cv2.putText(im,f"{T:.1f}",(6,18),0,.5,(255,255,0),1); r.append(im)
    while len(r)%cols: r.append(r[-1]*0)
    cv2.imwrite(out,np.vstack([np.hstack(r[i:i+cols]) for i in range(0,len(r),cols)])[...,::-1])
if __name__=="__main__":
    a=sys.argv
    if a[1]=="grid": W,H=int(a[3]),int(a[4]); OPN.Q=.5; grid([float(x) for x in a[5:]],a[2])
    elif a[1]=="shots": W,H=int(a[3]),int(a[4]); OPN.Q=.5 if W<1000 else 1.1; shots(a[2],int(a[5]),a[6:])
    else: W,H=int(a[4]),int(a[5]); cut(a[2],a[3],int(a[6]))
