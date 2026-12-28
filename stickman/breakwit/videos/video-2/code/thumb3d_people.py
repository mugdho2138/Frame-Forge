"""Pictures for the 3D thumbnails: the night sky and Sable, lit like the banner.  thumb3d_people.py ASSETS_DIR A|B|sky"""
import sys,os,re; HERE=os.path.dirname(os.path.abspath(__file__)); OUT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else ""; sys.path[:0]=[HERE]
import numpy as np,json,cv2
from cast import make,Pose,sable,art,UNITS,solve
import cast
BOXES={k:(-200,-620,400,700) for k in("A","B")}
POSE=dict(
 A=(Pose(view=0,ground=False,lean=(2,0),head=(3,2,3),face="shocked",scarf=176,lw=(-.19,1.335,.34),rw=(.19,1.335,.34),le=(-1,.8,-.2),re=(1,.8,-.2),lh="fist",rh="fist"),4.0),
 B=(Pose(view=14,ground=False,lean=(4,0),head=(4,-4,5),face="shocked",mouth="a",scarf=176,lw=(-.25,1.225,.34),rw=(.20,1.225,.34),le=(-1,.75,-.2),re=(1,.5,-.2),lh="fist",rh="fist"),3.7))
WIFE=dict(A=(Pose(view=-8,face="devious",mouth="smile"),3.3),B=(Pose(view=-14,face="devious",mouth="smile"),4.3))
def wife(k):
    P,px=WIFE[k]; x,y,w,h=-200,-640,400,700; s,J=cast.figure("wife",P); s=re.sub(r'stroke-width="([\d.]+)"',lambda g:f'stroke-width="{float(g[1])*.85:.2f}"',s)
    ch=sable.raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*px:.0f}" height="{h*px:.0f}" viewBox="{x} {y} {w} {h}">{s}</svg>').copy(); a=cast.shade(ch,1.15)
    a[...,:3]=np.clip(a[...,:3]+np.clip(art.light(ch,rim_k=1.2)-art.light(ch,rim_k=0),0,1)[...,:3],0,1); return a.astype("f4"),px,{j:((v[0]-x)*px,(v[1]-y)*px) for j,v in J.items() if np.ndim(v)}
def clean(ch,px):
    """ink specks where outlines meet inside the hips are painted out"""
    ink=((ch[...,:3].max(-1)<.5)&(ch[...,3]>.5)).astype("u1"); n,lab,st,_=cv2.connectedComponentsWithStats(ink)
    for c in range(1,n):
        if st[c,4]<40*px*px and max(st[c,2],st[c,3])<9*px and st[c,1]>ch.shape[0]*.5: ch[cv2.dilate((lab==c).astype("u1"),np.ones((7,7),"u1"))>0,:3]=(.922,.890,.839)
    return ch
def calm(ch,px,J,s):
    """the small steps where arm pieces meet are rounded away; face, scarf, hands and seams stay"""
    yy,xx=np.mgrid[:ch.shape[0],:ch.shape[1]].astype("f4"); out=art.calm_edges(ch,3.2*px); red=((ch[...,0]-ch[...,1]>.2)&(ch[...,3]>.5)).astype("f4"); q=int(9*px)|1
    keep=cv2.dilate(red,np.ones((q,q),"u1"))
    for n,r in(("head",50),("lwr",30),("rwr",30)): c=J[n]; keep=np.maximum(keep,(np.hypot(xx-c[0],yy-c[1]-(0 if n=="head" else 10*px))<r*px).astype("f4"))
    keep[int(J["hips"][1]-25*px):]=1; k=cv2.GaussianBlur(keep,(0,0),1.6*px)[...,None]; k=np.maximum(k,keep[...,None]); return (ch*k+out*(1-k)).astype("f4")
def lit(k,thin=.80):
    P,px=POSE[k]; s,J=cast.sable_svg(P); s=re.sub(r'stroke-width="([\d.]+)"',lambda g:f'stroke-width="{float(g[1])*thin:.2f}"',s)
    x,y,w,h=BOXES[k]; ch=sable.raster(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*px:.0f}" height="{h*px:.0f}" viewBox="{x} {y} {w} {h}">{s}</svg>').copy(); ch=clean(ch,px); ch=calm(ch,px,{j:((v[0]-x)*px,(v[1]-y)*px) for j,v in J.items()},s)
    a=art.light(ch,rim_k=1.0); n=art.light(ch,rim_k=0); r=art.light(ch,rim=(1.0,.10,.06),rim_dir=(-.75,.62),rim_k=1.15)
    a[...,:3]=np.clip(a[...,:3]+np.clip(r-n,0,1)[...,:3],0,1); return a.astype("f4"),px,{j:((v[0]-x)*px,(v[1]-y)*px) for j,v in J.items()}
if __name__=="__main__":
    src=open(os.environ["SABLE"]+"/stickman/sable/brand.py",encoding="utf8").read().replace("art, banner as B","art"); brand=type(sys)("brand"); exec(src.split("def assets")[0],brand.__dict__)   # sky and save only
    os.makedirs(OUT,exist_ok=True)
    for k in sys.argv[2:]:
        if k=="sky": brand.save(OUT+"/sky.png",brand.sky(1600,(.5,.42),.150,9,(.80,.89,1.0))); continue
        im,px,J=lit(k); x,y,w,h=BOXES[k]; brand.save(f"{OUT}/{k}.png",im); json.dump(dict(px=px,J=J,w=im.shape[1],h=im.shape[0],o=(-x*px,-y*px)),open(f"{OUT}/{k}.json","w"))
        im,px,J=wife(k); brand.save(f"{OUT}/w{k}.png",im); json.dump(dict(px=px,J=J),open(f"{OUT}/w{k}.json","w"))
