"""Twelve moments of the film, in the order of the story."""
import sys; from pathlib import Path as _P; _H=_P(__file__).resolve().parent; sys.path[:0]=[str(_H.parents[2]),str(_H)]
from dataclasses import replace
import numpy as np, time
from PIL import Image
import country as C
from country import *
from people import *
from stickman.render import ClipRenderer,Set,NOON,GOLDEN,Card,Mood
from stickman.stage import Stage
from stickman.geom import Shape,mat
from stickman.lettering import caption,Atlas
from stickman import vehicles
G=lambda x,z:float(ground(x,z))
MORN=replace(NOON,sun=(-.62,.34,.55),sun_color=(4.0,2.7,1.5),sky_color=(.62,.76,1.12),bounce=(.50,.52,.36),fog=(.62,.72,.86),fog_density=.0006,sky_horizon=(1.0,.88,.70),sky_zenith=(.28,.52,.86),sky_glow=(.6,.40,.16),bloom=.32,exposure=.84)
DAY=replace(NOON,sun=(.50,.66,.42),fog_density=.0004,exposure=.80,bounce=(.42,.50,.30),fog=(.52,.68,.90),cloud=.50)
SUNSET=replace(GOLDEN,sun=(-.35,.34,-.60),sun_color=(4.8,2.6,1.1),sky_color=(.62,.56,.92),bounce=(.52,.36,.26),fog=(.88,.58,.50),fog_density=.0006,sky_horizon=(1.0,.62,.30),sky_zenith=(.62,.42,.58),sky_glow=(1.0,.50,.12),cloud=.62,cloud_lit=(1.0,.72,.48),cloud_shade=(.62,.42,.56),card_sun=(1.06,.94,.80),card_shade=(.86,.74,.76),exposure=.92,bloom=.45,glow=.8)
GREY=replace(NOON,sun=(.30,.75,.40),sun_color=(.85,.85,.95),sky_color=(.95,1.02,1.22),bounce=(.42,.42,.44),fog=(.62,.66,.74),fog_density=.0052,sky_horizon=(.70,.73,.79),sky_zenith=(.46,.52,.62),sky_glow=(.05,.05,.05),cloud=.85,cloud_lit=(.80,.83,.88),cloud_shade=(.50,.54,.62),card_sun=(.92,.93,1.0),card_shade=(.78,.80,.90),saturation=.82,glow=1.0)
WINTER=replace(NOON,sun=(-.55,.36,.50),sun_color=(3.3,2.6,2.0),sky_color=(.80,.95,1.5),bounce=(.62,.68,.86),fog=(.80,.86,.97),fog_density=.0024,sky_horizon=(.98,.90,.86),sky_zenith=(.40,.58,.86),cloud=.5,exposure=.82)
AUTUMN=replace(GOLDEN,sun=(-.50,.44,.52),fog=(.70,.66,.72),fog_density=.0005,exposure=.80,sun_color=(4.4,2.8,1.4),cloud=.45)
def farm(s,her_hat=False,mugs=2):
    """The house, its terrace and two chairs that look at the hill."""
    x,z=-86,30; g=G(x,z); cottage(s,(x-1.5,g,z+8.3),0.0+pi,1.25)
    for i in range(9):
        for j in range(7): s.at(mat((x-3.2+i*.80+(j%2)*.3,g+.03,z-1.2+j*.72),(i*7+j*3)%5*.03)); s.box((0,0,0),(.76,.07,.68),lin("c9bda2")*(.84+.05*((i*5+j*3)%6)),"concrete",step=1)
    s.at(); chair(s,(x-.75,g+.06,z+.2),pi-.10,"b27a44"); chair(s,(x+.75,g+.06,z+.2),pi+.10,"b27a44"); table(s,(x,g+.06,z+.05))
    for i in range(mugs): mug(s,(x-.12+.24*i,g+.73,z+.05),("4a90c0","e8604a")[i])
    if her_hat: straw(s,(x+.75,g+.585,z+.17),1.15,.10)
    q=dict(a=("e8604a","f7c21e"),b=("8f6fd0","f4f0e6"))
    for i,(a,b,k) in enumerate(((-2.6,-.9,1.1),(2.7,-.9,1.2),(-3.1,.7,.9),(3.1,.9,1.0))):
        s.lathe([(.001,0),(.17*k,0),(.23*k,.34*k),(.26*k,.36*k),(.21*k,.38*k),(.001,.34*k)],"b8562f",n=16,p=(x+a,g+.06,z+b)); cards(s,(x+a,g+.55*k,z+b),(.24*k,.20*k,.24*k),16,"5a9a40",i,.30)
        for j in range(14): r=np.random.default_rng(i*50+j); blob(s,(x+a+r.normal(0,.13*k),g+.60*k+r.normal(0,.08),z+b+r.normal(0,.13*k)),(.055,.05,.055),(q["a"] if i%2 else q["b"])[j%2],j,1,layer="plain",lo=.8)
    # the low fence and the washing line
    for i in range(12):
        a=x-6.6+i*1.2
        if abs(a-x)>1.0: s.box((a,g+.42,z-3.4),(.09,.90,.09),"e9e0cc","wood"); 
        if i<11 and abs(a+.6-x)>1.2:
            for h in(.34,.66): s.box((a+.6,g+h,z-3.4),(1.2,.07,.045),"e9e0cc","wood",step=.5)
            for j in range(4): s.box((a+.18+j*.28,g+.44,z-3.36),(.085,.78,.03),"f4ecd8","wood",step=.5)
    grass(s,5200,(x-9,x+9,z-14,z+3),7,lambda a,b:~((np.abs(a-x)<3.7)&(b>z-1.7)),1.0)
