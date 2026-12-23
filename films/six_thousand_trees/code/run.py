"""python3 run.py WxH fps dir : renders every part in pieces, two workers, then joins them into one take."""
import sys,subprocess,os,time,math; from pathlib import Path
import numpy as np,cv2
import film as M
W,H=map(int,sys.argv[1].split("x")); fps=int(sys.argv[2]); D=Path(sys.argv[3]); D.mkdir(exist_ok=True); N=round(M.SECONDS*fps); size=max(60,int(13*fps)) 
jobs=[]; span={}
for p in "gkxyjedfabc":
    a,b,_=M.PARTS[p]; i0,i1=math.ceil(a*fps),min(N,math.floor(b*fps)+1); k=max(1,round((i1-i0)/size)); c=[i0+(i1-i0)*j//k for j in range(k+1)]; span[p]=[(x,y) for x,y in zip(c,c[1:])]; jobs+=[(p,x,y) for x,y in span[p]]
span["a"]=[(0,327),(327,478),(478,566),(566,655)]; jobs=[j for j in jobs if j[0]!="a"]+[("a",x,y) for x,y in span["a"]]
name=lambda p,x,y:D/f"{p}{x:05d}-{y:05d}.mkv"
jobs=[j for j in jobs if not name(*j).exists()]; q=[]; env=dict(os.environ,LP_NUM_THREADS="1",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1"); t0=time.time()
while jobs or q:
    while jobs and len(q)<2: j=jobs.pop(0); q.append((j,subprocess.Popen([sys.executable,"cut.py","piece",j[0],str(j[1]),str(j[2]),str(W),str(H),str(fps),str(name(*j))],env=env)))
    time.sleep(1)
    for j,p in q[:]:
        if p.poll() is not None:
            q.remove((j,p)); print(j,"ok" if p.returncode==0 else "FAILED",round(time.time()-t0),flush=True)
            if p.returncode: jobs.append(j); j in jobs[:-1] and sys.exit("twice")
# ---- one take
class Read:
    def __init__(s,p): s.f=iter(()); s.L=list(span[p]); s.p=p; s.cap=None
    def at(s,i):
        while s.cap is None or i>=s.e:
            x,y=s.L.pop(0); s.cap=cv2.VideoCapture(str(name(s.p,x,y))); s.i,s.e=x,y
        while s.i<=i: ok,im=s.cap.read(); assert ok,(s.p,i); s.i+=1
        return im
def noise():
    r=np.random.default_rng(4); out=np.zeros((1024,512),"f4")
    for k,a in((4,1.),(8,.55),(16,.3),(32,.17),(64,.09),(128,.05)):
        g=r.random((k*2,k)).astype("f4"); g=np.pad(g,((2,2),(2,2)),"wrap"); g=cv2.resize(g,None,fx=512//k,fy=512//k,interpolation=cv2.INTER_CUBIC); o=2*512//k; out+=a*g[o:o+1024,o:o+512]
    out-=out.min(); return out/out.max()
NS=noise()
def cloud(a,b,u):
    """The camera flies through a cloud: white closes from above, then opens from above again."""
    sh=int(u*1500)%1024; n=np.roll(NS,sh,0)[:,:]; n=cv2.resize(np.vstack([n,n[:0]]),(W//2,H//2)) if 0 else cv2.resize(np.roll(NS,sh,0),(W//2,W),interpolation=cv2.INTER_LINEAR)[:H//2]
    y=np.linspace(0,1,H//2,dtype="f4")[:,None]; first=u<.5; k=u*2 if first else 2-2*u
    m=np.clip((n*.9+(1-y if first else y)*.7-1.55+2.05*k)/.42,0,1); m=m*m*(3-2*m); m=cv2.GaussianBlur(m,(0,0),W/200)
    lum=200+55*cv2.GaussianBlur(n,(0,0),W/160); col=np.dstack([lum*1.0,lum*.985,lum*.965]); m,col=(cv2.resize(x,(W,H)) for x in(m,col)); im=(a if first else b).astype("f4"); return np.clip(im*(1-m[...,None])+col*m[...,None],0,255).astype("u1")
R={p:Read(p) for p in M.ORDER}; J=M.JOIN
enc=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(fps),"-i","-"]+(["-i","mix.wav"] if os.path.exists("mix.wav") else [])+["-vf","scale=out_color_matrix=bt709:out_range=tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:v","libx264","-preset","veryfast","-crf","18","-maxrate","14M","-bufsize","28M","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",str(D/"film.mp4")],stdin=subprocess.PIPE)
order=M.ORDER
for i in range(N):
    t=i/fps; p="x"
    for x in order[1:]:
        if t>=J[x][1]: p=x
    if p!="x" and t<J[p][2]:
        kind,a,b=J[p]; u=(t-a)/(b-a); o=order[order.index(p)-1]
        if kind=="cloud": im=cloud(R[o].at(i) if u<.5 else None,R[p].at(i),u)
        else: k=u*u*(3-2*u); im=cv2.addWeighted(R[o].at(i),1-k,R[p].at(i),k,0)
    else: im=R[p].at(i)
    enc.stdin.write(im.tobytes())
enc.stdin.close(); print("film",enc.wait(),round(time.time()-t0))
