"""Key pictures of the film: camera, people, caption. The video later glides from one to the next without a cut."""
import sys; from pathlib import Path as _P; _H=_P(__file__).resolve().parent; sys.path[:0]=[str(_H.parents[2]),str(_H)]
from dataclasses import replace
from math import pi, sin, cos
import numpy as np
import building as B
from stickman import stick
from stickman.film import keep
from stickman.lettering import caption
from stickman.render import Card, ClipRenderer
from stickman.stage import Stage
P=stick.Pose
def at(room,x,z,y=0): cx,cy=B.WHERE[room]; return (cx+x,cy+y,z)
def cam(room,eye,aim,f=38): return at(room,eye[0],eye[2],eye[1]),at(room,aim[0],aim[2],aim[1]),f

chor=dict(plan=P(turn=.30,nod=-.25,mouth="grin",brow=-.7,lids=.32,prop="notebook",hr=(.36,-.02),hl=(-.30,-.30),gaze=(.7,-.4)),
 lie=P(turn=.30,mouth="a",open=.8,brow=-.35,lids=.20,prop="call",hr=(.37,.22),hl=(-.46,.02),lean=.03),
 joy=P(turn=.2,mouth="grin",eyes="happy",brow=.3,prop="call",hr=(.37,.22),hl=(-.42,.18)),
 bored=P(turn=-.1,mouth="flat",brow=.1,lids=.45,prop="call",hr=(.37,.22),hl=(-.2,-.40),sweat=.4),
 sweat=P(turn=.15,mouth="teeth",brow=.8,lids=.02,eyes="wide",sweat=1,prop="call",hr=(.37,.22),hl=(-.26,.26)),
 beg=P(turn=.35,mouth="o",open=.35,brow=.6,lids=.15,sweat=1,prop="call",hr=(.37,.22),hl=(-.08,-.02),nod=.1,gaze=(.6,.3)),
 fear=P(turn=-.65,mouth="shout",brow=1,eyes="wide",lids=0,lift=1,sweat=1,hl=(-.40,.20),hr=(.42,.20),squash=-.05),
 caught=P(turn=-.35,mouth="sad",brow=1,lids=.3,tear=1,sweat=.6,hl=(-.06,-.34),hr=(.08,-.34),nod=-.25))
rak=dict(shock=P(turn=-.25,mouth="shout",eyes="wide",lids=0,lift=1,brow=.7,prop="call",hr=(.37,.22),hl=(-.40,.24)),
 give=P(turn=.2,mouth="grin",eyes="happy",prop="call",hr=(.37,.22),hl=(-.46,.10),lean=-.03),idle=P(turn=.3,mouth="smile",hl=(-.40,.28)))
nus=P(turn=-.45,mouth="smile",lids=.1,lift=.5,prop="type",hr=(.46,.06),hl=(-.44,.26),roll=-.10,gaze=(-.6,.1),lean=-.04)
tan=P(turn=.15,mouth="sad",brow=.9,lids=.35,prop="wallet",hr=(.48,-.02),hl=(-.42,-.12),gaze=(.7,-.4))
sad=dict(cook=P(turn=.35,mouth="smile",brow=-.25,lids=.28,prop="ladle",hr=(.42,-.10),hl=(-.32,-.34),gaze=(.4,.1)),
 call=P(turn=-.2,mouth="smile",brow=-.35,lids=.25,prop="call",hr=(.37,.22),hl=(-.30,-.28),gaze=(.5,.1)))
ins=dict(line=P(turn=.55,mouth="smile",brow=-.6,lids=.25,prop="call",hr=(.37,.22),hl=(-.30,-.30),gaze=(.8,0)),
 knock=P(turn=.75,mouth="flat",brow=-.7,lids=.2,hr=(.52,.10),hl=(-.28,-.36),gaze=(.9,0),lean=.05),
 win=P(turn=.35,mouth="smile",brow=-.4,lids=.18,prop="cuffs",hr=(.44,.08),hl=(-.32,-.28),gaze=(.4,0)))