def base(season="summer",g=1.0,rich=None,hedge=True,fl=0,trees=True,canopy=None,**fk):
    s=Shape(); road(s); land(s,season,canopy=(g if canopy is None else canopy) if trees else 0,gold=fk.pop("gold",False))
    if trees: forest(s,g,rich or (lambda x,z:np.zeros(len(x),int)),fk.pop("leaf",{"grey":"autumn"}.get(season,season)),**fk)
    if hedge and trees and g>.5: rim(s)
    if fl: flowers(s,fl,(-24,24,-24,22),4)
    return s
def near(x0,z0,a,b): return lambda x,z:np.where(np.hypot(x-x0,z-z0)<a,2,np.where(np.hypot(x-x0,z-z0)<b,1,0))
def show(s,mood,cam,put=None,centre=(0,0,0),radius=80,items=(),size=(540,960),scale=2,atlas=None,lens=.0,lamps=(),name=None,probe=None):
    st=Set(finish(s),mood,atlas,centre=centre,radius=radius,probe=probe or (cam[0][0],cam[0][1]+1,cam[0][2]),baked=True)
    S=Stage(cam,10.0,hold=1000); S.items=list(items)
    if put: put(S)
    F=S.frame(); F.lens=lens; F.lamps=list(lamps); F.ink=0.0
    Rr=ClipRenderer(*size,scale=scale); return Image.frombytes("RGB",size,Rr.frame(F,st))
def who(S,n,q,at,big=1.0,px=1100,**k): S.cards.append(Card(stick.draw(stick.CAST[n],q,px),at,(stick.WIDE*big*stick.CAST[n].size,stick.TALL*big*stick.CAST[n].size),stick.FOOT*big*stick.CAST[n].size,name=n,**k))
def pup(S,at,pose="sit",turn=1,old=False,k=.80): S.cards.append(Card(dog(pose,turn,560,old),at,(1.2*k,1.0*k),.06*k,contact=.30,name="dog"))
BAL,BF=balloon()
def bal(at,yaw=0.,k=1.0): return (BAL,mat(at,yaw,s=k),(1,1,1))
SH={}
def shot(i,cap):
    def d(f): SH[i]=(cap,f); return f
    return d
def text(S,t,at,h,c="2a2420"):
    a=letters_card(t,c); S.cards.append(Card(a,at,(h*a.shape[1]/a.shape[0],h),0,yaw=0,shadow=False,contact=0,name=t))
def letters_card(t,c):
    from stickman.lettering import letters
    m=np.asarray(letters(t,120)); q=[int(c[i:i+2],16) for i in(0,2,4)]; m=np.pad(m,6); return np.ascontiguousarray(np.dstack([(m*(v/255)).astype("u1") for v in q]+[m]))
