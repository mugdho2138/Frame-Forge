"""The phone moment, 0.9 s longer. film frames 91..169; src(f) gives the scene time."""
import sys,os,numpy as np
A,Bf=91,170; X=27
def src(f):
    if f<A: return f/30
    if f>=Bf: return (f-X)/30
    u=(f-A)/(Bf-1-A); a=A/30; b=142/30; T=(Bf-1-A)/30; k=(b-a)/T; return a+T*(u+(k-1)*(u*u*(1.5-.5*u)) )   # starts at full speed, eases down
if __name__=="__main__":
    TM={f:src(f) for f in range(1800)}; a0,b0,st=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]); sys.argv=["movie.py","main","0","0","1","1080","1920","630","1120","3",os.environ.get("HO","/tmp/F/hook")]; code=open("movie.py").read().split('if __name__')[0]; exec(code)
    for f in range(a0,b0,st):
        fn=f"{OUT}/{f:05d}.jpg"
        if os.path.exists(fn): continue
        t=TM[f]; u=frame(t); cv2.imwrite(fn,u[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,96]); q=QUAD.get(round(t*FPS)); json.dump(q,open(f"{OUT}/{f:05d}.json","w")); print(f,flush=True)