cop=P(turn=.7,mouth="flat",brow=-.7,lids=.2,gaze=(.9,0))

DESK=(-0.02,-1.72)
def mimi(s,snore=True,pose=None):
    x,y,z=at("mim",0.80,-1.27,0.90)
    n=len(s.cards); s.person("mim",pose or P(turn=.05,mouth="o",open=.7,eyes="shut",hl=(-.15,-.56),hr=(.15,-.56)),(x,y,z),tilt=pi/2,yaw=0,contact=0,shadow=False)
    for c in s.cards[n:]:
        a=c.pic.astype(float); a[:,:,:3]*=(.86,.86,1.0); c.pic=a.astype('u1')
    if snore:
        for i in range(3):
            k=.17+.07*i; pic=caption("z","dfe6ff"); s.cards.append(Card(pic,at("mim",-.78+.17*i,-1.2,1.02+.20*i),(k*pic.shape[1]/pic.shape[0],k),0,shadow=False,tilt=.15*(i-1),contact=0,name=f"z{i}"))
def smoke(s):
    r=np.random.default_rng(3)
    for i in range(16):
        u=i/16; s.puffs.append((at("sadia",.72+.10*sin(i*2.1)*(.4+u),-2.55,1.18+.95*u),.05+.10*u,(1,.97,.92),.20*(1-u)))
def crowd(s,skip=()):
    if "rakib" not in skip: s.person("rakib",rak["idle"],at("rakib",.05,-1.15))
    if "nusrat" not in skip: s.person("nusrat",nus,at("nusrat",.05,-1.05))
    if "tanvir" not in skip: s.person("tanvir",tan,at("tanvir",.05,-1.0))
    if "mim" not in skip: mimi(s)
def thief(s,k): s.person("chor",chor[k],at("chor",*DESK))
def police(s,k="knock",x=(-.02,.0)):
    s.person("rahim",replace(cop,turn=.8),at("stair",-.78,-1.05)); s.person("karim",cop,at("stair",-.16,-1.15)); s.person("inspector",ins[k],at("stair",.45,-.62))

S=[]
T=1.45
def shot(cap,why):
    def d(f): S.append((cap,why,f)); return f
    return d