def sunball(S,at,r,c=(1.0,.86,.55)):
    for k,a in((3.4,.22),(1.9,.30),(1.0,.95),(.8,1.0)): S.puffs.append((at,r*k,c if k>1 else (1,.95,.78),a))
RD=lambda x:float(road_z(x))
def road(s):
    """The lane between the wood and the hillside."""
    x=np.arange(-120,121,1.5); z=road_z(x); d=np.gradient(z,x); n=np.c_[-d,np.ones(len(x))]; n/=np.linalg.norm(n,axis=1)[:,None]; w=np.linspace(-2.7,2.7,5)
    P=np.array([[(a+q*m[0],float(ground(a,b))+.13-.02*abs(q)/2.7,b+q*m[1]) for q in w] for a,b,m in zip(x,z,n)]); k=len(s.v); s.grid(P,"8a8880","asphalt",tile=5,flip=True); s.v[k][:,3:6]=(0,1,0)
    for i in range(0,len(x)-1,3): p,q=P[i,2],P[i+1,2]; o=np.array((n[i,0],0,n[i,1]))*.07; s.add([p-o+(0,.012,0),p+o+(0,.012,0),q+o+(0,.012,0),q-o+(0,.012,0)],np.tile((0,1,0),(4,1)),[(0,0),(1,0),(1,1),(0,1)],[[0,1,2],[0,2,3]],"f0ead8","plain")
    for e,sg in((0,1),(4,-1)): L=P[:,e]+np.array((0,.012,0)); s.grid(np.stack([L,L+np.c_[n[:,0],0*x,n[:,1]]*.10*sg],1),"efe8d6","plain",flip=sg>0); s.v[-1][:,3:6]=(0,1,0)
def signpost(s,x,z):
    g=G(x,z); s.box((x,g+1.25,z),(.12,2.6,.12),"e6dcc6","wood"); s.at(mat((x,g,z),-.95)); s.box((-.10,2.25,.09),(1.95,.40,.05),"efe8d6","wood"); s.box((.35,1.78,.09),(1.35,.36,.05),"efe8d6","wood"); s.at()
def ytext(S,t,at,h,yaw):
    a=letters_card(t,"2a2420"); S.cards.append(Card(a,at,(h*a.shape[1]/a.shape[0],h),0,yaw=yaw,shadow=False,contact=0,name=t))
def seat(s,k=1.25): chair(s,(0,.02,-4),pi,"b9783c",k)
def ring_of_stones(s):
    for i in range(26): a=i*2*pi/26; tile(s,boulder(i%4),np.array([[2.35*cos(a),.05,-4+2.35*sin(a)]]),np.array([[.17]]),np.array([i*1.3]),np.array([(1.25,1.22,1.12)]))
@shot(1,"রাস্তা থেকে মনে হয়, পাশে একটা জঙ্গল")
def a1(**k):
    A=Atlas(256); red=vehicles.car(A,"c8322f"); s=base(rich=lambda x,z:np.where((z>47)&(x>-34)&(x<14),2,np.where((z>40)&(x<50),1,0)),hedge=False)
    for q in range(-34,60,6): wall(s,(q,RD(q)-6.6),(q+6,RD(q+6)-6.6),.80,q+60)
    signpost(s,-19.0,RD(-19)-3.9); grass(s,15000,(-36,26,58,84),3,where=lambda x,z:np.abs(z-road_z(x))>3.0,k=.62)
    r=np.random.default_rng(3); X=r.uniform(-36,60,70); Z=road_z(X)+r.uniform(5.5,17,70); 
    for q in range(4): i=np.arange(70)%4==q; tile(s,boulder(q),np.c_[X,ground(X,Z)+.1,Z][i],(.25+.75*r.random(70)**2)[i][:,None],X[i],np.ones((i.sum(),3)))
    def put(S):
        S.drive(red,(4.5,G(4.5,RD(4.5))+.14,RD(4.5)-1.15),pi/2-.02);
        m=mat((-19,G(-19,RD(-19)-3.9),RD(-19)-3.9),-.95)
        for t,o,h in(("উইকওয়ার ২ মাইল",(-.10,2.12,.15),.27),("উটন হিল",(.35,1.66,.15),.24)): ytext(S,t,tuple((m@np.array((*o,1)))[:3]),h,-.95)
    return show(s,MORN,((-31.5,G(-31,71)+1.9,RD(-31.5)+1.3),(-9,3.3,RD(-9)-4.6),50),put,(-4,0,62),44,atlas=A.array(),**k)
