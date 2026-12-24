"""Character sheets of the film, 3840 x 2160: python sheets.py [1 ... 6]"""
import sys, cast; from cast import _P
from stickman.cinema.rig import *; from stickman.cinema import plates as V
from stickman.lettering import letters
from concurrent.futures import ProcessPoolExecutor
OUT=_P(__file__).resolve().parents[1]/"images"; W,H=3840,2160
CREAM=(240,228,204); GOLD=(233,180,76); DIM=(168,180,196)
A=REST
def over(bg,im,x,y):
    if y<0: im=im[-y:]; y=0
    im=im[:max(0,bg.shape[0]-y)]; h,w=im.shape[:2]; X0=max(0,x); X1=min(bg.shape[1],x+w); im=im[:,X0-x:X1-x]; a=im[...,3:4]/255.; bg[y:y+h,X0:X1]=bg[y:y+h,X0:X1]*(1-a)+im[...,:3]
NIGHT=Light(key=(.5,.6,.55),key_c=(.52,.62,.82),amb=(.27,.33,.44),rim=(-.8,.5),rim_c=(.60,.74,1.0),rim_k=.75)
TORCHL=Light(key=(.75,-.45,.55),key_c=(1.35,1.12,.74),amb=(.17,.21,.31),rim=(-.8,.5),rim_c=(.42,.56,.85),rim_k=.7)
STOVE=Light(key=(-.65,-.55,.5),key_c=(1.45,.80,.36),amb=(.24,.18,.20),rim=(-.9,-.1),rim_c=(1.0,.52,.18),rim_k=.9)
DAWN=Light(key=(.7,.35,.5),key_c=(1.15,.86,.70),amb=(.44,.48,.60),rim=(.9,.4),rim_c=(1.0,.72,.50),rim_k=1.0)
SHEETL=Light(key=(.55,.55,.62),key_c=(1.0,.93,.82),amb=(.46,.48,.56),rim_k=.7)
def text(im,t,x,y,size,c=CREAM,plain=False,mid=False,shade=True):
    ref=" ্"[:1]+"র্জ্জূ"; full,tail=(np.asarray(letters(v,int(size),plain),np.float32)/255 for v in(t+ref,"আ"+ref)); one_=np.asarray(letters("আ",int(size),plain)).shape[1]
    w=full.shape[1]-(tail.shape[1]-one_); m=full[:,:w].copy(); m[:,-2:]=0; h,w=m.shape; cols=np.nonzero(m.max(0)>.05)[0]; m=m[:,:cols.max()+3]; h,w=m.shape; x=int(x-w/2) if mid else int(x); y=int(y)
    if shade: s=cv2.GaussianBlur(m,(0,0),size*.10); im[y+4:y+4+h,x:x+w]*=(1-.75*s)[...,None]
    im[y:y+h,x:x+w]=im[y:y+h,x:x+w]*(1-m[...,None])+np.array(c,np.float32)*m[...,None]; return w
def fog(seed,w=W,h=H,top=(34,42,54),bot=(72,84,100)):
    g=np.linspace(0,1,h,dtype=np.float32)[:,None,None]; im=(np.array(top,np.float32)*(1-g)+np.array(bot,np.float32)*g)*np.ones((1,w,1),np.float32); return V.mist(im/255,seed,.30,(.50,.58,.68))*255
def ground(im,x,y,w,k=.55):
    q=np.zeros(im.shape[:2],np.float32); cv2.ellipse(q,(int(x),int(y)),(int(w),int(w*.13)),0,0,360,1,-1); q=cv2.GaussianBlur(q,(0,0),w*.10); im*=(1-k*q)[...,None]
def put(im,pic,x,foot,px,shade=True,w=.30,k=.55):
    """x is the middle, foot the ground."""
    if shade: ground(im,x,foot+4,w*px/TALL,k)
    h,wd=pic.shape[:2]; y0=int(foot-(px-FOOT*px/TALL)); c=max(0,-y0); e=min(h,im.shape[0]-y0); over(im,pic[c:e],int(x-wd/2),max(0,y0))
