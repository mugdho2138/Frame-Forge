"""The second film of Kanabhula (scenes 5 to 8) as pictures: python sheet2.py [names] [--small] | python sheet2.py pages
What the first film taught: one calm camera a scene (it comes at most a tenth nearer), no cut inside a talk, whoever is in the
scene stays in the picture, both hands in sight, the caption low inside a full 16:9 picture."""
from fix import *; from shots import TORCH as _T; import film1 as F1; from film1 import up_, ax, put, D2
S2=RS.parent/"film2"; S2.mkdir(exist_ok=True); SM=[False]
def body(at,e,face,n=(-98,-102),f=(-76,-84),**k): return up_(at,np.array(e),face,n,f,**k)
def one(name,at,e,look,light,face=60,n=(-98,-102),f=(-76,-84),px=2600,glow=.8,S=None): return person(name,S or body(at,e,face,n,f),look,at,px,light,glow)
def lit(p,sh,e,at,fov,fo,**k): return replace(p,sheets=sh,eye=tuple(e),at=tuple(at),fov=fov,focus=fo,**k)
# ==== 5. the road: one camera beside the two of them, 2.95 m and never nearer than 2.7 =================================
HB,SB=(.93,.440,-2.46),(2.02,-.02,-2.40)
def road(u,sl,hl,hn=(-97,-100),hf=(-74,-84),sn=(-98,-102),sf=(-74,-82),face=112):
    e=(2.62-.05*u,1.40,.72-.27*u); a=(1.50,1.15,-2.45); p=ROAD(); h=person("helper",body(HB,e,60,hn,hf),hl,HB,2400,HELL,.88); s=one("sajib",SB,e,sl,BUSL,face,sn,sf,2700,.80); return lit(p,[h,s],e,a,42,D2(e,SB))
def a01():
    p=ROAD(); e=(3.05,1.55,4.1); a=(2.30,-.02,-1.9); h=one("helper",HB,e,P_(mouth="flat",brow=.2,gaze=(.5,-.2)),HELL,60,(-97,-100),(-74,-84),1300,.88); s=one("sajib",a,e,P_(mouth="flat",brow=.3,gaze=(-.4,.1)),BUSL,112,px=1400,glow=.80); return lit(p,[h,s],e,(1.35,1.28,-3.0),47,6)
def a02(): return road(0,P_(mouth="flat",brow=.25,gaze=(-.6,.2)),P_(mouth="e",brow=.5,gaze=(.55,-.25)))
def a03(): return road(.25,P_(mouth="e",brow=.45,lids=.16,gaze=(-.55,.2)),P_(mouth="flat",brow=.4,gaze=(.55,-.25)))
def a04(): return road(.5,P_(mouth="flat",brow=.35,gaze=(-.55,.25)),P_(mouth="o",brow=.75,lift=.15,gaze=(.5,-.2)))
def a05(): return road(.75,P_(mouth="flat",brow=.55,lift=.1,gaze=(-.55,.25)),P_(mouth="a",brow=.95,eyes="wide",lift=.3,gaze=(.40,-.10)),hf=(-60,62))
def a06(): return road(1,P_(mouth="grin",brow=.15,lids=.10,gaze=(-.45,.25)),P_(mouth="flat",brow=.6,gaze=(.5,-.25)),sf=(-58,10))
RA=(1.66,.03,.30)
def off(torch,look,face=40,n=(-98,-102),f=(-70,-78)):
    p=ROAD(False); e=(1.35,1.24,3.55); at=(1.22,1.04,-1.2)
    if not torch: return lit(p,[one("sajib",RA,e,look,replace(_T,key_c=(.55,.44,.40),amb=(.24,.27,.36)),face,n,f,2600,.95)],e,at,43,3.3,fog=.075,lamps=[p.lamps[0],p.lamps[1]])
    S=M.reach(body(RA,e,face,n,f),(.42,.90,-13),None); s=person("sajib",S,replace(look,prop="torch"),RA,2600,_T,.78); return lit(p,[s],e,at,43,3.3,fog=.085,lamps=[p.lamps[0],replace(p.lamps[1],color=tuple(.35*q for q in p.lamps[1].color)),*beam(RA,S,e,-13,.10,13,.8)])
