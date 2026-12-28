"""Sable put into the 3D plate, then the lens.  thumb3d_join.py A|B PLATE.png ASSETS_DIR OUT.png"""
import sys,os,json,numpy as np,cv2; from PIL import Image
K,PL,AS,OUT=sys.argv[1:5]; W,H=1080,1920
src=open(os.environ["SABLE"]+"/stickman/sable/brand.py",encoding="utf8").read().replace("from stickman.sable import art, banner as B",""); B={}; exec(src.split("def banner")[0],B)
U=cv2.imread(PL,-1)[...,2::-1].astype("f4")/65535; U=cv2.resize(U,(W,H),interpolation=cv2.INTER_CUBIC)
yy,xx=np.mgrid[:H,:W].astype("f4")
def load(n,head):
    """a person with the head's middle at this point -> premultiplied picture and the joints"""
    S=np.asarray(Image.open(f"{AS}/{n}.png"),"f4")/255; j=json.load(open(f"{AS}/{n}.json")); J={k:np.array(v) for k,v in j["J"].items()}; o=np.array(head)-J["head"]; S=S.copy(); S[...,:3]*=S[...,3:]
    return cv2.warpAffine(S,np.float32([[1,0,o[0]],[0,1,o[1]]]),(W,H),flags=cv2.INTER_LINEAR),{k:v+o for k,v in J.items()},j["px"]
soft=lambda m,s=1.2: cv2.GaussianBlur(m.astype("f4"),(0,0),s)[...,None]
if K=="A":   # she stands in the window, the bars before her
    w,_,_=load("wA",(735,455)); m=np.clip(np.minimum(np.minimum(xx-478,992-xx),np.minimum(yy-172,797-yy)),0,1)
    for r in(505,965): m=m*np.clip(np.abs(xx-r)-13,0,1)
    w=w*m[...,None]; U=U*(1-w[...,3:])+w[...,:3]*np.array((.84,.90,1.0))
else:        # she is in the steel of the blade
    BL=np.array([(985,320),(985,985),(978,1100),(955,1262),(880,1180),(785,1070),(690,945),(610,815),(570,700),(560,590),(560,320)],"i4"); m=np.zeros((H,W),"u1"); cv2.fillPoly(m,[BL],1); m=cv2.erode(m,np.ones((21,21),"u1"))
    red=(U[...,0]-U[...,1]>.10)&(U[...,0]>2.2*U[...,1]); m=soft(m*(1-cv2.dilate(red.astype("u1"),np.ones((3,3),"u1"))),1.5); w,_,_=load("wB",(772,610))
    st=.90+.10*np.sin((xx*.8+yy*.55)/70)[...,None]; U=U*(1-m*w[...,3:]*.93)+w[...,:3]*m*.93*st*np.array((.80,.90,1.02)); g=np.clip(1-np.abs((xx+yy*.55-1165)/38),0,1)[...,None]*.20+np.clip(1-np.abs((xx+yy*.55-1240)/12),0,1)[...,None]*.16; U=1-(1-U.clip(0,1))*(1-g*m)
q,J,px=load(K,(368,885) if K=="A" else (290,800)); h=J["head"]; q=q*np.where(yy<h[1],np.clip(42.6*px-np.hypot(xx-h[0],yy-h[1]),0,1),1)[...,None]; a=q[...,3:]     # no worry line past the head
top=1167 if K=="A" else 1238; keep=np.clip(top-yy+.5,0,1)
if K=="A": keep=np.maximum(keep,np.clip(yy-1718,0,1))
def big(m,least=0):
    """the largest piece of a mask, or every piece of at least this many pixels"""
    n,l,st,_=cv2.connectedComponentsWithStats(m.astype("u1")); 
    return (np.isin(l,1+np.flatnonzero(st[1:,4]>=least)) if least else l==1+np.argmax(st[1:,4])).astype("u1")
scarf=cv2.dilate(big(cv2.erode(((q[...,0]-q[...,1]>.25)&(a[...,0]>.5)).astype("u1"),np.ones((9,9),"u1")),1500),np.ones((37,37),"u1"))
for n in("lwr","rwr"):   # the fists come over the edge
    c=J[n]; ring=np.clip(27*px-np.hypot(xx-c[0],yy-c[1]-12*px),0,1)*(1-scarf); sol=(ring>0)&(a[...,0]>.4); keep=np.maximum(keep,ring*cv2.dilate(big(cv2.erode(sol.astype("u1"),np.ones((9,9),"u1"))),np.ones((13,13),"u1")))
a=a*keep[...,None]; q=np.dstack((q[...,:3]*keep[...,None],a[...,0]))
U=U*(1-.6*cv2.GaussianBlur(cv2.warpAffine(a[...,0],np.float32([[1,0,6],[0,1,22]]),(W,H)),(0,0),16)[...,None])     # his contact shadow
U=B["grade"](U.astype("f4"),bloom=.34,s=20,vig=.34,c=(.5,.45),grain=.006)
halo=cv2.GaussianBlur(a[...,0],(0,0),30)[...,None]*np.array((.35,.50,.80))*.35; U=1-(1-U)*(1-halo*(1-a))
U=U*(1-a)+q[...,:3]*1.04; im=Image.fromarray((U.clip(0,1)*255+.5).astype("u1")); im.save(OUT)