def bust(who,q,L,r,px=1500,back=False):
    """Round picture of the head."""
    s=PEOPLE[who].look.size; pic=draw(who,q,px,L,back); m=px/TALL; cy=px-(FOOT+s*1.36)*m; cx=pic.shape[1]/2; R_=.47*s*m
    im=np.zeros((2*r,2*r,3),np.float32); g=np.hypot(*np.mgrid[-1:1:2j*r,-1:1:2j*r]); base=np.array(L.amb)*118+np.array(L.key_c)*26; im[:]=base; im*=(1.15-.55*np.clip(g,0,1))[...,None]
    M=np.float32([[r/R_,0,r-cx*r/R_],[0,r/R_,r-cy*r/R_]]); p=cv2.warpAffine(pic.astype(np.float32),M,(2*r,2*r),flags=cv2.INTER_AREA); im=im*(1-p[...,3:4]/255)+p[...,:3]; a=np.clip((1-g)*r,0,1)[...,None]; return im,a
def circle(im,x,y,b,name):
    p,a=b; r=p.shape[0]//2; x,y=int(x),int(y); k=np.clip(1-np.abs(np.hypot(*np.mgrid[-r-8:r+8,-r-8:r+8])-r-1)/3.2,0,1)[...,None]
    im[y-r:y+r,x-r:x+r]=im[y-r:y+r,x-r:x+r]*(1-a)+p*a; z=im[y-r-8:y+r+8,x-r-8:x+r+8]; z[:]=z*(1-k)+np.array(CREAM)*k; text(im,name,x,y+r+16,50,CREAM,mid=True)
def head_line(im,t,sub):
    w=text(im,t,120,70,150,CREAM); text(im,sub,128,250,58,DIM,True); im[330:334,128:128+260]=GOLD
def save(im,n):
    im=V.grade(im/255,n,.28); cv2.imwrite(str(OUT/f"cast-{n}.jpg"),(np.clip(im,0,1)[...,::-1]*255).astype("u1"),[cv2.IMWRITE_JPEG_QUALITY,93])

def one():
    r=np.random.default_rng(2); tex=V.soil(2400,3,[]); im=V.field(tex,W,H,1180,fog=(.33,.40,.49),dens=1.1)
    y=np.arange(H)[:,None,None]; im=np.where(y<1180,np.array((.33,.40,.49),np.float32)*(.52+.48*np.clip(y/1180,0,1)**1.3),im).astype(np.float32)
    trees=np.clip(cv2.GaussianBlur((np.arange(H)[:,None]>1130-90*np.abs(V.noise(4,W,6,1.6)[1])[None]-46).astype(np.float32)*(np.arange(H)[:,None]<1186),(0,0),10),0,1)*.30; im=im*(1-trees[...,None])+np.array((.17,.21,.27))*trees[...,None]
    im=(V.mist(im,9,.34)*255).astype(np.float32); head_line(im,"কানাভুলা","চরিত্র পরিচিতি · ১৯৯৬ সালের শীত, চলনবিল")
    L=replace(SHEETL,amb=(.40,.44,.54),rim_k=.95); px=1620; f=1790
    C=[("helper",Act(turn=.45,mouth="e",**{**A,"hr":(.36,.10)},prop="notes"),"বাসের হেলপার","সাবধান করেছিল"),
       ("dadi",Act(turn=.35,mouth="smile",hl=(-.205,-.573),hr=(.30,-.42),lids=.22,prop="stick"),"দাদি","কানাভুলার গল্প বলতেন"),
       ("kid",Act(turn=.3,mouth="grin",eyes="happy",**A),"ছোট সজীব","গল্প শুনে হাসত"),
       ("sajib",Act(turn=.30,brow=.15,mouth="flat",**{**A,"hr":(.40,-.27)},prop="torch"),"সজীব","১৯, ছয় মাস পর বাড়ি ফিরছে"),
       ("baba",Act(turn=-.30,brow=.45,mouth="flat",**A),"বাবা","একটা কথাও বলেননি")]
    for (n,q,a,b),x in zip(C,(390,980,1500,2080,2690)): put(im,draw(n,q,px,L),x,f,px); text(im,a,x,f+66,84,GOLD,mid=True); text(im,b,x,f+205,46,CREAM,True,True)
    put(im,scarecrow(px,L),3270,f-40,px,True,.12); text(im,"কাকতাড়ুয়া",3270,f+66,84,GOLD,mid=True); text(im,"অন্ধকারে মানুষ মনে হয়",3270,f+205,46,CREAM,True,True); save(im,1)

