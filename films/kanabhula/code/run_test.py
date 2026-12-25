"""Only the three runs of the film in movement, small and quick: python run_test.py out.mp4 [fps] | --grid out.jpg"""
import sys, subprocess, time; from fix import *; from shots import TORCH as _T
W,H=640,360; OPN.Q=.45
def gy_(x,z,w=.45): return float(np.mean([y_(field.ground,x+o,z) for o in np.linspace(-w,w,9)]))-.012
def look_at(x,z,t,near,h=1.14): return (x+.62+.02*sin(t*1.3),h,z+near)
def run(kind,t,T):
    p=NF(); z=-1.45
    if kind=="hope":
        S,d=B.jog(t,view=18,rate=1.0,torch=True); S=M.reach(S,None,(.64+.015*sin(t*9),1.17+.02*sin(t*17),12)); D=B.jog(T,view=18,rate=1.0)[1]; look=P_(mouth="shout" if .5<t<1.4 or 1.8<t<2.6 else "o",brow=.55,lift=.4,eyes="wide",gaze=(.6,.05),prop="torch"); ang=-6; near=3.9
    else:
        S,d=B.flee(t,view=20); D=B.flee(T,view=20)[1]; back=.5+.5*np.tanh(6*sin(t*2.6+.6)); look=P_(mouth="teeth" if int(t*2)%3 else "shout",brow=1.0,lift=.5,eyes="wide",gaze=(round(.7-1.7*back,2),.03),prop="torch"); ang=np.degrees(np.arctan2(S.hdn[1],S.hdn[0])); near=3.3
    x=-D*.5+d; a=(x,gy_(x,z),z); e=look_at(x,z,t,near); s=Sheet(draw_skel("sajib",S,look,int(760*3.9/near),_T),a,TALL,FOOT,.80); L=[MOON,*beam(a,S,e,ang,.05,13,.8,1.5)]; X=[]
    if kind=="hope": o=(D*.5+3.2,1.35,-5.2); L.append(Lamp("spot",o,(o[0]-.7,0,-4.0),(3.4,2.0,.75),cone=80,soft=1,haze=.9,blur=3,reach=8)); X=[orb(o,.75)]
    c=Sheet(footshadow(4.2,.45,120),(a[0],a[1]-.045,a[2]-.012),.125,0,1); return replace(p,lamps=L,sheets=[c,*X,s],eye=e,at=(x+.50,1.0,z-.3),fov=43,focus=near+.1)
def dash(t,T):
    p=dawnbeel(0); S,d=B.flee(t,view=22,torch=False); D=B.flee(T,view=22,torch=False)[1]; u=min(1,t/.5); S=hang(hang(S,"n",-70+34*u+7*sin(t*15),-20+16*u+8*sin(t*15+.6)),"f",-55+34*u-7*sin(t*15),-8+18*u-6*sin(t*15+.6)); x=1.62-D+d; a=G10(x,1.75); a=(a[0],float(np.mean([G10(x+o,1.75)[1] for o in(-.3,-.15,0,.15,.3)])),a[2]); e=(x+.80,1.24,5.35)
    s=Sheet(draw_skel("sajib_cape",S,P_(mouth="shout",brow=1.0,eyes="wide",lift=.3,gaze=(.6,-.3)),800,BLUE),a,TALL,FOOT,1.0); return replace(p,sheets=[s,*lying(G10(MAN[0]+.25,MAN[1]+.1),BLUE,700)],eye=e,at=(x+.62,.78,1.6),fov=45,focus=3.7)
PARTS=[("hope",3.0),("fear",3.6),("dash",1.5)]
def shot(f,k,t,T): p=dash(t,T) if k=="dash" else run(k,t,T); im=f.shot(p).copy(); f.forget([s.pic for s in p.sheets]); return im
if __name__=="__main__":
    f=Film(W,H,1.0,shadow=1024,steps=36); f.quick=True; tm=time.time()
    if sys.argv[1]=="--grid":
        o=[]
        for k,T in PARTS:
            f.kept.clear(); KEEP.clear(); o.append(np.hstack([shot(f,k,T*q,T) for q in(.04,.35,.66,.97)]))
        cv2.imwrite(sys.argv[2],np.vstack(o)[...,::-1])
    else:
        fps=int(sys.argv[2]) if len(sys.argv)>2 else 15; e=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart",sys.argv[1]],stdin=subprocess.PIPE)
        for k,T in PARTS:
            f.kept.clear(); KEEP.clear()
            for i in range(int(T*fps)): e.stdin.write(shot(f,k,i/fps,T).tobytes())
            print(k,round(time.time()-tm),flush=True)
        e.stdin.close(); e.wait()
    print("seconds",round(time.time()-tm))