def a07(): return off(False,P_(mouth="flat",brow=.35,gaze=(-.75,.1)),112)
def a08(): return off(True,P_(mouth="smile",brow=.25,lids=.08,gaze=(.55,-.1)))
# ==== 6. father's voice: the camera goes with him at the same distance ================================================
def field_(look,e=(.05,1.32,1.72),at=(.05,1.03,-1.5),fov=41,ang=-14,near=(.42,.92),f=(-72,-80),face=38,fog=.135,k=.85,haze=1.8,cone=13,extra=(),xl=(),a=None,S=None,glow=.76,name="sajib",light=None,moon=None,px=2700,depth=.12):
    p=NF(); a=a or A6; S=S or M.reach(body(a,e,face,(-98,-102),f),near and (*near,ang),None); s=person(name,S,replace(look,prop="torch") if near else look,a,px,light or _T,glow); L=[moon or MOON]+(beam(a,S,e,ang,depth,cone,k,haze) if near and k else [])
    return lit(p,[*extra,s],e,at,fov,D2(e,a),fog=fog,lamps=L+list(xl))
def fogged(g,**k): return field_(P_(mouth="flat",brow=.75,lift=.2,gaze=g),**k,ang=2,near=(.50,1.00),fog=.40,k=0,xl=[Lamp("spot",(A6[0]+.70,A6[1]+1.03,A6[2]+.05),(A6[0]+1.4,A6[1]+1.05,A6[2]+.4),(.62,.47,.27),cone=80,soft=1,haze=1.3,blur=3,reach=5)])
def b01(): return fogged((.70,-.15))
def b12(): return fogged((.80,.05),f=(-22,16))
def b02(): return field_(P_(mouth="flat",brow=.85,lift=.5,eyes="wide",gaze=(.85,.05)),extra=[puff((A6[0]+.50,A6[1]+1.16,A6[2]+.06),.28,.22,2)])
def b03(): return void6()
def b04(): return field_(P_(mouth="a",open=.5,brow=.75,lift=.3,gaze=(.75,.05)),e=(.05,1.32,1.60),f=(-66,-60))
def b05():
    a=(.10,y_(field.ground,.10,-3.0)-.012,-3.0); e=(-.35,1.50,2.5); return field_(P_(mouth="flat",brow=.8,eyes="wide",lift=.35,gaze=(0,.05)),e=e,at=(.05,1.06,-3.0),fov=36,ang=-12,near=(.33,.93),face=66,fog=.115,k=.7,a=a,px=1700,glow=.66,depth=.55)
def b06(): return field_(P_(mouth="smile",brow=.7,lift=.25,lids=.10,gaze=(.70,.08)),e=(.05,1.32,1.48))
RUNE,RUNAT=(.75,1.12,2.55),(.62,1.02,-1.7); OR=(3.1,1.35,-5.2)
OL=lambda o,k=1.0:[Lamp("spot",o,(o[0]-.7,0,o[2]+1.2),tuple(k*q for q in(3.4,2.0,.75)),cone=80,soft=1,haze=.9,blur=3,reach=8)]
def b07():
    a=(-.55,y_(field.ground,-.55,-1.45)-.012,-1.45); S=M.reach(B.jog(.40,view=20,torch=True)[0],None,(.62,1.16,12)); return field_(P_(mouth="shout",brow=.55,lift=.4,eyes="wide",gaze=(.6,.05)),e=RUNE,at=RUNAT,fov=44,ang=-6,a=a,S=S,glow=.80,extra=[orb(OR,.75)],xl=OL(OR),k=.75,haze=1.5,depth=.05)
def reachfor(on):
    o=(.50,A6[1]+1.24,-1.42); L=[]; e=(.18,1.30,1.75)
    return field_(P_(mouth="smile" if on else "flat",brow=.6 if on else .9,lift=.3,eyes="dot" if on else "wide",gaze=(.75,.1)),e=e,at=(.12,1.03,-1.5),ang=-40,near=(.30,.74),f=(-34,14),face=36,k=.55,light=replace(_T,key=(.85,.10,.45),key_c=(1.05,.74,.40)) if on else None,extra=L,xl=[Lamp("spot",(o[0]+.1,o[1]+.5,o[2]-.5),(o[0]-.1,0,o[2]+.3),(3.0,1.85,.72),cone=70,soft=1,haze=.12,blur=3,reach=6)] if on else [],glow=.78)