@shot(2,"আকাশ থেকে: নিজের চোখকেই বিশ্বাস করতে পারল না!")
def a2(**k):
    s=base(rich=None); o=(6,34.,30)
    def put(S): who(S,"andy",P(turn=-.10,mouth="o",eyes="wide",lift=.8,prop="camera",hr=(.37,.12),hl=(-.44,.16),nod=-.3,gaze=(-.1,-.6)),(o[0],o[1]+BF+.10,o[2]-.02),.98); S.puffs+=[((o[0],o[1]+BF+2.75+.14*i,o[2]+.05),.20-.025*i,(1.0,.62-.05*i,.20),.32) for i in range(5)]
    return show(s,MORN,((o[0]+1.5,o[1]+BF+2.6,o[2]+5.2),(o[0]-.05,o[1]+BF+1.30,o[2]),48),put,(0,0,0),80,[bal(o,.40+pi/8)],lamps=[((o[0],o[1]+BF+4.2,o[2]+.5),(1.0,.55,.2),5)],**k)
@shot(3,"১৭ বছর আগে: উইনস্টন আর জ্যানেট")
def a3(**k):
    s=base(trees=False); farm(s,mugs=0); x,z=-86,30; g=G(x,z)
    def put(S):
        who(S,"winston",P(turn=.45,mouth="smile",eyes="happy",prop="tea",hr=(.20,-.16),hl=(-.32,-.30)),(x-.62,g+.06,z+.95)); who(S,"janet",P(turn=-.40,mouth="grin",eyes="happy",hr=(.36,-.10),hl=(-.30,-.25),prop="tea",roll=.05),(x+.62,g+.06,z+.98)); pup(S,(x+1.45,g+.06,z+1.35),"sit",-1); sunball(S,(x-125,300,z-800),24)
    return show(s,SUNSET,((x+.0,g+1.72,z+5.4),(x-.02,g+1.80,z-6),53),put,(x,0,z-2),14,**k)
@shot(4,"চেয়ার দুইটা। মানুষ একজন।")
def a4(**k):
    s=base("grey",trees=False); farm(s,True,1); x,z=-86,30; g=G(x,z)
    def put(S):
        who(S,"winston",P(turn=-.55,mouth="sad",brow=.9,lids=.35,gaze=(-.7,-.6),hl=(-.22,-.50),hr=(.24,-.50),nod=-.5),(x-.62,g+.06,z+1.0)); pup(S,(x+.02,g+.06,z-1.25),"sit",1,True); r=np.random.default_rng(1)
        for i in range(26): S.puffs.append(((x+r.uniform(-3,3),g+r.uniform(.05,3.4),z+r.uniform(-2.4,1)),r.uniform(.012,.02),(.86,.90,1.0),.6))
    return show(s,GREY,((x+.05,g+1.70,z-4.7),(x-.05,g+1.26,z+1.5),50),put,(x,0,z),14,**k)
@shot(5,"খালি মাঠ, আর এক অদ্ভুত বুদ্ধি")
def a5(**k):
    s=base("autumn",trees=False); grass(s,9000,(-10,10,20,44),5,k=.75,tint=(1.2,1.0,.85))
    def put(S): who(S,"winston",P(turn=.30,mouth="smile",brow=.3,lift=.6,gaze=(.5,.7),hr=(.34,.20),hl=(-.30,-.25),nod=.3),(-.42,0,36)); pup(S,(.62,0,36.4),"sit",-1)
    return show(s,AUTUMN,((.35,1.15,41.6),(.02,2.05,30),42),put,(0,0,34),18,**k)