def person(n,seed,title,sub,who,alt,turns,alts,faces,lights):
    im=fog(seed); head_line(im,title,sub); px=1340; f=1330
    im[f-6:]*=.80; im[f-9:f-6]*=1.25
    for (q,back,nm),x in zip(turns,(330,860,1390,1920)): put(im,draw(who,q,px,SHEETL,back),x,f,px); text(im,nm,x,f+40,46,DIM,True,True)
    for (q,nm,L),x in zip(alts,(2640,3340)): put(im,draw(alt,q,px,L),x,f,px); text(im,nm,x,f+40,46,GOLD,True,True)
    for i,(w_,q,nm,L) in enumerate(faces): circle(im,270+i*470,1725,bust(w_,q,L,205),nm)
    save(im,n)
P_=Act
def turns(prop=""):
    hr={**A,"hr":(.40,-.27)} if prop else A
    return [(P_(turn=0,mouth="flat",**A),False,"সামনে"),(P_(turn=.5,mouth="flat",prop=prop,**hr),False,"একটু পাশ"),(P_(turn=1,mouth="flat",hl=(-.13,-.572),hr=(.13,-.572),lids=.17),False,"আরও পাশ"),(P_(**A),True,"পেছন")]
def two():
    person(2,21,"সজীব","হাতে বোনা সোয়েটার · কাপড়ের ব্যাগে বাবার জন্য চাদর · হাতে টর্চ","sajib","sajib_dawn",turns("torch"),
     [(P_(turn=-.4,brow=.9,mouth="sad",lids=.22),"বিলের ধারে, চাদর গায়ে",NIGHT),(P_(turn=.4,brow=.5,mouth="flat",lids=.25),"ভোরের আলোয়, কাদামাখা",DAWN)],
     [("sajib",P_(turn=.3,mouth="smile",lids=.1),"আত্মবিশ্বাস",SHEETL),("sajib",P_(turn=-.4,brow=-.7,mouth="teeth",lids=.25),"ঝগড়ার রাগ",SHEETL),("sajib",P_(turn=.5,brow=.5,lift=.7,mouth="grin",eyes="wide"),"বাবার গলা!",TORCHL),("sajib",P_(turn=-.3,brow=.9,lift=.4,mouth="flat",gaze=(-.6,0),lids=.05),"সন্দেহ",TORCHL),
      ("sajib",P_(turn=.2,brow=1,lift=1,mouth="o",eyes="wide",sweat=.5),"ভয়",TORCHL),("sajib_dawn",P_(turn=-.3,brow=1,mouth="sad",eyes="shut",tear=.2),"কান চেপে",NIGHT),("sajib_dawn",P_(turn=.4,brow=1,mouth="a",tear=.6,lids=.2),"কান্না",DAWN),("sajib_dawn",P_(turn=.1,lift=.8,brow=.4,mouth="flat",eyes="wide"),"স্তব্ধ",DAWN)],None)
