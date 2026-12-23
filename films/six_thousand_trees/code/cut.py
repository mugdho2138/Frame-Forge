"""python3 cut.py part second,second,...  WxH  : test pictures.   python3 cut.py render WxH fps : all pieces, two at a time."""
import sys,time; import film as M; import numpy as np, subprocess, os, json
from film import *
def shots(part,ts,W,H,scale=1.4):
    st,kit=world(part); R_=ClipRenderer(W,H,scale=scale)
    for t in ts:
        F=M.frame(part,st,kit,t); im=Image.frombytes("RGB",(W,H),R_.frame(F,st)); im.save(f"t_{t:06.2f}_{part}.png")
def piece(part,i0,i1,W,H,fps,out):
    import fcntl,gc,resource,ctypes
    lock=open("build.lock","w"); fcntl.flock(lock,fcntl.LOCK_EX); t0=time.time()   # one world is built at a time: building needs the most memory
    st,kit=world(part); R_=ClipRenderer(W,H,scale=1.0); gc.collect(); a0=time.time()
    F=M.frame(part,st,kit,i0/fps); R_.frame(F,st); st.solid.v=st.solid.f=st.solid.grow=None; gc.collect(); ctypes.CDLL("libc.so.6").malloc_trim(0); fcntl.flock(lock,fcntl.LOCK_UN); t1=time.time()
    p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-threads","1","-c:v","libx264rgb","-preset","ultrafast","-crf","9",out+".part.mkv"],stdin=subprocess.PIPE)
    last=M.frame(part,st,kit,max(PARTS[part][0],(i0-1)/fps))
    for i in range(i0,i1):
        F=M.frame(part,st,kit,i/fps); last.past=None; F.past=last; F.prev,F.shutter=last.cam,.5; p.stdin.write(R_.frame(F,st)); last=F
    p.stdin.close(); assert p.wait()==0; os.replace(out+".part.mkv",out); print(part,i0,i1,'build',round(a0-t0),'first',round(t1-a0),'per frame',round((time.time()-t1)/(i1-i0),2),'peak GB',round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1e6,2),flush=True)
if __name__=="__main__":
    if sys.argv[1]=="piece": a=sys.argv[2:]; piece(a[0],int(a[1]),int(a[2]),int(a[3]),int(a[4]),int(a[5]),a[6])
    else: W,H=map(int,sys.argv[3].split("x")); shots(sys.argv[1],[float(x) for x in sys.argv[2].split(",")],W,H)