@shot(6,"একশো না, এক হাজার না… ছয় হাজার ওক গাছ!")
def a6(**k):
    s=base("autumn",g=0.05,leaf="spring",k=1.0,skip=lambda x,z:(z>35.2)&(np.abs(x-24)<9)|(np.hypot(x-26.6,z-30)<1.6)); grass(s,8000,(8,40,14,46),5,k=.6,tint=(1.15,1.0,.85))
    for i,(a,b) in enumerate(((25.7,37.6),(23.2,37.1))): blob(s,(a,G(a,b)+.05,b),(.36,.17,.32),"5a3d26",i,3,.16,"dirt",.6)
    cx,cz=26.6,30; s.box((cx,.55,cz),(1.7,.42,1.0),"a5713c","wood",step=.3); s.box((cx,.79,cz),(1.6,.06,.9),"5a3f28","dirt")
    for i in range(16): tile(s,C.sapling(i%4),np.array([[cx-.65+.18*(i%8),.62,cz-.25+.42*(i//8)]]),np.array([[.75]]),np.array([i*1.0]),np.array([(1.2,1.1,.95)]))
    s.at(mat((cx-.55,.36,cz+.58),0,pi/2)); s.lathe([(.30,-.05),(.36,-.05),(.36,.05),(.30,.05),(.30,-.05)],"6b4a2c","wood",n=20); s.at(); 
    def put(S):
        who(S,"winston",P(turn=.35,mouth="smile",prop="sapling",hr=(.36,-.10),hl=(-.32,-.2)),(23.25,0,37.6)); who(S,"tom",P(turn=-.35,mouth="grin",prop="spade",hr=(.32,-.25),hl=(-.30,-.2)),(25.0,0,37.2)); who(S,"meg",P(turn=-.4,mouth="smile",eyes="happy",prop="sapling",hr=(.35,.05)),(24.22,0,33.2)); pup(S,(24.3,0,39.0),"sit",1)
    return show(s,AUTUMN,((24.1,2.7,44.6),(24.3,1.35,30),44),put,(23,0,28),34,**k)
@shot(7,"বসন্ত, গ্রীষ্ম, শরৎ, শীত… এক টানে ১৭ বছর")
def a7(**k):
    s=base("year",g=.80,rich=lambda x,z:np.where((z>40)&(x>38),2,np.where((z>14)&(x>28),1,0)),hedge=False)
    def put(S):
        r=np.random.default_rng(2)
        for i in range(150): S.puffs.append(((r.uniform(30,66),r.uniform(6,24),r.uniform(-60,-16)),r.uniform(.10,.20),(1,1,1),.85))
        for i in range(70): S.puffs.append(((r.uniform(38,58),r.uniform(7,15),r.uniform(-12,18)),r.uniform(.07,.13),((.95,.45,.12),(.92,.62,.16))[i%2],.95))
    return show(s,replace(DAY,sun=(-.55,.50,.45),cloud=.6),((49.2,25,84),(46.6,4.5,2),46),put,(30,0,0),84,**k)
@shot(8,"গাছ বড় হলো, গোপন কথাটা ঢেকে গেল")
def a8(**k):
    s=base(rich=lambda x,z:np.where((np.abs(x)<13)&(z<-42),2,np.where((np.abs(x)<24)&(z<-28),1,0))); grass(s,8000,(-7,7,-64,-34),5,k=.55)
    def put(S): who(S,"winston70",replace(stick.walk(.30,P(prop="cane"),turn=.15),hr=(.34,-.32),mouth="smile"),(-.55,0,-59)); pup(S,(.75,0,-58.6),"stand",-1,True)
    return show(s,DAY,((.5,1.25,-66),(.05,2.9,-50),50),put,(0,0,-48),32,**k)
@shot(9,"তারপর এলো সেই বেলুন")
def a9(**k):
    s=base(rich=lambda x,z:np.where((z>44)&(np.abs(x)<10),2,np.where((z>18)&(np.abs(x)<26),1,0))); o=(1.5,18,24)
    def put(S): who(S,"andy",P(turn=-.3,mouth="grin",hl=(-.46,.24),nod=-.2),(o[0],o[1]+BF*.9+.1,o[2]),.9)
    return show(s,MORN,((-1.5,13.0,72),(1.0,19.0,20),52),put,(0,0,20),60,[bal(o,.2,.9),bal((-24,42,-90),1.,.9),bal((26,36,-150),2.,.9)],**k)
def heart_set(face=0.,**q):
    s=base(gold=True,**q); flowers(s,22000,(-32,32,-36,25),9,1.5,face=face); ring_of_stones(s); return s
@shot(10,"উপর থেকে: জঙ্গলের মাঝখানে বিশাল একটা হৃদয়!")
def a10(**k):
    s=heart_set(); seat(s,3.7)
    return show(s,replace(DAY,sun=(-.60,.55,-.36),fog_density=.0002),((-2,121,-58),(0,0,-1.0),45),None,(0,0,0),92,[bal((-17,70,-44),.3,.7)],**k)
@shot(11,"হলুদ ফুলে ভরা, ঠিক মাঝখানে একটা চেয়ার")
def a11(**k):
    s=heart_set(pi,rich=lambda x,z:np.where(np.hypot(x,z-2)<44,1,0)); seat(s,1.6)
    return show(s,replace(DAY,sun=(-.60,.55,-.36),fog_density=.0004),((-3.2,14.5,-19),(0,0,-3.0),50),None,(0,0,0),50,**k)
@shot(12,"হৃদয়ের মাথাটা তীরের মতো পাহাড়ের দিকে")
def a12(**k):
    s=heart_set(); seat(s,2.0); path_line(s,-37,-248,9,33)
    def put(S): S.puffs+=spray()+smoke_home()
    return show(s,replace(DAY,sun=(-.60,.55,.30),sun_color=(4.2,3.0,1.8)),((0,76,62),(0,8,-84),50),put,(0,0,0),92,**k)
@shot(13,"ঝর্ণার পাশে জ্যানেটের ছোটবেলার বাড়ি")
def a13(**k):
    s=base(rich=None); hx,hz=HOME; y=G(hx,hz); grass(s,14000,(hx-14,hx+18,hz+13.6,hz+34),3,k=.8)
    def put(S): S.puffs+=spray()+smoke_home()
    return show(s,replace(DAY,sun=(-.55,.50,.62),sun_color=(4.2,3.0,1.8)),((hx+1.0,y+9.5,hz+44),(hx+6.5,y+11.5,hz-14),58),put,(hx+14,y,hz),52,**k)
def posy(s,L):
    for i,(x,z,k,y,*h) in enumerate(L): tile(s,daffodil(2),np.array([[x,h[0] if h else 0.,z]]),np.array([[k]]),np.array([y]),np.array([(1,1,1)]))
@shot(14,"ড্যাফোডিলগুলো ফোটে প্রতি বসন্তে")
def a14(**k):
    s=base(gold=False,rich=lambda x,z:np.where((z<-14)&(np.abs(x)<30),1,0)); cx,cz=3.2,1.2; flowers(s,17000,(-24,24,-34,8),4,1.0,close=lambda x,z:np.hypot(x-cx,z-cz+1.2)<4.5,away=lambda x,z:np.hypot(x-cx,z-cz)<1.05); grass(s,9000,(-3,8,-8,3),6,k=.45); ring_of_stones(s); seat(s)
    posy(s,((cx+.10,cz-.92,1.45,-.10),(cx-.27,cz-1.02,1.30,.25),(cx+.36,cz-1.12,1.32,-.35),(cx-.05,cz-1.35,1.62,.05),(cx-.46,cz-1.35,1.52,.3),(cx+.20,cz-.74,1.02,.15),(cx-.14,cz-.78,1.05,-.2)))
    return show(s,replace(DAY,sun=(-.50,.60,.55),fog_density=.0008,sun_color=(3.9,2.9,1.8)),((cx,.62,cz),(cx-.12,.50,cz-1.3),50),None,(0,0,-3),14,lens=.45,**k)
SEAT=P(turn=.75,mouth="smile",y=-.24,lean=-.10,fl=(.30,0.),fr=(.40,0.),kl=-1.,kr=-1.,hl=(.30,-.36),hr=(.36,-.34),el=1.,er=1.,lids=.25,gaze=(.3,.2))
@shot(15,"চেয়ারে বসে সে পাহাড়টার দিকে তাকিয়ে থাকে")
def a15(**k):
    s=base("spring",leaf="summer",gold=False,rich=lambda x,z:np.where((z<-8)&(np.abs(x)<34),np.where((np.abs(x)<12)&(z<-24)&(z>-38),2,np.where((np.abs(x)<22)&(z>-46),1,0)),0)); flowers(s,17000,(-24,24,-36,9),4,1.05,close=lambda x,z:np.hypot(x,z-1)<5.0,away=lambda x,z:(np.hypot(x-.2,z-3)<1.9)); ring_of_stones(s); grass(s,5000,(-5,5,-9,4),6,k=.4)
    chair(s,(-.30,.02,-4),pi-1.25,"b9783c",1.12); straw(s,(.95,.10,-3.0),1.25,.12)
    def put(S): who(S,"winston70",SEAT,(-.10,0,-3.62)); pup(S,(1.05,0,-3.3),"sit",-1,True); S.puffs+=spray()+smoke_home()
    return show(s,replace(SUNSET,sun=(-.45,.40,.40),fog_density=.0006,sky_zenith=(.95,.66,.55),sky_horizon=(1.25,.88,.50)),((.55,1.95,3.2),(-.10,2.75,-12),50),put,(0,0,-10),44,**k)
@shot(17,"মাঝখানে ওক গাছ না, শুধু ড্যাফোডিল আর একটা চেয়ার")
def a17(**k):
    s=base("spring",g=.05,leaf="spring",k=1.0); flowers(s,17000,(-24,24,-36,9),4,1.0,close=lambda x,z:np.hypot(x,z)<5.5,away=lambda x,z:(np.hypot(x-.3,z-3.3)<2.0)|(np.hypot(x-.1,z+.7)<1.5)); grass(s,6000,(-6,6,-9,6),6,k=.45); ring_of_stones(s); chair(s,(.0,.02,-4),pi-.5,"c4823f",1.15)
    x,z=.42,-1.75; s.box((x,.20,z),(.80,.36,.50),"a5713c","wood",step=.2); s.box((x,.37,z),(.72,.04,.42),"5a3f28","dirt"); posy(s,[(x-.27+.135*(i%5),z-.10+.2*(i//5),1.15,.3*i-1.2,.20) for i in range(10)]); s.v[-1]=s.v[-1]
    def put(S): who(S,"winston",P(turn=.45,mouth="smile",lids=.3,hr=(.40,-.22),hl=(-.28,-.42),nod=-.3),(-.72,0,-3.65)); who(S,"tom",P(turn=-.4,mouth="grin",eyes="happy",prop="spade",hr=(.36,-.25)),(1.55,0,-4.3)); pup(S,(-.55,0,-2.1),"sit",1)
    return show(s,replace(MORN,sun=(-.50,.55,.50)),((.35,2.35,3.4),(.05,1.45,-9),50),put,(0,0,-8),40,**k)
@shot(18,"দূরের সেই পাহাড়")
def a18(**k):
    s=base(rich=None)
    grass(s,16000,(-8,40,-176,-134),3,where=lambda x,z:np.abs(x-water_x(z))>4.5,k=.9)
    def put(S): S.puffs+=spray()+smoke_home()
    return show(s,replace(DAY,sun=(-.55,.50,.60),fog_density=.0004,sun_color=(4.0,3.0,1.9)),((20,16,-128),(3,50,-330),58),put,(5,30,-280),130,**k)
@shot(16,"ছয় হাজার গাছ দিয়ে লেখা একটা চিঠি")
def a16(**k):
    s=heart_set(); seat(s,2.0)
    def put(S): S.puffs+=spray()+smoke_home(); sunball(S,(-150,215,-840),22)
    return show(s,replace(SUNSET,sun=(-.60,.42,-.10),sky_zenith=(.95,.66,.55),sky_horizon=(1.25,.88,.50),fog_density=.0003,exposure=1.05),((26,64,98),(4,20,-70),54),put,(0,0,0),92,[bal((-26,58,-30),.3,1.0)],**k)
if __name__=="__main__":
    ids=[int(x) for x in sys.argv[1].split(",")]; W=int(sys.argv[2]) if len(sys.argv)>2 else 360; sc=float(sys.argv[3]) if len(sys.argv)>3 else 1.5
    for i in ids: t=time.time(); im=SH[i][1](size=(W,W*16//9),scale=sc); im.save(f"s{i:02d}.png"); print(i,round(time.time()-t,1),flush=True)
