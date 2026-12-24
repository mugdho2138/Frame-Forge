"""Small, quick film to judge how people move: python move_test.py out.mp4"""
import sys, subprocess, cast
from stickman.cinema.rig import *; from stickman.cinema import plates as V, motion as M
from sheets import over, text, GOLD, CREAM, NIGHT, DAWN, STOVE, TORCHL
W,H,FPS=1280,720,30; PX=780; PPM=PX/TALL; FOOT_Y=668; HOR=372
F=lambda **k:Pose(**k)
SCENES=[("sajib","walk",dict(view=24),20,150,F(brow=.1,mouth="flat",lids=.17,prop="torch"),-8,"সজীব: স্বাভাবিক হাঁটা"),("sajib","walk_scared",dict(view=30),0,140,F(brow=.9,lift=.4,eyes="wide",mouth="flat",prop="torch"),-12,"সজীব: ভয়ে ভয়ে"),
 ("sajib","run",dict(view=18),0,106,F(brow=.7,lift=.4,eyes="wide",mouth="teeth"),None,"দৌড়ে এসে থমকে যাওয়া"),("baba","tired",dict(view=26,upright=.35),70,215,F(brow=.7,lids=.32,mouth="flat"),None,"বাবা: ক্লান্ত পায়ে"),
 ("dadi","old",dict(view=30,upright=.62),60,170,F(lids=.25,mouth="smile"),None,"দাদি: বয়সের ভারে"),("kid","happy",dict(view=28,upright=.5),0,96,F(eyes="happy",mouth="grin"),None,"ছোট সজীব: খুশিতে"),("sajib_dawn","cold",dict(view=62),20,110,F(brow=.9,mouth="sad",lids=.25),None,"শীতে কাঁপা")]
def blink(f,i): return replace(f,lids=1.0) if f.eyes=="dot" and i%97 in(40,41,42,43) else f
def main(out,scenes=SCENES):
    tex=V.soil(1800,3,[]); G=V.Ground(W,H,PPM,FOOT_Y,HOR,tex); e=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
    fog=[cv2.resize(V.noise(90,320,s,2.8,.3),(W*2,H),interpolation=cv2.INTER_CUBIC) for s in(5,6)]; last=[]
    for who,name,kw,a,b,face,am,label in scenes:
        S,x=M.play(name,**kw); z=PEOPLE[who].look.size; b=min(b,len(S)); c=M.smooth(x*z,14); L=NIGHT if who in("sajib","baba") else STUDIO if who!="sajib_dawn" else DAWN; L=replace(L,amb=tuple(q*1.45 for q in L.amb)); lab=np.zeros((90,700,3),np.float32); text(lab,label,10,20,34,CREAM)
        for i in range(a,b):
            im=G.frame(c[i])*255; s=S[i]; s=M.aim(s,am) if am is not None else s; X=W/2+(x[i]*z-c[i])*PPM
            pic=draw_skel(who,s,blink(face,i),PX,L); q=np.zeros((H,W),np.float32)
            for f in(s.ankf,s.ankn): h_=max(0,f[1]-.051); cv2.ellipse(q,(int(X+(f[0]+.03*np.sign(s.turn))*z*PPM),FOOT_Y+3),(int(30*z+h_*70),int(6*z+h_*16)),0,0,360,.62*max(.25,1-h_*3),-1,cv2.LINE_AA)
            im*=(1-cv2.GaussianBlur(q,(0,0),5))[...,None]; h,w=pic.shape[:2]; over(im,pic,int(round(X-w/2)),int(FOOT_Y-(PX-FOOT*PPM)))
            for j,n in enumerate(fog): o=int((c[i]*PPM*(.5+.5*j)+i*(1+j))%W); al=np.clip(.35+n[:,o:o+W]*.25,0,1)*(.16+.10*j)*np.clip((np.arange(H)[:,None]-200)/300,0,1); im=im*(1-al[...,None])+np.array((158,176,199),np.float32)*al[...,None]
            m=lab.max(-1,keepdims=True)/255; r_=im[20:110,20:720]; im[20:110,20:720]=np.where(m>.02,r_*(1-m)+lab,r_); im=im.clip(0,255).astype("u1"); last.append(im) if i in(a+20,(a+b)//2) else 0; e.stdin.write(im.tobytes())
    e.stdin.close(); e.wait(); return last
def part(a): return main(f"/tmp/part{a}.mp4",SCENES[a:a+1])
if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(2) as e: K=sum(e.map(part,range(len(SCENES))),[])
    open("/tmp/parts.txt","w").write("".join(f"file '/tmp/part{i}.mp4'\n" for i in range(len(SCENES)))); subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i","/tmp/parts.txt","-c","copy","-movflags","+faststart",sys.argv[1]],check=True)
    cv2.imwrite("/tmp/k.jpg",np.vstack([np.hstack([cv2.resize(k,(640,360)) for k in K[i:i+4]]+[np.zeros((360,640,3),"u1")]*(4-len(K[i:i+4]))) for i in range(0,len(K),4)])[...,::-1])