def b08(): return reachfor(True)
def b09(): return reachfor(False)
def b10(): return field_(P_(mouth="flat",brow=.95,eyes="wide",lift=.15,gaze=(-.75,.05)),e=(.02,1.32,1.42),ang=-52,near=(.24,.72),face=62,k=.7)
# ==== 7. the footprints ===============================================================================================
def b11(): S=M.reach(B.stroll(10,view=16),(.42,.92,-20),None); return field_(P_(mouth="flat",brow=.8,gaze=(.75,-.1)),e=(.15,1.30,1.95),at=(.18,1.00,-1.5),ang=-20,S=S)
MUDP=lambda:trail([(-2.0,-.84),(.1,-.82),(1.6,-.72),(3.4,-.5)],"shoe",off=0)
def mudman(S_,look,a0,e,at,fov,ang,P,key,extra=()):
    p=place(key,lambda:NIGHTP(mud(P,(.9,-.4),1.9))); a=(a0[0],pg(*a0)-.01,a0[1]); S=S_(a,e); s=person("sajib",S,replace(look,prop="torch"),a,2700,_T,.78); return lit(p,[s],e,at,fov,D2(e,a),lamps=[MOON,*beam(a,S,e,ang,.42,20,.42,1.1,far=2.0,reach=9),*extra])
def c01(): return mudman(lambda a,e:M.reach(body(a,e,34,(-98,-102),(-60,-42)),(.40,.84,-36),None),P_(mouth="shout",brow=.75,eyes="wide",lift=.3,gaze=(.78,.0)),(-.66,-1.02),(.55,1.60,2.05),(.50,.68,-.9),45,-35,MUDP(),"m1")
def c02():
    A=trail([(-2.0,-.84),(.1,-.82),(1.6,-.72),(3.4,-.5)],"shoe",off=0); return mudman(lambda a,e:M.reach(B.stroll(10,view=16),(.40,.82,-42),None),P_(mouth="flat",brow=.75,lids=.12,gaze=(.55,-.75)),(-.30,-1.0),(.62,1.62,1.95),(.62,.62,-.9),46,-38,A,"m1")
def c03():
    A=trail([(-1.9,.20),(2.3,-.20)],"shoe",off=0); C=trail([(-.05,.60),(.35,.46),(2.3,.24)],"shoe",off=.5); p=place("m3",lambda:NIGHTP(mud(A+C,(.3,.1),1.6))); L=[MOON,Lamp("spot",(-1.15,1.15,.75),(.60,0,.12),(17,13,7.6),cone=36,soft=.8,haze=.16,blur=2,reach=9),Lamp("spot",(.2,2.2,1.6),(.3,0,0),(.10,.14,.24),cone=60,soft=1,haze=0,blur=4,reach=8)]
    return lit(p,[],(.30,1.75,1.55),(.35,0,.06),44,2.9,lamps=L,fog=.09)
def c04(): return r40()
def c05(): return field_(P_(mouth="flat",brow=1.0,eyes="wide",lift=.2,gaze=(.15,-.75)),e=(.05,1.32,1.48),ang=-58,near=(.24,.72),face=56,k=.7,extra=[puff((A6[0]+.40,A6[1]+1.12,A6[2]+.06),.24,.18,4)])
# ==== 8. grandmother: both stay in the picture ========================================================================
def fire(u,dl,kl,dn=(.28,.44,-8),kn=(-.23,.40,-20),df=(.31,.42,-20),kf=(-.30,.42,-20)):
    p=YN(); e=(.02,1.00,3.45-.32*u); d=seated("dadi",(-1.00,-.115,.42),e,48,dl,FR_(.75),near=dn,far=df,px=2500,glow=.80); k=seated("kid",(.98,-.14,.52),e,128,kl,FR_(-.75),near=kn,far=kf,px=2500,glow=.80); return lit(p,[p.sheets[2],d,k],e,(-.01,.70,-.2),42,3.1)