@shot("পাঁচটা নাম","চোরের খাতা থেকে শুরু")
def a1(s): thief(s,"plan"); return cam("chor",(.45,1.62,1.9),(.16,1.36,-1.9),34)
@shot("নুসরাত, তানভীর","বোর্ডে সবার ছবি")
def a2(s): return cam("chor",(.60,1.66,.95),(.42,1.52,-3.1),32)
@shot("ব্যাংকের অফিসার সেজে","ভুয়া ব্যাংক, পাঁচটা ফোন")
def a3(s): thief(s,"lie"); return cam("chor",(-.35,1.60,3.2),(.02,1.32,-1.9),36)
@shot("হ্যাক হয়েছে!","রাকিব ঘাবড়ে গেল")
def a4(s): s.person("rakib",rak["shock"],at("rakib",-.05,-1.15)); return cam("rakib",(.30,1.50,2.4),(.05,1.28,-1.6),35)
@shot("পিনও দিয়ে দিল।","দেয়ালে পিন লেখা!")
def a5(s): s.person("rakib",rak["give"],at("rakib",.30,-1.10)); return cam("rakib",(.10,1.62,2.5),(.42,1.38,-1.6),36)
@shot("আগে একটা পোস্ট","নুসরাতের সেলফি")
def a6(s): s.person("nusrat",nus,at("nusrat",.10,-1.10)); return cam("nusrat",(.35,1.50,3.0),(.22,1.32,-1.7),38)
@shot("তেরো টাকা আছে।","তানভীরের খালি মানিব্যাগ")
def a7(s): s.person("tanvir",tan,at("tanvir",.10,-1.10)); return cam("tanvir",(-.20,1.62,2.8),(.12,1.32,-1.7),38)
@shot("ঘুম থেকেই উঠল না।","মিম আর ৫টা অ্যালার্ম")
def a8(s): mimi(s); return cam("mim",(.0,1.55,2.4),(-.30,1.12,-1.7),40)
@shot("লেখেন… এক।","সাদিয়া কল ট্রেস করছে")
def a9(s): smoke(s); s.person("sadia",sad["call"],at("sadia",.02,-1.70)); return cam("sadia",(-.10,1.52,2.3),(.10,1.22,-2.0),36)
@shot("তরকারি পুড়ে যাচ্ছে।","পাশে ঝুলছে পুলিশের পোশাক")
def a10(s): smoke(s); s.person("sadia",sad["cook"],at("sadia",-.02,-1.75)); return cam("sadia",(1.50,1.62,1.75),(-.66,1.34,-2.0),51)
@shot("চল্লিশ মিনিট গেল।","এক ফ্রেমে সবাই")
def a11(s): thief(s,"bored"); crowd(s); smoke(s); s.person("sadia",sad["cook"],at("sadia",.02,-1.75)); return (1.2,5.4,14.5),(-.1,4.75,-1.2),39
@shot("চোর ঘামছে","লোভে ফোন রাখে না")
def a12(s): thief(s,"sweat"); return cam("chor",(.10,1.55,2.0),(-.02,1.36,-1.9),34)
@shot("আপনার দরজায়।","সাদিয়া দরজার বাইরে")
def a13(s): police(s,"line"); return cam("stair",(.0,1.55,4.0),(-.08,1.34,-1.0),39)
@shot("ঠক! ঠক! ঠক!","দেয়ালের দুই পাশে দুই দুনিয়া")
def a14(s): police(s,"knock"); s.person("chor",chor["fear"],at("chor",-.72,-.62)); return cam("stair",(1.10,1.62,6.3),(1.02,1.30,-.8),39)
@shot("সাইবার পুলিশ!","ইন্সপেক্টর সাদিয়া")
def a15(s): s.person("inspector",ins["win"],at("chor",-.66,-.55)); s.person("chor",chor["caught"],at("chor",.22,-.62)); s.person("rahim",replace(cop,turn=-.5,gaze=(-.8,0)),at("chor",.86,-.80)); return cam("chor",(.05,1.55,5.0),(.05,1.30,-.8),40)
@shot("ট্যাগ করেন!","সবাই একই বিল্ডিংয়ে")
def a16(s):
    crowd(s); smoke(s); s.person("inspector",ins["win"],at("chor",-.75,-.55)); s.person("chor",chor["caught"],at("chor",.15,-.62)); s.person("rahim",replace(cop,turn=-.5),at("chor",.90,-.8)); return (3.4,4.4,18.5),(-.8,5.35,-1.0),42

def picture(R,kit,i,W,H,words=True):
    cap,why,f=S[i]; s=Stage(((0,0,0),(0,0,-1),40),T)
    s.cam=f(Stage(((0,0,0),(0,0,-1),40),T)); s.cam=f(s); s=Stage(s.cam,T); f(s)
    F=s.frame([(0,cap)] if words else [],99,lens=.22,low=.80 if i in(10,15) else .775); F.ink=.35 if i in(10,15) else 1.0
    return R.frame(F,kit["world"])
def load(): kit=keep("names",B.build,B); kit["world"].mood=B.MOOD; return kit
if __name__=="__main__":
    from PIL import Image
    W,H=int(sys.argv[2]),int(sys.argv[3]); ids=[int(x)-1 for x in sys.argv[4].split(',')] if len(sys.argv)>4 else range(len(S))
    kit=load(); R=ClipRenderer(W,H,scale=1.4); n=min(8,len(ids)); O=Image.new('RGB',(W*n,H*((len(ids)+n-1)//n)))
    for j,i in enumerate(ids): O.paste(Image.frombytes('RGB',(W,H),picture(R,kit,i,W,H)),(W*(j%n),H*(j//n)))
    O.save(sys.argv[1],quality=92)
