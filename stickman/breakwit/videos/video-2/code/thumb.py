"""Thumbnails of video 2 from the film's own sets and people. thumb.py PLATES OUTDIR [1 2 3]"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); PL,OUT=map(os.path.abspath,sys.argv[1:3]); os.chdir(HERE); sys.path[:0]=[HERE]
import numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont; from dataclasses import replace
from cast import make,Pose,POSES
W,H=1080,1920
def plate(fn,zoom=1.,cx=.5,cy=.5,flip=False,gain=1.,sat=1.15,blur=0):
    im=cv2.imread(f"{PL}/{fn}.png")[...,::-1].astype("f4")/255
    if flip: im=im[:,::-1]
    h,w=im.shape[:2]; ww=w/zoom; hh=ww*16/9; x=(w-ww)*cx; y=(h-hh)*cy
    M=np.float32([[W/ww,0,-x*W/ww],[0,W/ww,-y*W/ww]]); im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    if blur: im=cv2.GaussianBlur(im,(0,0),blur)
    g=im.mean(2,keepdims=True); return np.clip((g+(im-g)*sat)*gain,0,1)
def person(U,who,P,px,x,y,tint=(1,1,1),glow=.45,rot=0,anchor="head",over="",shadow=0):
    """draw with its head (or ground point) at x,y; px = pixels per drawing unit"""
    im,_,g,J=make(who,P,px,over,(-300,-680,600,760)); a=J["head"] if anchor=="head" else g
    M=cv2.getRotationMatrix2D((float(a[0]),float(a[1])),rot,1); M[:,2]+=(x-a[0],y-a[1]); im=im.copy(); im[...,:3]*=im[...,3:]
    if P.face=="shocked":                 # the outer shock lines must not bump out of the head's outline
        h=J["head"]; YY,XX=np.mgrid[:im.shape[0],:im.shape[1]]; k=np.clip(43*px-np.hypot(XX-h[0],YY-h[1]),0,1); im*=np.where(YY<h[1]-20*px,k,1)[...,None].astype("f4")
    o=cv2.warpAffine(im,M.astype("f4"),(W,H),flags=cv2.INTER_AREA); A=o[...,3:]
    if shadow: U*=1-.55*cv2.GaussianBlur(cv2.warpAffine(im[...,3],M+np.float32([[0,0,shadow],[0,0,shadow]]),(W,H)),(0,0),shadow)[...,None]
    if glow: h=cv2.GaussianBlur(A[...,0],(0,0),38)[...,None]; U+=h*glow*np.array((.55,.72,1.0))*(1-U)
    U[:]=U*(1-A)+o[...,:3]*np.array(tint); return {k:M@np.array((*v,1)) for k,v in J.items() if np.ndim(v)}
def grade(U,top=.55,bot=.5):
    y=np.linspace(0,1,H)[:,None,None]; U*=1-top*np.clip(1-y/.42,0,1)**1.2; U*=1-bot*np.clip((y-.70)/.30,0,1)
    x=np.linspace(-1,1,W)[None,:,None]; U*=1-.28*np.abs(x)**3; return U
def text(U,rows,y,gap=14,maxw=940,tilt=0,xs=(None,None)):
    """rows: [(words,colour,size or None)] each row fitted to maxw, heavy black outline"""
    im=Image.fromarray((U.clip(0,1)*255).astype("u1")).convert("RGBA"); L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    for (s,col,size),cx in zip(rows,xs):
        f=ImageFont.truetype("fonts/Anton-Regular.ttf",size or 400)
        if not size: f=ImageFont.truetype("fonts/Anton-Regular.ttf",int(400*maxw/f.getlength(s)))
        b=d.textbbox((0,0),s,font=f); w,h=b[2]-b[0],b[3]-b[1]; x=(cx or W/2)-w/2-b[0]
        d.text((x+5,y-b[1]+9),s,font=f,fill=(0,0,0,255),stroke_width=17,stroke_fill=(0,0,0,255)); d.text((x,y-b[1]),s,font=f,fill=col,stroke_width=12,stroke_fill=(10,10,14,255)); y+=h+gap+24
    if tilt: L=L.rotate(tilt,Image.BICUBIC,center=(W/2,y/2))
    im.alpha_composite(L); return np.asarray(im.convert("RGB")).astype("f4")/255
WHITE,RED=(255,255,255,255),(255,50,44,255)
WALK=dict(lf=(-.10,.09,-.26),rf=(.10,.04,.28),lk=(0,0,1),lw=(-.24,.93,.16),rw=(.24,.93,-.14),ground=False)
def one():   # she is alive, and he has seen her
    U=grade(plate("W_01",1.0,gain=1.0,blur=1.6),.5,.45)
    person(U,"wife",Pose(view=-34,face="calm",mouth="flat",**WALK),1.72,770,790,(1.06,1.06,1.06),.7)
    person(U,"sable",Pose(view=22,face="shocked",head=(6,-2,0),scarf=172),5.0,370,1120,(1.02,1.02,1.03),.35,rot=4,shadow=26)
    return text(U,[('HE "KILLED"',WHITE,None),("HER",RED,330)],215)
def one():   # she is alive, and he has seen her
    U=grade(plate("W_01",1.0,gain=1.12,sat=1.7,blur=1.6),.4,.4)
    person(U,"wife",Pose(view=-34,face="calm",mouth="flat",**WALK),1.95,790,850,(1.08,1.08,1.08),.75)
    person(U,"sable",Pose(view=0,face="shocked",head=(0,-2,0),scarf=172),4.7,335,1190,(1.02,1.02,1.03),.35,shadow=26)
    return text(U,[("HE “KILLED”",WHITE,None),("HER",RED,265)],150,xs=(None,790))
def two(t=30.0,w=2700,x=600,y=870):   # over the fence again: the film itself, close
    keep=sys.argv; sys.argv=["film.py",PL,str(w),"30"]; sys.path[:0]=[HERE+"/film"]; import film; sys.argv=keep
    U=film.frame(t,True)[y:y+H,x:x+W].astype("f4")/255; g=U.mean(2,keepdims=True); U=grade(np.clip((g+(U-g)*1.15)*1.22,0,1),.35,.4)
    return text(U,[("11 MINUTES",WHITE,None),("AFTER PRISON",RED,None)],170)
OFF=34      # the palm lies this far outside the wrist
def three():   # let me back in
    U=grade(plate("A_02",1.12,.5,.0,gain=1.2,blur=1.5),.35,.4)
    P=Pose(view=0,face="shocked",mouth="a",lw=(-.30,1.16,.40),rw=(.30,1.16,.40),le=(-1,-1,0),re=(1,-1,0),lh="grip",rh="grip",scarf=60)
    J=person(U,"sable",P,4.3,540,1110,(1.02,1.02,1.04),.5,shadow=24); top=U.copy(); xs=[J["lwr"][0]-OFF,J["rwr"][0]+OFF]; gap=(xs[1]-xs[0])/2
    X,Y=np.meshgrid(np.arange(W),np.arange(H)); R=29
    for x in (xs[0]-gap,xs[0],xs[1],xs[1]+gap):   # steel bars, lit from the left
        q=(X-x)/R; m=np.clip((1-np.abs(q))*R,0,1)[...,None]; o=np.clip((1.28-np.abs(q))*R,0,1)[...,None]; l=np.clip(.30+.55*np.exp(-((q+.35)/.28)**2)-.18*q,0,1)[...,None]*np.array((.62,.68,.80))
        U*=1-o*.93; U[:]=U*(1-m)+l*m
    hand=np.zeros((H,W),"f4")
    for k in("lwr","rwr"): cv2.circle(hand,(int(J[k][0]+(OFF if k=="rwr" else -OFF)),int(J[k][1]+42)),118,1,-1)
    lum=(top.max(2)>.0); hand=cv2.GaussianBlur(hand*lum,(0,0),1)[...,None]; HANDS=person_only("sable",P,4.3,540,1110,(1.02,1.02,1.04)); A=HANDS[...,3:]*hand
    U[:]=U*(1-A)+HANDS[...,:3]*hand
    return text(U,[("LET ME",WHITE,270),("BACK IN",RED,300)],150)
def person_only(who,P,px,x,y,tint):
    im,_,g,J=make(who,P,px,"",(-300,-680,600,760)); a=J["head"]; im=im.copy(); im[...,:3]*=im[...,3:]*np.array(tint); return cv2.warpAffine(im,np.float32([[1,0,x-a[0]],[0,1,y-a[1]]]),(W,H))
os.makedirs(OUT,exist_ok=True)
for n in (sys.argv[3:] or "123"): Image.fromarray((dict(zip("123",(one,two,three)))[n]().clip(0,1)*255+.5).astype("u1")).save(f"{OUT}/thumbnail-{n}.png")