def three():
    person(3,33,"বাবা","পাতলা গেঞ্জি আর চেক লুঙ্গি · খালি পা · চোখে ছয় মাসের অপেক্ষা","baba","baba_dawn",turns(),
     [(P_(turn=-.4,brow=.9,mouth="flat",lids=.35),"সজীবের চাদরে, ভোরে",DAWN),(P_(turn=.4,brow=.4,mouth="smile",lids=.35),"বাড়ি ফেরার পথে",DAWN)],
     [("baba",P_(turn=-.3,brow=.2,lids=.3,mouth="flat"),"চুপচাপ",SHEETL),("baba",P_(turn=.4,brow=.9,mouth="sad",lids=.3),"ছেলে চলে যায়",SHEETL),("baba",P_(turn=.6,brow=.5,lift=.9,eyes="wide",mouth="flat"),"ডাকটা শুনলেন",STOVE),("baba",P_(turn=-.5,brow=.9,mouth="a",lids=.1),"গলায় আওয়াজ নেই",NIGHT),
      ("baba_dawn",P_(turn=.2,brow=.8,eyes="shut",mouth="flat"),"ভোরে, অজ্ঞান",NIGHT),("baba_dawn",P_(turn=-.3,brow=.8,mouth="flat",tear=.3,lids=.35),"ছেলেকে দেখে",DAWN),("baba_dawn",P_(turn=-.2,brow=.6,mouth="e",lids=.3),"“আমি ডাকি নাই”",DAWN),("baba_dawn",P_(turn=.3,brow=.4,mouth="smile",lids=.35),"“চল বাপ”",DAWN)],None)
def four():
    im=fog(45); head_line(im,"দাদি · ছোট সজীব · হেলপার","অল্প সময়ের চরিত্র, কিন্তু একই যত্নে বানানো"); px=1340; f=1330; im[f-6:]*=.80; im[f-9:f-6]*=1.25
    D={**A,"hr":(.30,-.42)}
    S=[("dadi",P_(turn=.3,mouth="smile",prop="stick",**{**D,"lids":.22}),False,"দাদি",SHEETL),("dadi",P_(turn=-.5,mouth="e",hl=(-.205,-.573),hr=(.30,-.02),lids=.22),False,"চুলার আলোয় গল্প",STOVE),("kid",P_(turn=0,mouth="smile",**A),False,"ছোট সজীব",SHEETL),("kid",P_(turn=.5,brow=.5,lift=.8,eyes="wide",mouth="o",hl=(-.40,-.02),hr=(.40,-.02)),False,"গল্প শুনে অবাক",STOVE),("helper",P_(turn=.3,mouth="flat",prop="notes",**{**A,"hr":(.36,.10)}),False,"হেলপার",SHEETL),("helper",P_(**A),True,"পেছন",SHEETL)]
    for (n,q,b,nm,L),x in zip(S,(380,980,1560,2080,2740,3400)): put(im,draw(n,q,px,L,b),x,f,px); text(im,nm,x,f+40,46,GOLD if nm in("দাদি","ছোট সজীব","হেলপার") else DIM,True,True)
    F=[("dadi",P_(turn=.2,mouth="smile",lids=.25),"আদর",SHEETL),("dadi",P_(turn=-.4,brow=.4,lift=.6,mouth="o",lids=.05),"“কানাভুলা…”",STOVE),("dadi",P_(turn=.4,brow=-.5,mouth="flat",lids=.25),"সাবধান",STOVE),("kid",P_(turn=.3,eyes="happy",mouth="grin"),"হাসি",STOVE),("kid",P_(turn=-.3,brow=.9,lift=.6,eyes="wide",mouth="flat"),"ভয় পেলো",STOVE),("helper",P_(turn=.3,mouth="e",lids=.1),"“ভাই…”",SHEETL),("helper",P_(turn=-.3,brow=.8,mouth="flat",lids=.2),"চিন্তা",NIGHT),("helper",P_(turn=.6,brow=.3,lift=.6,mouth="a",lids=.05),"ডাক দেওয়া",NIGHT)]
    for i,(w_,q,nm,L) in enumerate(F): circle(im,270+i*470,1725,bust(w_,q,L,205),nm)
    save(im,4)
def panel(im,x,y,w,h,p,t,s):
    im[y:y+h,x:x+w]=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA); cv2.rectangle(im,(x,y),(x+w,y+h),CREAM,4,cv2.LINE_AA); text(im,t,x+6,y+h+22,72,GOLD); text(im,s,x+8,y+h+120,44,CREAM,True)
