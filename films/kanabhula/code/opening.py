"""The first minute of the final script as pictures: python opening.py [1 2 ...] [--small]
Night at the boat, the title, and six months earlier the game with the red gamcha. Everybody who stands is built upright
(body.py); every face looks where it can be seen, nobody turns the back of the head."""
import sys, time, cast; from cast import _P; from places import *
from shots import puff, KEEP, place, y_, GY
from stickman.cinema import body as B; from stickman.cinema.plates import noise
OP=_P(__file__).resolve().parents[1]/"images"/"opening"; OP.mkdir(parents=True,exist_ok=True); P_=lambda **k:Pose(**k); Q=1.0
SEEN=[]   # everybody in the picture, for opening_check.py
def person(name,S,look,at,px,light,glow=1.0): SEEN.append((name,S,at)); return Sheet(draw_skel(name,S,look,px,light),at,TALL,FOOT,glow)
def stand(name,at,eye,face,look,light,hands=(None,None),head=0,px=2000,glow=1.0,t=.3,near=None,far=None,**k):
    """Upright on one spot. face: degrees from the picture's right, 90 is towards the camera. near, far: a hand at a place on the picture."""
    d=np.array([eye[0]-at[0],0,eye[2]-at[2]]); d/=np.linalg.norm(d); r=np.array([d[2],0,-d[0]]); w=np.degrees(np.arctan2(d[2],d[0]))-90
    S,_,_=B.body(t,r,d,face=face+w,head=head,hands=hands,life=.4,**k); return person(name,M.reach(S,near,far),look,at,px,light,glow)
def go(name,clip,i,at,look,light,px=2000,glow=1.0,near=None,far=None,up=.6,lift=0,**k):
    S,_=M.play(clip,upright=up,**k); return person(name,M.reach(B.plumb(S,.6)[i],near,far),look,(at[0],at[1]+lift,at[2]),px,light,glow)
# ---- the night at the boat ------------------------------------------------------------------------------------------
AT=(.62,1.42); BOAT=(.35,-.06,.42,.10)
def nightbeel():
    p=beel(Q,BOAT,(-.13,.20),((AT[0],AT[1],.50),(AT[0]+.75,AT[1]+.42,.26))); g=beel.ground; y=float(g(np.array(AT[0]),np.array(AT[1]))); T=(AT[0]+.80,float(g(np.array(AT[0]+.80),np.array(AT[1]+.40)))+.045,AT[1]+.40)
    s=Soup(); d=np.array([-.90,.10,-.34]); d/=np.linalg.norm(d); c=np.array(T); s.tube([c-d*.13,c+d*.05],.024,hexc("b9c1c8"),TIN,20); s.tube([c+d*.05,c+d*.10],.036,hexc("cdd4d9"),TIN,20); s.tube([c+d*.10,c+d*.104],.033,(5.0,3.7,1.7),GLOW,20,cap=True)
    nightbeel.y,nightbeel.T,nightbeel.d=y,T,d
    L=[Lamp("sun",(-.55,.62,-.62),(0,0,-3),(.13,.185,.31),size=22,haze=.55,blur=2.2),Lamp("spot",tuple(c+d*.12),tuple(c+d*3+[0,.95,0]),(5.2,3.9,2.1),cone=34,soft=1.0,haze=.16,blur=2.5,reach=16),Lamp("spot",tuple(c+d*.12+[0,.05,0]),tuple(c+d*1.2+[0,-.2,0]),(1.0,.74,.42),cone=62,soft=1.0,haze=.10,blur=3,reach=7)]
    return replace(p,meshes=p.meshes+[s.done()],lamps=L,sheets=[],sky=dark_sky((.030,.044,.072)),sky_gain=.95,sky_turn=0,ambient=1.0,fog=.105,fog_top=2.3,fog_color=(.42,.58,.86),fog_sky=.016,wet=.7,exposure=2.35,grade=dict(NIGHTFILM))
