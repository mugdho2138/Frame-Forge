"""Shot 35 in movement, small and quick, to judge the run: python run_test.py out.mp4 [fps] [seconds]"""
import sys, subprocess, rest; from rest import *
from stickman.cinema import rig
import opening as OPN
W,H=640,360; OPN.Q=.45
def scene(t):
    p=NF(); S,d=B.jog(t,view=16,rate=.95,torch=True); x=X0+d; z=-1.45; g=lambda q:y_(field.ground,q,z); y=float(np.mean([g(x+o) for o in np.linspace(-.35,.35,9)]))-.012
    e=(x+.75,1.18,2.55); a=(x,y,z); rig.FIST[0]=True
    try: s=Sheet(draw_skel("sajib",S,P_(mouth="o",brow=.75,lift=.4,eyes="wide",gaze=(.6,.05),prop="torch"),900,rest._T),a,TALL,FOOT,.80)
    finally: rig.FIST[0]=False
    return replace(p,lamps=[MOON,*beam(a,S,e,-6,.05,12,.8,1.6)],sheets=[s],eye=e,at=(x+.42,1.02,-1.8),fov=44,focus=4.1)
if __name__=="__main__":
    out=sys.argv[1]; fps=int(sys.argv[2]) if len(sys.argv)>2 else 15; T=float(sys.argv[3]) if len(sys.argv)>3 else 4; D=B.jog(T,rate=.95)[1]; X0=-D/2; print("metres",round(D,2),flush=True)
    f=Film(W,H,1.0,shadow=1024,steps=36); f.quick=True; e=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-vf","scale=1280:720:flags=lanczos","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",out],stdin=subprocess.PIPE)
    for i in range(int(T*fps)): p=scene(i/fps); e.stdin.write(f.shot(p,i/fps).copy().tobytes()); f.forget([s.pic for s in p.sheets])
    e.stdin.close(); e.wait()