def glow(im,x,y,r,c,k):
    h,w=im.shape[:2]; d=np.hypot(np.arange(w)[None]-x,np.arange(h)[:,None]-y)/r; im+=(k*np.exp(-d*d*1.2)+k*.35/(1+(d*2.2)**2))[...,None]*np.array(c,np.float32)
def five():
    im=fog(57); head_line(im,"কানাভুলা","শরীর নেই, মুখ নেই। সিনেমায় শুধু তার চিহ্ন দেখা যাবে, আর চেনা মানুষের গলা শোনা যাবে"); w,h=1130,820; w2,h2=w*3//2,h*3//2
    n=lambda *a:V.field(*a)
    # 1 the voice pushes the fog
    b=V.field(V.soil(2000,11,[]),w2,h2,int(h2*.62),fog=(.40,.47,.56),dens=1.7); b=V.mist(b,12,.35); z=cv2.resize(V.noise(300,420,8,2.8),(w2,h2),interpolation=cv2.INTER_CUBIC); yy,xx=np.mgrid[0:h2,0:w2].astype(np.float32); cx,cy=w2*.70,h2*.40; d=np.hypot(xx-cx,(yy-cy)*1.15); rg=0
    br=np.clip(.5+cv2.resize(V.noise(200,300,31,2.2),(w2,h2),interpolation=cv2.INTER_CUBIC)*.55,0,1); face_=np.clip((cx-xx)/np.maximum(d,1)*.9+.35,0,1)**1.2
    for i in range(6): R_=150+i*120; rg=rg+np.exp(-((d+z*34-R_)/(20+i*7))**2)*(.95-.13*i)
    hollow=np.exp(-(((xx-cx)/(95+z*16))**2+((yy-cy)/(210+z*22))**2)**1.4); b=b*(1-.20*hollow)[...,None]
    b=b+(rg*.150*br*face_)[...,None]*np.array((.80,.90,1.0),np.float32); b=(b*255).astype(np.float32)
    q=draw("sajib",P_(**{**A}),1000,NIGHT,True); put(b,q,w2*.24,h2*.985,1000); panel(im,120,430,w,h,b,"১. গলা","কুয়াশা কেঁপে সরে যায়, কিন্তু ওখানে কেউ নেই")
    # 2 bare prints that make themselves
    pr=[(1010+(-1)**i*62+26*sin(i*1.3),1960-i*215,128,-5*(-1)**i,"bare",i%2==0,1) for i in range(9)]
    b=V.field(V.soil(2000,3,pr),w2,h2,int(h2*.30),fog=(.36,.43,.52),dens=1.25,span=(-.55,1.55)); b=V.mist(b,14,.28); b=(b*255).astype(np.float32); panel(im,1355,430,w,h,b,"২. খালি পায়ের ছাপ","নিজে নিজে তৈরি হয়, পায়ের মালিককে দেখা যায় না")
    # 3 the light that goes out
    b=V.field(V.soil(2000,17,[]),w2,h2,int(h2*.60),fog=(.20,.25,.32),dens=1.5)*.75; b=V.mist(b,15,.32,(.34,.41,.50)); b=(b*255).astype(np.float32); X,Y=w2*.66,h2*.545; glow(b,X,Y,235,(255,170,62),.62); glow(b,X,Y,58,(255,222,140),1.0); glow(b,X,Y+190,150,(200,120,40),.16)
    q=draw("sajib",P_(turn=.6,**{**A,"hr":(.40,-.27)},prop="torch"),1000,replace(NIGHT,key=(.8,.1,.4),key_c=(1.1,.76,.42)),True); put(b,q,w2*.22,h2*.985,1000); panel(im,2590,430,w,h,b,"৩. হলুদ আলো","কাছে গেলেই দপ করে নিভে যায়")
    # below: scarecrow and the light of the film
    px=900; f=2075; put(im,scarecrow(px,SHEETL),420,f,px,True,.12); put(im,scarecrow(px,TORCHL),880,f,px,True,.12); text(im,"কাকতাড়ুয়া",1130,1500,76,GOLD); text(im,"কুয়াশায় একমাত্র “মানুষ”",1133,1610,44,CREAM,True); text(im,"দিনে আর টর্চের আলোয়",1133,1670,44,DIM,True)
    text(im,"এক মুখ, চার রকম আলো",1790,1500,64,GOLD)
    for i,(L,nm) in enumerate(((NIGHT,"কুয়াশার রাত"),(TORCHL,"টর্চ"),(STOVE,"চুলা"),(DAWN,"ভোর"))): circle(im,1960+i*500,1832,bust("sajib",P_(turn=.35,brow=.3,mouth="flat",lids=.12),L,205),nm)
    save(im,5)