NB=lambda:place("night",nightbeel)
LOW=Light(key=(.75,-.42,.55),key_c=(1.12,.86,.54),amb=(.17,.215,.32),rim=(-.85,.45),rim_c=(.46,.62,1.0),rim_k=1.1)
def huddled(p,look,px,glow=.92,hands=1.0): return Sheet(huddle("sajib",look,px,LOW,hands),(AT[0],nightbeel.y-.012,AT[1]),TALL,FOOT,glow)
def o1():
    p=NB(); h=huddled(p,P_(turn=.12,eyes="wide",brow=.95,lift=.4,mouth="flat",gaze=(.0,.0)),2600); y=nightbeel.y
    return replace(p,sheets=[h,puff((AT[0]+.30,y+.70,AT[1]+.10),.24,.24)],eye=(AT[0]+.62,y+.92,AT[1]+2.75),at=(AT[0]+.10,y+.66,AT[1]-.2),fov=36,focus=2.7)
def o2():
    p=NB(); y=nightbeel.y; h=huddled(p,P_(turn=-.10,eyes="wide",brow=.95,lift=.4,mouth="flat",gaze=(-.5,.2)),1500)
    return replace(p,sheets=[h],eye=(AT[0]-2.0,y+1.75,AT[1]+5.0),at=(AT[0]-.55,y+.95,AT[1]-1.6),fov=43,focus=5.6,fog=.075)
def o3():
    p=NB(); y=nightbeel.y; h=huddled(p,P_(turn=.05,eyes="wide",brow=1.0,lift=.15,lids=.10,mouth="o"),3400)
    return replace(p,sheets=[h,puff((AT[0]+.24,y+.70,AT[1]+.10),.26,.26,3)],eye=(AT[0]+.10,y+.98,AT[1]+1.85),at=(AT[0]+.04,y+.84,AT[1]-.2),fov=37,focus=1.85)
def o4(g=-1.0,t=-.14,m="flat",sd=1):
    """He follows something with his eyes; the empty side of the picture is where it walks."""
    p=NB(); y=nightbeel.y; h=huddled(p,P_(turn=t,eyes="wide",brow=1.0,lift=.45,mouth=m,gaze=(g,.05)),4200)
    return replace(p,sheets=[h],eye=(AT[0]-.30*sd,y+1.00,AT[1]+1.55),at=(AT[0]-.27*sd,y+.915,AT[1]-.2),fov=35,focus=1.5)
def o5(): return o4(1.0,.14,"flat",-1)
def o6():
    p=NB(); y=nightbeel.y; h=huddled(p,P_(turn=.10,eyes="shut",brow=1.0,mouth="flat",nod=-.35),1500)
    return replace(p,sheets=[h],eye=(AT[0]+1.7,y+1.35,AT[1]+5.1),at=(AT[0]-.1,y+.85,AT[1]-1.2),fov=38,focus=5.3,fog=.30,fog_top=3.2,fog_sky=.030)