LK,LD=dict(gaze=(-.55,.15)),dict(gaze=(.6,-.1))
def d01(): return fire(0,P_(mouth="smile",lids=.12,**LD),P_(mouth="a",open=.4,brow=.4,lift=.3,**LK))
def d02(): return fire(.35,P_(mouth="o",brow=.35,lids=.10,**LD),P_(mouth="flat",eyes="wide",brow=.5,lift=.35,**LK),dn=(.44,.72,30))
def d03(): return fire(.65,P_(mouth="flat",lids=.12,**LD),P_(mouth="e",brow=.95,eyes="wide",lift=.2,**LK))
def d04(): return fire(1,P_(mouth="a",open=.4,brow=.1,lids=.18,**LD),P_(mouth="flat",eyes="wide",brow=.4,lift=.35,**LK),dn=(.42,.80,78))
CM=replace(MOON,color=(.085,.122,.21))
def dark_(look,e=(-.02,1.32,1.45),at=(.03,1.05,-1.5),**k): return field_(look,e=e,at=at,near=None,light=replace(COLD,amb=(.20,.215,.25),rim_c=(.42,.54,.80)),moon=CM,glow=1.0,fog=.145,face=66,**{**dict(f=(-76,-84)),**k})
def e01(): return field_(P_(mouth="flat",brow=.9,lids=.05,gaze=(.35,-.55)),e=(-.02,1.32,1.48),at=(.03,1.05,-1.5),ang=-62,near=(.22,.74),face=60,k=.45,haze=1.0)
def e02(): return dark_(P_(mouth="flat",brow=1.0,eyes="wide",lift=.25,gaze=(0,0)),f=(-72,-80))
def e03(): return dark_(P_(mouth="flat",brow=1.0,eyes="wide",lift=.5,gaze=(1.0,.05)),e=(-.02,1.32,1.30))
def e04(): return dark_(P_(mouth="teeth",brow=1.0,eyes="wide",lift=.5,gaze=(1.0,.05)),e=(.34,1.33,1.05),at=(.46,1.10,-1.9))
# ---- in the order of the story: name, seconds, who, words on the picture, what happens
T5,T6,T7,T8="৫. ফাঁকা রাস্তা","৬. বাবার গলা","৭. পায়ের ছাপ","৮. দাদির কথা"
STORY=[("a01",4.0,"",T5,"কুয়াশার রাতে বাস থামে, সজীব নামে। শুধু ইঞ্জিনের শব্দ"),("a02",3.4,"ভাই, বাড়ি থেইকা কেউ নিতে আসব না?",T5,"হেলপার দরজা থেকে জিজ্ঞেস করে"),("a03",3.0,"কেউ জানেই না যে আমি আইতেছি।",T5,"সজীব উত্তর দেয়। ক্যামেরা একই জায়গায়"),("a04",3.6,"তাইলে এই কুয়াশায় মাঠে নাইমেন না।",T5,"হেলপারের মুখ গম্ভীর হয়ে যায়"),("a05",6.4,"এই বিলে মানুষরে কানাভুলায় ধরে। চেনা মানুষের গলায় ডাকে।",T5,"গলা নামিয়ে সাবধান করে"),("a06",3.8,"এই মাঠ আমি চোখ বাইন্ধা পার হইছি, ভাই।",T5,"সজীব হেসে উড়িয়ে দেয়"),("a07",4.0,"",T5,"বাসের লাল আলো কুয়াশায় মিলিয়ে যায়। চারদিক চুপ"),("a08",5.4,"মাঠের ওপারেই বাড়ি। সোজা হাঁটলে দশ মিনিট।",T5,"টর্চ জ্বালিয়ে মাঠের দিকে নামে"),
("b01",4.6,"কুয়াশাটা ছিল ঠিক চোখে বাঁধা গামছার মতো।",T6,"কুয়াশা ঘিরে ধরে, টর্চের আলো হাতের সামনেই থেমে যায়"),("b12",4.2,"শুধু এবার ওটা খোলার কোনো উপায় ছিল না।",T6,"এক হাত বাড়িয়ে কুয়াশার ভেতর পথ খোঁজে"),("b02",3.6,"সজীব... ও সজীব...",T6,"দূর থেকে বাবার গলা। সজীব থমকে দাঁড়ায়"),("b03",2.6,"",T6,"ক্যামেরা ডাকের দিকে যায়। সেখানে কেউ নেই"),("b04",2.0,"আব্বা?",T6,"সজীব সাড়া দেয়"),("b05",4.0,"এইদিকে আয়, বাপ। এইদিকে।",T6,"যেখান থেকে ডাক আসছে, সেখান থেকে সজীবকে দেখা যায়"),("b06",7.6,"ঠিক সেই কথা, ঠিক সেই গলা। আর আমি তো জানি, এই গলা নকল করা যায় না।",T6,"সজীবের মুখে স্বস্তির হাসি"),("b07",4.0,"আব্বা! আমি এইখানে!",T6,"আশার দৌড়। সামনে হারিকেনের মতো হলুদ আলো"),("b08",2.6,"",T6,"আলোটার কাছে পৌঁছে হাত বাড়ায়"),("b09",4.6,"আমি যত এগোই, গলাটা তত দূরে সরে যায়।",T6,"আলো দপ করে নিভে যায়। হাত শূন্যে"),("b10",9.0,"আমি যে আসছি, সেটা তো কেউ জানেই না। তাহলে আমাকে ডাকছে কে?",T6,"আগে বলে: “তখনই কথাটা মাথায় এলো।” ভয় ঢোকে, শুধু চোখ সরে"),
("b11",3.6,"",T7,"দ্রুত হাঁটছে, কান পেতে আছে"),("c01",4.0,"ও ভাই! সামনে কেউ আছেন?",T7,"ভেজা মাটিতে টাটকা জুতার ছাপ"),("c02",4.4,"",T7,"কোনো জবাব নেই। ছাপ ধরে হাঁটতে থাকে"),("c03",3.4,"",T7,"একজোড়া ছাপ হয়ে গেছে দুইজোড়া, পাশাপাশি"),("c04",4.4,"",T7,"নিজের জুতা রাখে, খাপে খাপে মিলে যায়। আলোর কিনারায় একটা খালি পায়ের ছাপ"),("c05",7.6,"এতক্ষণ আমি কোনো মানুষের পিছু নিইনি। আমি নিজেরই পিছু নিয়েছিলাম।",T7,"সজীব বুঝে ফেলে, সে গোল হয়ে ঘুরছে"),
("mix",2.4,"",T8,"টর্চের আলো আস্তে আস্তে হয়ে যায় চুলার আগুন"),("d01",3.4,"কানাভুলা ধরলে কী করে, দাদি?",T8,"অনেক বছর আগের রাত। দাদি আর ছোট সজীব"),("d02",7.2,"মারে না, ধরেও না। খালি হাঁটায়। হাঁটাইতে হাঁটাইতে বিলের পানিতে নিয়া যায়।",T8,"দাদি বলে, ছোট সজীব চোখ বড় করে শোনে"),("d03",2.6,"তাইলে বাঁচব কেমনে?",T8,"দুজন সবসময় এক ফ্রেমে, কাট নেই"),("d04",5.0,"হাঁটবি না। যে বইসা থাকে, তারে সে পায় না।",T8,"দাদি হাত তুলে নিয়মটা বলে দেয়"),("e01",2.8,"",T8,"আগুন আবার টর্চের আলো। সজীব টর্চ নামায়"),("e02",3.4,"",T8,"টর্চ নিভিয়ে নিঃশ্বাস আটকে দাঁড়ায়। তিন সেকেন্ড কোনো শব্দ নেই"),("e03",3.6,"কী রে বাপ, থামলি ক্যান?",T8,"গলাটা একদম কানের কাছে। শুধু চোখ সরে যায়"),("e04",3.4,"",T8,"ক্যামেরা তার কাঁধের পাশ দিয়ে তাকায়। শুধু অন্ধকার। এখানেই শেষ")]
def finish(n,im):
    H,W=im.shape[:2]; im=im.copy(); c=next(q for q in STORY if q[0]==n)[2]
    if n=="a01": put(im,"রাত সাড়ে বারোটা",H*.062,W*.055,H*.115,1,left=True)
    if n=="b08":   # the small light he reaches for: a flame in fog
        y,x=np.mgrid[0:H,0:W]; d=np.hypot(x-W*.592,y-H*.375)/H; g=np.exp(-(d/.013)**2)*1.1+np.exp(-(d/.045)**2)*.42+np.exp(-(d/.16)**2)*.20; im=(im+g[...,None]*np.array([255,178,72])).clip(0,255).astype("u1")
    if c: put(im,c,H*.053,W/2,H*.925,1,(255,255,255))
    return im