def six():
    from stickman.cinema import motion as M
    im=fog(61); head_line(im,"ভঙ্গি ও নড়াচড়া","প্রতিটা ভঙ্গি আসল মানুষের রেকর্ড করা নড়াচড়া (motion capture) থেকে নেওয়া"); px=1010; L=replace(SHEETL,rim_k=.9)
    def row(P,f,x0,dx):
        im[f-4:f-1]*=1.22; im[f-1:f+300]*=.94
        for i,(w_,S,q,l,nm) in enumerate(P):
            x=x0+i*dx; ground(im,x,f+4,.26*px/TALL,.5); pic=draw_skel(w_,S,q,px,l); h,wd=pic.shape[:2]; y0=int(f-(px-FOOT*px/TALL)); c=max(0,-y0); over(im,pic[c:min(h,H-y0)],int(x-wd/2),max(0,y0))
            if nm: text(im,nm,x,f+34,46,DIM,True,True)
    S,_=M.play("walk",view=24); row([("sajib",S[42+i*6],Act(mouth="flat",lids=.17),L,"") for i in range(6)],1140,260,325)
    S,_=M.play("run",view=18); row([("sajib",S[i],Act(mouth="teeth",brow=.7,eyes="wide",lift=.4),L,"") for i in(2,12,22,48)],1140,2320,405)
    text(im,"হাঁটা",120,352,76,GOLD); text(im,"এক পা থেকে আরেক পা",330,372,44,DIM,True); text(im,"দৌড়ে এসে থামা",2130,352,76,GOLD); text(im,"শরীরের ভার আগে যায়, পা পরে থামে",2720,372,44,DIM,True); text(im,"গল্পের ভঙ্গি",120,1262,76,GOLD)
    g=lambda n,i,am=None,**k:(lambda s:M.aim(s,am) if am is not None else s)(M.play(n,**k)[0][i])
    row([("sajib",g("walk_scared",32,-14,view=30),Act(brow=.9,lift=.5,eyes="wide",mouth="flat",prop="torch"),TORCHL,"ভয়ে পা ফেলা"),("sajib",g("search",100,-42),Act(brow=.8,mouth="o",lids=.1,gaze=(.3,-.7),prop="torch"),TORCHL,"ঝুঁকে ছাপ দেখা"),
        ("sajib_dawn",g("cold",60,view=62),Act(brow=.9,mouth="sad",lids=.3),NIGHT,"শীতে কুঁকড়ে যাওয়া"),("baba",g("tired",96,view=26,upright=.35),Act(brow=.7,lids=.32,mouth="flat"),NIGHT,"ক্লান্ত পায়ে বাবা"),("dadi",g("old",110,view=30,upright=.62),Act(lids=.25,mouth="smile"),L,"দাদির হাঁটা"),("kid",g("happy",30,view=28,upright=.5),Act(eyes="happy",mouth="grin"),L,"খুশিতে ছোট সজীব")],2040,330,630)
    save(im,6)
F=[one,two,three,four,five,six]
def go(i): F[i-1](); return i
if __name__=="__main__":
    with ProcessPoolExecutor(2) as e: print(list(e.map(go,[int(a) for a in sys.argv[1:]] or [1,2,3,4,5,6])))
