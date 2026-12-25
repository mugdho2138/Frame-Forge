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
