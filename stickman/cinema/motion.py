"""Real human movement for the cinema people.

A clip is a recording of a person with markers on the body (motion capture), kept as joint positions in metres at 30
frames a second. play() turns the camera to it, scales it to a character and returns a Skel, which rig.draw() can draw:
feet stand where the person's feet stood, so nothing slides, and knees, hips, spine and shoulders move as they really did.

Recordings: CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu (funded by NSF EIA-0196217), free for use in
films and products; the recordings themselves must not be resold.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import sin, cos, pi, atan2, hypot
from pathlib import Path
import numpy as np
MOVES=Path(__file__).with_name("moves")
J="Hips LeftUpLeg LeftLeg LeftFoot LeftToeBase RightUpLeg RightLeg RightFoot RightToeBase Spine Spine1 Neck Neck1 Head LeftArm LeftForeArm LeftHand LeftFingerBase RightArm RightForeArm RightHand RightFingerBase HeadEnd".split()
J.append("Look"); I={n:i for i,n in enumerate(J)}

def read_bvh(path,fps=30):
    """Joint positions (frames, joints, xyz) in metres, y up, without the first T pose."""
    L=open(path).read().split("\n"); names,par,off,ch,st=[],[],[],[],[]; i=0; end=False
    while not L[i].startswith("MOTION"):
        w=L[i].split(); i+=1
        if not w: continue
        if w[0] in("ROOT","JOINT"): names.append(w[1]); par.append(st[-1] if st else -1); off.append(None); ch.append([])
        elif w[0]=="End": names.append(names[-1]+"End"); par.append(st[-1]); off.append(None); ch.append([])
        elif w[0]=="{": st.append(len(names)-1)
        elif w[0]=="}": st.pop()
        elif w[0]=="OFFSET": off[-1]=[float(x) for x in w[1:4]]
        elif w[0]=="CHANNELS": ch[-1]=w[2:]
    dt=float(L[i+2].split()[-1]); D=np.array([[float(x) for x in l.split()] for l in L[i+3:] if l.strip()]); D=D[1:]; T=np.arange(0,len(D)*dt,1/fps); step=np.minimum(np.round(T/dt).astype(int),len(D)-1); D=D[step]
    n=len(D); P=np.zeros((n,len(names),3)); R=np.zeros((n,len(names),3,3)); c=0
    def rot(ax,a):
        a=np.radians(a); C,S=np.cos(a),np.sin(a); O,E=np.zeros(n),np.ones(n)
        M=dict(X=[[E,O,O],[O,C,-S],[O,S,C]],Y=[[C,O,S],[O,E,O],[-S,O,C]],Z=[[C,-S,O],[S,C,O],[O,O,E]])[ax]; return np.moveaxis(np.array(M),2,0)
    for k,nm in enumerate(names):
        pos=np.tile(np.array(off[k],float),(n,1)); r=np.tile(np.eye(3),(n,1,1))
        for h in ch[k]:
            v=D[:,c]; c+=1
            if h.endswith("position"): pos[:,"XYZ".index(h[0])]=v+(0 if par[k]<0 else pos[:,"XYZ".index(h[0])])
            else: r=r@rot(h[0],v)
        if par[k]<0: P[:,k],R[:,k]=pos,r
        else: P[:,k]=P[:,par[k]]+np.einsum("nij,nj->ni",R[:,par[k]],pos); R[:,k]=R[:,par[k]]@r
    h=names.index("Head"); f=P[:,h]+R[:,h]@np.array([0,0,2.0])  # where the face looks
    return np.concatenate([P[:,[names.index(x) for x in J[:-1]]],f[:,None]],1)*.056444

def smooth(x,s=1.0):
    r=int(3*s+1); k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)); k/=k.sum(); y=np.pad(x,[(r,r)]+[(0,0)]*(x.ndim-1),mode="edge"); return np.apply_along_axis(lambda v:np.convolve(v,k,"valid"),0,y)

@lru_cache(64)
def clip(name): return np.load(MOVES/f"{name}.npy").astype(float)/1000

THIGH,SHIN,ANK,HIPJ=.345,.309,.051,.050
@lru_cache(64)
def play(name,view=22.0,flip=False,size=1.0,upright=0.0,back=False,right=None):
    """The clip seen from the side. view: degrees the person is turned from the pure side view towards us.
    Returns (list of Skel, travel in metres for each frame). Heading left with flip. upright 0 to 1
    straightens a bent back. The side of the body that shows the face is chosen, unless back asks for the other one."""
    from stickman.cinema.rig import Skel, UP, FORE, TORSO, WIDE
    P=clip(name); n=len(P); g=lambda k:P[:,I[k]]
    lat=g("LeftUpLeg")-g("RightUpLeg"); fw=np.cross(lat,[0,1,0]); fw[:,1]=0; fw/=np.linalg.norm(fw,axis=1,keepdims=True)
    d=P[-1,0]-P[0,0]; d[1]=0; h=d/np.linalg.norm(d) if np.linalg.norm(d)>.8 else fw.mean(0)/np.linalg.norm(fw.mean(0)); v=np.radians(view)
    side=np.cross([0,1,0],h); r=cos(v)*h-sin(v)*side; c=np.cross(r,[0,1,0])  # r: right on the screen, c: towards us
    if c@(h*sin(v))<0: r=cos(v)*h+sin(v)*side; c=np.cross(r,[0,1,0])
    if right is not None: r=np.array(right,float); r/=np.linalg.norm(r); c=np.cross(r,[0,1,0])   # a fixed direction for somebody who turns round: which way the screen goes in the recording
    if (((P[:,I['Look']]-P[:,I['Head']])@c).mean()<0)!=back: c=-c
    X=P@r; Y=P[...,1]; Z=P@c; X=X-X[:1,:1]
    if flip: X=-X
    al=np.concatenate([Y[:,I["LeftFoot"]],Y[:,I["RightFoot"]]]); rest=np.percentile(al,8); up=np.median(np.linalg.norm(g("LeftUpLeg")-g("LeftLeg"),axis=1)); sh=np.median(np.linalg.norm(g("LeftLeg")-g("LeftFoot"),axis=1)); k=(THIGH+SHIN)/(up+sh)
    x=lambda j:X[:,I[j]]*k; y=lambda j:ANK+(Y[:,I[j]]-rest)*k
    root=(x("LeftUpLeg")+x("RightUpLeg"))/2; base=np.stack([root,(y("LeftUpLeg")+y("RightUpLeg"))/2-HIPJ],1)
    hips=np.stack([X[:,I["Hips"]],Y[:,I["Hips"]]],1); mida=np.stack([(X[:,I["LeftArm"]]+X[:,I["RightArm"]])/2,(Y[:,I["LeftArm"]]+Y[:,I["RightArm"]])/2],1); sp=np.stack([X[:,I["Spine"]],Y[:,I["Spine"]]],1)
    q=TORSO*.80/np.median(np.linalg.norm((g("LeftArm")+g("RightArm"))/2-g("Hips"),axis=1)); hw=np.median(np.linalg.norm(g("LeftArm")-g("RightArm"),axis=1))/2
    ud=(mida-hips)*q; ln=np.linalg.norm(ud,axis=1,keepdims=True); an=np.arctan2(ud[:,:1],ud[:,1:])*(1-upright); ud=np.concatenate([np.sin(an),np.cos(an)],1)*ln; chest=base+ud; neck=base+ud*1.25; bow=(sp-hips)*q; along=(bow*ud).sum(1,keepdims=True)/(ud**2).sum(1,keepdims=True); mid=(base+neck)/2+(bow-along*ud)*1.4  # the spine bends beside the straight line
    f_=lambda a:np.sum(a*r,1)*(-1 if flip else 1)
    wide=np.sqrt((lat@c*0+np.abs(np.sum(fw*c,1)))**2+(.80*np.abs(np.sum(fw*r,1)))**2); wide=np.clip(wide,.80,1.0)
    hd=P[:,I["Look"]]-P[:,I["Head"]]; hd/=np.linalg.norm(hd,axis=1,keepdims=True); hd=smooth(hd,1.5); hx=f_(hd); hc=np.sum(hd*c,1)
    nv=np.stack([X[:,I["HeadEnd"]]-X[:,I["Neck"]],Y[:,I["HeadEnd"]]-Y[:,I["Neck"]]],1); roll=smooth(np.arctan2(nv[:,0],nv[:,1]),2)*(1-upright)
    ax=np.gradient(np.gradient(smooth(root,2)))*900; th=np.zeros(n); w=0.0; sw=np.zeros(n); w2=0.0
    for i in range(1,n):  # bag and hem hang from the body and swing after it
        w+=(-9.8/.30*np.sin(th[i-1])-ax[i]/.30*.55-2.6*w)/30; th[i]=th[i-1]+w/30; w2+=(-90*sw[i-1]-ax[i]*.32-9*w2)/30; sw[i]=sw[i-1]+w2/30
    L={}
    for S_ in("Left","Right"):
        A=np.stack([x(S_+"UpLeg")-root,y(S_+"UpLeg")],1); K=np.stack([x(S_+"Leg")-root,y(S_+"Leg")],1); F=np.stack([x(S_+"Foot")-root,np.maximum(y(S_+"Foot"),ANK*.92)],1)
        wx=F[:,0]+root; on=(F[:,1]<ANK+.016)&(np.abs(np.gradient(smooth(wx,1)))*30<.42); i=0  # a standing foot is nailed to its spot
        while i<n:
            if not on[i]: i+=1; continue
            j=i
            while j<n and on[j]: j+=1
            if j-i>3:
                w=np.ones(j-i); e_=min(3,(j-i)//3); w[:e_]=np.linspace(0,1,e_+1)[1:] if i else 1; w[-e_:]=np.linspace(1,0,e_+1)[:-1] if j<n else 1; dx=(np.median(wx[i:j])-wx[i:j])*w; F[i:j,0]+=dx; K[i:j,0]+=dx*.45
            i=j
        toe=P[:,I[S_+"ToeBase"]]-P[:,I[S_+"Foot"]]; tx=smooth(f_(toe)/np.linalg.norm(toe[:,[0,2]],axis=1),1.5); ty=Y[:,I[S_+"ToeBase"]]; tr=np.percentile(ty,8); pitch=np.arctan2(toe[:,1],np.linalg.norm(toe[:,[0,2]],axis=1)); pitch=-(pitch-np.median(pitch[F[:,1]<np.percentile(F[:,1],35)])); s=np.where(tx>=0,1.0,-1.0); nn=np.clip(np.abs(tx),.55 if right is None else .32,1)   # a foot that swings round is seen from the front in between
        low=(ty-tr)*k<.022; h_=F[:,1]-ANK; tl=pitch.copy()
        for i in range(n):  # while the toes are on the ground the heel lifts round them
            if low[i] and h_[i]>.004: tl[i]=np.interp(h_[i],[.05*cos(a)+.112*sin(a)-.05 for a in np.linspace(0,1.1,24)],np.linspace(0,1.1,24))
            m_=max(.05*cos(tl[i])+.112*max(0,sin(tl[i])),.05*cos(tl[i])+.036*max(0,-sin(tl[i])))+.001
            if F[i,1]<m_: F[i,1]=m_
        sj=chest+np.stack([(X[:,I[S_+"Arm"]]-mida[:,0])*.150/hw,(Y[:,I[S_+"Arm"]]-mida[:,1])*.150/hw],1)
        def seg(a,b,l):
            m=np.median(np.linalg.norm(P[:,I[b]]-P[:,I[a]],axis=1)); return np.stack([X[:,I[b]]-X[:,I[a]],Y[:,I[b]]-Y[:,I[a]]],1)/m*l
        e=sj+seg(S_+"Arm",S_+"ForeArm",UP); wr=e+seg(S_+"ForeArm",S_+"Hand",FORE); hv=seg(S_+"ForeArm",S_+"Hand",1)+np.array([0,-.12]); hv/=np.maximum(np.linalg.norm(hv,axis=1,keepdims=True),1e-6)
        for z in(sj,e,wr): z[:,0]-=root
        L[S_]=dict(hip=A,knee=K,ank=F,tilt=smooth(tl,.7),s=s,n=nn,sh=sj,el=e,wr=wr,hd=hv,zl=Z[:,I[S_+"UpLeg"]],za=Z[:,I[S_+"Arm"]])
    mid[:,0]-=root; neck[:,0]-=root; T=lambda a:tuple(round(float(z),4) for z in a); out=[]
    near=smooth(L["Right"]["zl"]-L["Left"]["zl"],3)>0
    for i in range(n):
        N,F=("Right","Left") if near[i] else("Left","Right"); a,b=L[N],L[F]
        out.append(Skel(T((0,base[i,1])),T(mid[i]),T(neck[i]),round(float(wide[i]),3),*(z for o in(b,a) for z in(T(o["hip"][i]),T(o["knee"][i]),T(o["ank"][i]),round(float(o["tilt"][i]),3),float(o["s"][i]),round(float(o["n"][i]),2))),*(z for o in(b,a) for z in(T(o["sh"][i]),T(o["el"][i]),T(o["wr"][i]),T(o["hd"][i]))),
            round(float(np.clip(hx[i]*1.02,-1,1)),3),round(float(np.clip(hd[i,1]*1.1,-1,1)),3),round(float(np.clip(roll[i]*.30,-.3,.3)),3),back and bool(hc[i]<.2),round(float(np.clip(sw[i],-.06,.06)),4),round(float(np.clip(th[i],-.5,.5)),3)))
    return out,root*size

def aim(S,deg,near=True):
    """The near arm holds something forward, deg above the level; it still sways with the shoulder and the step."""
    from dataclasses import replace
    from stickman.cinema.rig import UP,FORE
    s=(1 if S.neck[0]>0 else -1) if abs(S.neck[0])>.13 else (1 if S.turn>=0 else -1); a=np.array(S.shn); w=(S.wrn[0]-a[0])*.10; u=np.radians(-68+w*60); f=np.radians(deg+w*50); e=a+np.array([s*cos(u),sin(u)])*UP; h=e+np.array([s*cos(f),sin(f)])*FORE; t=lambda q:tuple(round(float(z),4) for z in q)
    return replace(S,eln=t(e),wrn=t(h),hdn=t((s*cos(f),sin(f))))

def reach(S,near=None,far=None):
    """Moves a hand to a place (metres from the middle, above the ground); the bones keep their length."""
    from dataclasses import replace
    from stickman.cinema.rig import UP,FORE
    for side,q in(("n",near),("f",far)):
        if q is None: continue
        a=np.array(getattr(S,"sh"+side)); d=np.array(q[:2],float)-a; L=min(np.hypot(*d),(UP+FORE)*.985); u=d/np.hypot(*d); x=(L*L+UP*UP-FORE*FORE)/(2*L); h=np.sqrt(max(0,UP*UP-x*x)); v=np.array([-u[1],u[0]]); e=min((a+u*x+v*h,a+u*x-v*h),key=lambda z:z[1]); w=a+u*L; g=(w-e)/np.hypot(*(w-e))
        if len(q)>2: r=np.radians(q[2]); g=np.array([cos(r),sin(r)])
        t=lambda z:tuple(round(float(k),4) for k in z); S=replace(S,**{"el"+side:t(e),"wr"+side:t(w),"hd"+side:t(g)})
    return S

def join(*clips,over=12):
    """Recordings one after the other as one movement: the next one starts where the last stands and looks the way it looks.
    clips: arrays of read_bvh or names, or (array, from, to) in frames. Cut them where both people stand or step alike."""
    L=I["LeftUpLeg"],I["RightUpLeg"]; out=None
    def leg(P): return np.median(np.linalg.norm(P[:,L[0]]-P[:,I["LeftLeg"]],axis=1)+np.linalg.norm(P[:,I["LeftLeg"]]-P[:,I["LeftFoot"]],axis=1))
    def face(p): v=np.cross(p[L[0]]-p[L[1]],[0,1,0]); return np.arctan2(v[0],v[2])
    for c in clips:
        P=c if isinstance(c,(np.ndarray,str)) else c[0]; P=clip(P) if isinstance(P,str) else P
        if not isinstance(c,(np.ndarray,str)): P=P[c[1]:c[2]]
        P=P*(.86/leg(P)); f=np.percentile(np.r_[P[:,I["LeftToeBase"],1],P[:,I["RightToeBase"],1]],8); P=P-[0,f,0]
        if out is None: out=P; continue
        n=min(over,len(P)//2,len(out)//2); a=face(out[-n//2])-face(P[n//2]); C,S_=np.cos(a),np.sin(a); R=np.array([[C,0,S_],[0,1,0],[-S_,0,C]]); P=P@R.T; feet=[I["LeftFoot"],I["RightFoot"]]; d=out[-n//2,feet].mean(0)-P[n//2,feet].mean(0); d[1]=0; P=P+d
        u=(np.arange(1,n+1)/(n+1)); u=(u*u*u*(u*(6*u-15)+10))[:,None,None]; out=np.concatenate([out[:-n],out[-n:]*(1-u)+P[:n]*u,P[n:]])
    return out

def posture(S,lean=2.0,keep=.35):
    """Takes the bearing of the person who was recorded out of a clip, such as a chest pushed out or a head held back, and gives the
    character his own: upright, lean degrees forward. The movement stays; bending down and sitting stay."""
    from dataclasses import replace
    from stickman.cinema import qa
    a,m,b=(qa.arr(S,q) for q in("pel","mid","neck")); f=np.clip(np.array([s.turn for s in S])/.75,-1,1); f=smooth(f[:,None],2)[:,0]; L=np.degrees(np.arctan2((b-a)[:,0],(b-a)[:,1])); bow=(m-(a+b)/2)[:,0]; up=(a[:,1]>.60)&(np.abs(f)>.5)&(np.abs(L)<16)
    if up.sum()<8: return list(S)
    L0=np.median(L[up]/f[up]); b0=np.median(bow[up]/f[up]); d=np.tan(np.radians(lean-L0))*f; out=[]
    for i,s in enumerate(S):
        y=s.pel[1]; g=lambda q,k=1.0:(q[0]+d[i]*(q[1]-y)*k,q[1]); stand=min(1.0,max(0.0,(y-.42)/.18)); new=bow[i]-b0*f[i]*stand; new=new*(keep+(1-keep)*(1-stand)); c=((a[i]+b[i])/2)[0]+new
        # arms hang from the shoulder: they move with it as they are and do not tip over
        o=dict(mid=g((c,s.mid[1])),neck=g(s.neck))
        for z in "nf": q=getattr(s,"sh"+z); t=g(q)[0]-q[0]; o.update({k+z:(getattr(s,k+z)[0]+t,getattr(s,k+z)[1]) for k in("sh","el","wr")})
        out.append(replace(s,**o))
    return out

LEGS="hip knee ank tilt s n".split()
def sides(S,x):
    """True where near and far leg have changed places since the first frame: a person who turns shows us the other leg in front."""
    v=lambda i,z:np.array([*getattr(S[i],"knee"+z),*getattr(S[i],"ank"+z)])+[x[i],0,x[i],0]; o=[False]
    for i in range(1,len(S)): same=np.abs(v(i,"n")-v(i-1,"n")).sum()+np.abs(v(i,"f")-v(i-1,"f")).sum(); cross=np.abs(v(i,"n")-v(i-1,"f")).sum()+np.abs(v(i,"f")-v(i-1,"n")).sum(); o.append(o[-1]^bool(cross<same-1e-9))
    return o
def swapped(S,o):
    from dataclasses import replace
    return [replace(b,**{q+"n":getattr(b,q+"f") for q in LEGS},**{q+"f":getattr(b,q+"n") for q in LEGS}) if w else b for b,w in zip(S,o)]

def arms(S,reach=9):
    """When a person turns, the arm behind him becomes the arm before him. That change is put at the moment near it when both arms hang clear of the body."""
    from dataclasses import replace
    q="sh el wr hd".split(); v=lambda b,z:np.array([*getattr(b,"el"+z),*getattr(b,"wr"+z)]); S=list(S); n=len(S); t=[i for i in range(1,n) if np.abs(v(S[i],"n")-v(S[i-1],"f")).sum()+np.abs(v(S[i],"f")-v(S[i-1],"n")).sum()+.02<np.abs(v(S[i],"n")-v(S[i-1],"n")).sum()+np.abs(v(S[i],"f")-v(S[i-1],"f")).sum()]
    t=[i for i in t if min(b.turn for b in S[max(0,i-20):i+20])<.12 and max(b.turn for b in S[max(0,i-20):i+20])>-.12]   # only where he really turns through the front
    over=lambda b:sum(max(0,.20-abs(getattr(b,k+z)[0]-b.pel[0])) for z in "nf" for k in("el","wr")); flip=lambda b:replace(b,**{k+"n":getattr(b,k+"f") for k in q},**{k+"f":getattr(b,k+"n") for k in q})
    for i in t:
        a,b=max(1,i-reach),min(n-1,i+reach); m=min(range(a,b),key=lambda j:over(S[j])+over(S[j-1])+.004*abs(j-i))
        for j in range(min(i,m),max(i,m)): S[j]=flip(S[j])
    return S
def wider(S,x,k):
    """Longer steps for deeper stairs: the way and the feet are stretched, the body is not."""
    from dataclasses import replace
    return [replace(b,**{q+z:(getattr(b,q+z)[0]*(k if q=="ank" else (1+k)/2),getattr(b,q+z)[1]) for q in("knee","ank") for z in "nf"}) for b in S],np.asarray(x)*k

def settle(S,x,ground=None,fps=30,soft=5):
    """Small corrections of a recording that was put on a character with other legs: a foot that carries weight stays where it is, on the
    ground or on the stair below it; no toe goes through an edge; bones keep their length. Everything a foot does in the air stays as recorded."""
    from dataclasses import replace
    from stickman.cinema import qa
    from stickman.cinema.gait import roll,ss
    from scipy.ndimage import maximum_filter1d
    g=ground or (lambda q:0.0); n=len(S); x=np.asarray(x,float); turned=sides(S,x); S=swapped(S,turned); A={}; tl={}
    for z in "nf":
        a=qa.arr(S,"ank"+z).copy(); a[:,0]+=x; t=qa.arr(S,"tilt"+z).copy(); s=qa.arr(S,"s"+z); k=qa.arr(S,"n"+z); b=qa.ball(S,z)+x; gy=np.array([g(q+.04*e) for q,e in zip(b,s)]); v=np.abs(np.gradient(b))*fps; low=qa.ground(S,z)-gy; e=np.zeros((n,2)); on=np.zeros(n,bool)
        C=[(i,j) for i,j in qa.runs((v<.55)&(low<.035)) if j-i>=3]
        if ground:   # the shoe of a climber lies on the stair, whatever the toe marker says
            keep=np.ones(n)
            for i,j in C:
                if np.median(t[i:j])>.5: keep[i:j-max(2,(j-i)//4)]=0; b[i:j]=np.median(a[i:j,0][:max(2,(j-i)*2//3)])
            if keep.min()<1: t*=smooth(keep[:,None],2.6)[:,0]
        for i,j in C:
            if j-i<3: continue
            w=np.exp(-(t[i:j]/.2)**2)+1e-3; o=np.argsort(b[i:j]); m=b[i:j][o][np.searchsorted(np.cumsum(w[o]),w.sum()/2)]; y=float(np.median(gy[i:j])); X,Y_=roll(m,s[i:j]*k[i:j],t[i:j]); e[i:j]=np.stack([X,Y_+y],1)-a[i:j]; on[i:j]=True
        R=list(qa.runs(on)); w=e.copy()   # the correction fades out in a few frames before and after
        for i,j in R:
            for q in range(1,soft+1):
                u=float(ss(1-q/(soft+1)))
                if i-q>=0 and not on[i-q]: w[i-q]+=e[i]*u
                if j-1+q<n and not on[j-1+q]: w[j-1+q]+=e[j-1]*u
        a+=w; lift=np.zeros(n); tl[z]=t
        for i in range(n):  # heel, ball and toes over the edge of a stair
            c,q=np.cos(t[i]),np.sin(t[i]); pts=[(a[i,0]+s[i]*(p*c-.05*q)*k[i],a[i,1]-.05*c-p*q) for p in(-.036,.05,.118)]; lift[i]=max(0,max(g(px)-py for px,py in pts)) if not on[i] else 0
        far=np.full(n,99)   # a foot that still travels does not touch: a heel comes in one or two centimetres above the ground
        for i in range(n):
            if on.any(): far[i]=np.abs(np.nonzero(on)[0]-i).min()
        c,q=np.cos(t),np.sin(np.abs(t)); sole=a[:,1]-(.05*c+np.where(t>0,.112,.036)*q)-np.array([g(p) for p in a[:,0]]); lift=np.maximum(lift,np.where(on,0,np.maximum(0,.022*ss(far/4.0)-sole)))
        if lift.max()>0: lift=smooth(maximum_filter1d(lift,7)[:,None],2.0)[:,0]*ss(far/3.0)   # up in good time and softly
        a[:,1]+=lift; A[z]=a,t,s
    m=(.345+.309)*.9990; need=np.zeros(n)
    for z in "nf": h=qa.arr(S,"hip"+z); dx=A[z][0][:,0]-h[:,0]-x; need=np.maximum(need,h[:,1]-A[z][0][:,1]-np.sqrt(np.maximum(m*m-dx*dx,.01)))
    d=np.maximum(smooth(maximum_filter1d(need,5)[:,None],1.6)[:,0],need) if need.max()>0 else need; out=[]; K={}
    for z in "nf":   # the knee goes along with the foot and stays the recorded one; only where a bone would be too long it moves to the nearest place where it is not
        h=qa.arr(S,"hip"+z).copy(); h[:,1]-=d; a=A[z][0].copy(); a[:,0]-=x; o=qa.arr(S,"knee"+z)+(a-qa.arr(S,"ank"+z))*.45; o[:,1]-=d*.55
        for _ in range(40):
            for c,l in((h,.345),(a,.309)): v=o-c; q=np.hypot(*v.T); o=np.where((q>l)[:,None],c+v*(l/np.maximum(q,1e-6))[:,None],o)
        K[z]=h,o,a
    T=lambda q:(float(q[0]),float(q[1]))
    for i,b in enumerate(S):
        r={q:(getattr(b,q)[0],getattr(b,q)[1]-float(d[i])) for q in "pel mid neck shf elf wrf shn eln wrn".split()}
        for z in "nf": r.update({"hip"+z:T(K[z][0][i]),"knee"+z:T(K[z][1][i]),"ank"+z:T(K[z][2][i]),"tilt"+z:float(tl[z][i])})
        out.append(replace(b,**r))
    return arms(swapped(out,turned)),x