# ---- the title ------------------------------------------------------------------------------------------------------
FONT=_P(__file__).resolve().parents[3]/"stickman"/"fonts-title"/"NotoSerifBengali-Black.ttf"
def letters(text,W,H,size,seed=4):
    """Bone-white letters with torn, wet edges; the lower part melts into the fog. Returns premultiplied RGBA, 0 to 1."""
    from PIL import Image, ImageDraw, ImageFont
    f=ImageFont.truetype(str(FONT),size,layout_engine=ImageFont.Layout.RAQM); im=Image.new("L",(W,H),0); d=ImageDraw.Draw(im); b=d.textbbox((0,0),text,font=f); x0,y0=(W-(b[2]-b[0]))//2-b[0],(H-(b[3]-b[1]))//2-b[1]; d.text((x0,y0),text,font=f,fill=255); m=np.asarray(im).astype("f4")/255; top,bot=y0+b[1],y0+b[3]
    r=np.random.default_rng(seed); z=lambda s,b_,k=1.0:(lambda q:(q-q.mean())/q.std())(cv2.resize(noise(H//s,W//s,seed+int(b_*10),b_,k),(W,H),interpolation=cv2.INTER_CUBIC))
    # drips: thin runs that hang from the lower edges
    e=(m>.5).astype("u1"); q=size/400
    for _ in range(4000):
        if r.random()<.0: break
    lo=np.argwhere((e[:-1]>0)&(e[1:]==0)); r.shuffle(lo); used=[]
    for y,x in lo:
        if len(used)>=34: break
        if any(abs(x-u)<17*q for u in used): continue
        used.append(x); l=r.uniform(22,120)*q*(1.25 if r.random()<.25 else .7); w=r.uniform(3.2,7.5)*q; n=int(l); 
        for i in range(n): t=i/n; cv2.circle(m,(int(x+2.2*q*sin(i*.045/q+x)),int(y-6*q+i)),max(1,int(w*(1-t)**.55*(1.0)+.8)),1.0,-1,cv2.LINE_AA)
        cv2.circle(m,(int(x+2.2*q*sin(n*.045/q+x)),int(y-6*q+n)),max(2,int(w*.62)),1.0,-1,cv2.LINE_AA)
    # torn edges: the outline is pushed about, then bitten
    gy,gx=np.mgrid[0:H,0:W].astype("f4"); a=5.2*q; m=cv2.remap(m,gx+z(3,2.0).astype("f4")*a,gy+z(3,2.1).astype("f4")*a*.8,cv2.INTER_LINEAR); s=cv2.GaussianBlur(m,(0,0),3.4*q)
    m=np.clip((s+z(2,1.5)*.150-.50)*9,0,1); sc=z(2,1.6); m*=1-np.clip((sc-1.75)*2.2,0,1)*.80; cr_=np.abs(z(4,2.3)); m*=np.clip((cr_-.012)*46,.18,1)
    v=np.clip((gy-top)/(bot-top),0,1.6); fade=1-np.clip((v-.58+z(4,2.6)*.10)/.62,0,1)**1.25*.86; m*=fade; m*=(gy>top-12*q)&(gx>x0+b[0]-14*q)&(gx<x0+b[2]+14*q)
    dd=cv2.distanceTransform((s>.5).astype("u1"),cv2.DIST_L2,5)/(18*q); hh=np.minimum(dd,1)**.6; ly=cv2.Sobel(cv2.GaussianBlur(hh.astype("f4"),(0,0),2.4*q),cv2.CV_32F,0,1)*2.6*q; lx=cv2.Sobel(cv2.GaussianBlur(hh.astype("f4"),(0,0),2.4*q),cv2.CV_32F,1,0)*2.6*q; li=np.clip(.80+.26*(ly+.6*lx)+.07*z(3,1.9)-.16*np.clip(v,0,1),.25,1.12)
    c=np.array([.95,.92,.84])*li[...,None]; return np.dstack([np.clip(c,0,1)*m[...,None],m])
def o7(W=1920,H=1080,film=None):
    p=NB(); y=nightbeel.y; return replace(p,sheets=[],lamps=[replace(p.lamps[0],color=(.15,.215,.36))],eye=(AT[0]+.2,y+2.3,AT[1]+6.2),at=(AT[0]-.4,y+2.2,AT[1]-6),fov=40,focus=9,fog=.20,fog_top=5.5,fog_sky=.040)
def title(im):
    H,W=im.shape[:2]; k=3 if W<1000 else 2; L=letters("কানাভুলা",W*k,H*k,int(H*k*.42)); L=cv2.resize(L.astype("f4"),(W,H),interpolation=cv2.INTER_AREA); L=np.roll(L,-int(H*.02),0); a=im.astype("f4")/255
    n=noise(H,W,9,2.7); n=(n-n.mean())/n.std(); y,x=np.mgrid[-1:1:H*1j,-1:1:W*1j]; a=a*(1+.16*n[...,None])*(1-.34*np.clip(x*x*.8+y*y*1.1,0,1.5))[...,None]; g=cv2.GaussianBlur(L[...,3],(0,0),H*.055)+.6*cv2.GaussianBlur(L[...,3],(0,0),H*.02); a=a*(1-.30*np.clip(cv2.GaussianBlur(L[...,3],(0,0),H*.012),0,1)[...,None])+g[...,None]*np.array([.075,.11,.17]); a=a*(1-L[...,3:4])+L[...,:3]
    f=np.clip(.10+.34*(n+.25)*np.clip((y+.18)*1.5,0,1),0,.55)[...,None]; a=a*(1-f)+np.array([.11,.155,.235])*f; a+=np.random.default_rng(1).normal(0,.007,(H,W,1)); return (np.clip(a,0,1)*255).astype("u1")
# ---- six months earlier: the last dry afternoon, low sun -----------------------------------------------------------
def gold_sky(sun=(-.62,.30,.40)):
    h,w=256,512; th=(np.arange(h)+.5)/h*pi; ph=((np.arange(w)+.5)/w-.5)*2*pi; y=np.cos(th)[:,None]*np.ones(w); x=np.sin(th)[:,None]*np.sin(ph); z=-np.sin(th)[:,None]*np.cos(ph); u=np.clip(y,0,1)[...,None]; s=np.array(sun)/np.linalg.norm(sun); d=x*s[0]+y*s[1]+z*s[2]
    c=np.array([1.02,.80,.52])*(1-u)**5+np.array([.30,.54,.86])*(1-(1-u)**5); n=noise(h,w,12,2.5,2.2); n=(n-n.mean())/n.std(); n2=np.roll(n,w//2,1); a=np.abs(np.linspace(-1,1,w)); n=n*(1-a**4)+n2*a**4; k=np.clip((n-.15)*.75,0,1)[...,None]*np.clip(y*5,0,1)[...,None]*np.clip(1.25-y,0,1)[...,None]; c=c*(1-k*.75)+np.array([1.15,.95,.74])*k*.75
    c=np.where(y[...,None]<0,np.array([.44,.36,.24]),c); return (c+np.array([1.0,.72,.40])*(np.exp((d-1)*7)*.55)[...,None]).astype("f4")
DAY=dict(shadow=(.002,.002,.010),light=(.016,.006,-.014),sat=1.10,contrast=1.10,bloom=.34,edge=.22,grain=.003)
SUN=Light(key=(-.62,.52,.58),key_c=(1.06,.86,.60),amb=(.50,.50,.52),rim=(-.75,.55),rim_c=(1.0,.80,.48),rim_k=.80)
def golden(p,sun=(-.62,.36,.52),k=3.1,**kw): return replace(p,**{**dict(lamps=[Lamp("sun",sun,(0,0,0),(k,k*.72,k*.42),size=19,haze=.10,blur=1.5)],sheets=[],sky=gold_sky(),sky_gain=.92,sky_turn=0,ambient=.62,fog=.010,fog_top=4.5,fog_color=(.95,.78,.55),fog_sky=.55,wet=.12,exposure=.86,grade=dict(DAY)),**kw})
GF=lambda:place("gfield",lambda:golden(field(Q,False)))
def f_(x,z): return (x,y_(field.ground,x,z),z)
L0=dict(px=2600)
def o8():
    """One friend stands behind and ties the knot, as it is really done. All on the same flat ground, all of one height."""
    p=GF(); a=f_(1.15,-1.0); e=(1.42,a[1]+1.46,1.62); s=stand("sajib_untie",a,e,112,P_(lids=.05,mouth="grin",brow=.35,lift=.35,gaze=(-.1,0)),SUN,px=3200); q=f_(2.03,-1.14); r=f_(.36,-1.20)
    m=stand("milon",q,e,150,P_(mouth="grin",brow=.2,gaze=(-.6,.05)),SUN,px=3100,near=(-.555,1.33,125),far=(-.54,1.45,140)); k=stand("rafiq",r,e,46,P_(mouth="grin",eyes="happy"),SUN,px=3100,near=(.25,1.00,40),far=(.30,.98,60))
    return replace(p,sheets=[k,s,m],eye=e,at=(1.22,a[1]+1.20,-1.0),fov=44,focus=2.65)
def o9():
    """Four young men of one age in a half circle; heads on one line."""
    p=GF(); e=(1.62,1.44,3.05); s=stand("sajib_blind",f_(1.30,-1.32),e,64,P_(mouth="grin"),SUN,hands=((.13,1.00,.03),None),**L0)
    return replace(p,sheets=[stand("rafiq",f_(.42,-1.50),e,40,P_(mouth="grin",brow=.2),SUN,far=(.45,1.12,40),**L0),stand("tota",f_(2.24,-1.52),e,142,P_(mouth="shout",eyes="happy"),SUN,far=(-.46,1.46,115),**L0),stand("milon",f_(3.05,-1.36),e,146,P_(mouth="grin",brow=.3),SUN,near=(-.40,1.02,150),**L0),s],eye=e,at=(1.66,1.05,-1.4),fov=42,focus=4.4)
def o10():
    """He clears the ail without seeing it; the others run after him."""
    p=GF(); e=(-.95,.86,3.0); s=go("sajib_blind","run_fast",20,(-.22,GY-.02,-1.3),P_(mouth="grin"),SUN,view=18,px=2600,lift=.07,near=(.46,1.14,10),far=(-.42,1.06,175)); r=go("rafiq","run_fast",8,f_(-1.42,-1.62),P_(mouth="shout",brow=.3),SUN,view=22,px=2400,far=(.45,1.30,60)); t=go("tota","run_fast",20,f_(-2.36,-1.78),P_(mouth="grin",eyes="happy"),SUN,view=22,px=2400)
    return replace(p,sheets=[t,r,s],eye=e,at=(-1.02,1.10,-1.5),fov=45,focus=4.35)
def o11():
    p=GF(); e=(1.62,1.46,.55); r=stand("rafiq",f_(1.92,-1.75),e,52,P_(mouth="shout",brow=-.12,lids=.24,lift=.15),SUN,px=3200,near=(.40,1.06,55),far=(-.12,.70,-80)); t=stand("tota",f_(1.02,-1.95),e,40,P_(mouth="grin",eyes="happy"),SUN,px=3000,near=(.14,.86,20))
    return replace(p,sheets=[t,r],eye=e,at=(1.56,1.18,-1.8),fov=44,focus=2.35)
def o12():
    p=GF(); e=(.95,1.52,1.30); a=f_(.95,-1.3); s=go("sajib_blind","run_fast",20,a,P_(mouth="grin",nod=.2),SUN,view=30,px=3300,near=(.46,1.02,15),far=(.40,.90,5))
    return replace(p,sheets=[s],eye=e,at=(1.12,a[1]+1.16,-1.3),fov=43,focus=2.6)
def goldbeel():
    p=beel(Q,(-3.4,-.20,-3.6,.42),(0,.02),()); return golden(p,(-.70,.30,.40),3.0,water=0.0,wet=.35,ambient=.60,fog=.009,exposure=.86)
GB=lambda:place("gbeel",goldbeel)
g2=lambda x,z:(x,float(beel.ground(np.array(x),np.array(z))),z)
def o13():
    p=GB(); a=g2(.60,1.20); e=(1.55,1.50,4.9); s=stand("sajib_blind",a,e,146,P_(mouth="flat"),SUN,near=(-.52,1.00,172),far=(-.46,.80,180),px=2300)
    return replace(p,sheets=[s],eye=e,at=(-.10,.94,.0),fov=40,focus=3.9)
def o14():
    p=GB(); a=g2(.78,1.10); e=(1.20,1.62,3.15); s=stand("sajib_blind",a,e,40,P_(mouth="smile"),SUN,head=6,px=3200,nod=.12)
    return replace(p,sheets=[s],eye=e,at=(1.12,1.36,.6),fov=39,focus=2.1)
def o15():
    def f(): p=yard(Q,True); return golden(p,(-.40,.42,.80),2.9,ambient=.70,fog=.012,wet=.1,exposure=.95)
    p=place("gyard",f); e=(1.25,1.45,3.15); s=stand("sajib_untie",(.86,.0,.72),e,40,P_(mouth="smile",brow=.35,lids=.05,gaze=(.5,0)),SUN,px=2700,near=(-.40,1.36,62)); b=stand("baba_blue",(2.36,.34,-1.40),e,122,P_(mouth="smile",brow=.15,lids=.20,gaze=(-.4,-.2)),SUN,px=2300,glow=.96,near=(-.385,1.06,95))
    return replace(p,sheets=[b,s],eye=e,at=(1.62,1.30,-.6),fov=44,focus=3.2)
SHOTS=[o1,o2,o3,o4,o5,o6,o7,o8,o9,o10,o11,o12,o13,o14,o15]
if __name__=="__main__":
    small="--small" in sys.argv; want=[int(a) for a in sys.argv[1:] if a.isdigit()] or range(1,16); f=Film(640,360,1.5) if small else Film(1920,1080,1.6); last=None; Q=.6 if small else 1.1
    for i in want:
        t=time.time(); SEEN.clear(); p=SHOTS[i-1](); k=next(iter(KEEP))
        if k!=last: f.kept.clear(); last=k
        im=f.shot(p)
        if i==7: im=title(im)
        print(i,round(time.time()-t,1),flush=True); cv2.imwrite(f"/tmp/o{i}.png" if small else str(OP/f"{i:02d}.jpg"),im[...,::-1],[] if small else [cv2.IMWRITE_JPEG_QUALITY,94])