def pages():
    """The pictures with their times and what happens, six a page."""
    import textwrap; from PIL import Image; from all_sheet_put import put as pt
    a,b=(cv2.imread(f"/tmp/raw2hd_{n}.png") for n in("c05","d01")); cv2.imwrite(str(S2/"mix.jpg"),np.clip(cv2.GaussianBlur(a,(0,0),14)*.5+b*.58,0,255).astype("u1"),[cv2.IMWRITE_JPEG_QUALITY,95])
    W,G,w=2000,40,940; h=w*9//16; P=[]; t=0; no=0; mm=lambda q:"%d:%02d"%(q//60,q%60); groups=[]
    for q in STORY:
        if not groups or groups[-1][0]!=q[3] or len(groups[-1][1])==6: groups.append((q[3],[]))
        groups[-1][1].append(q)
    for title,g in groups:
        im=Image.new("RGB",(W,125+(len(g)+1)//2*(h+125)),"#14181f"); pt(im,G,36,title,46,"#f2e9d8")
        for i,(n,sec,c,_,what) in enumerate(g):
            no+=1; x=G+i%2*(w+G); y=125+i//2*(h+125); im.paste(Image.open(S2/f"{n}.jpg").resize((w,h),Image.LANCZOS),(x,y)); pt(im,x+4,y+h+14,f"{no}. {mm(t)} - {mm(t+sec)}",27,"#e0a458"); [pt(im,x+4,y+h+54+j*36,l,26,"#d8d2c4") for j,l in enumerate(textwrap.wrap(what,70)[:2])]; t+=sec
        P.append(im)
    P[0].save(S2/"kanabhula-2-sheet.pdf",save_all=True,append_images=P[1:],resolution=110,quality=90); [q.resize((1200,int(q.height*.6))).save(f"/tmp/p2_{i}.jpg") for i,q in enumerate(P)]; print("pages",len(P),"pictures",no,"length",mm(t))
if __name__=="__main__":
    if sys.argv[1:]==["pages"]: pages(); sys.exit()
    small="--small" in sys.argv; W,H=(640,360) if small else (1600,900); OPN.Q=.5 if small else 1.1; have={k:v for k,v in globals().items() if len(k)==3 and k[1:].isdigit() and k[0] in "abcde"}; want=[a for a in sys.argv[1:] if a in have] or [q[0] for q in STORY if q[0]!="mix"]; f=Film(W,H,1.4); last=None
    key=lambda n:"b" if n in("b11","c05","e01","e02","e03","e04") else n if n[0]=="c" else n[:1]+("r" if n in("a07","a08") else "")
    for n in sorted(want,key=lambda n:(key(n),n)):
        t=time.time(); SEEN.clear()
        try: p=have[n]()
        except Exception: import traceback; print(n,"FAILED",traceback.format_exc()[-300:],flush=True); KEEP.clear(); continue
        k=next(iter(KEEP))
        if k!=last: f.kept.clear(); last=k
        p=replace(p,sheets=[Sheet(footshadow(4.2,.62,120),(a[0],a[1]-.045,a[2]-.012),.125,0,1) for q,_,a in SEEN if q not in("dadi","kid")]+p.sheets); im=f.shot(p); print(n,round(time.time()-t,1),flush=True); cv2.imwrite(f"/tmp/raw2{'' if small else 'hd'}_{n}.png",im[...,::-1]) if n in("c05","d01") else None; cv2.imwrite(f"/tmp/x2_{n}.png" if small else str(S2/f"{n}.jpg"),finish(n,im)[...,::-1],[] if small else [cv2.IMWRITE_JPEG_QUALITY,95])
