DKP=[None]
TNOW=[0.]
# the river, the road and the car. every main shot lives here
hy,UP=land(w,True,True); far(w); sgn(); riverbed(w,-6.3,12,dense=.9,z0=-7,z1=9)
N=4
with B.part("railok"): rails(False)
with B.part("railbad"): rails(True)
def carpart(nm,**k):
    a=B._n()
    with B.part(nm): rcar(w,(0,0,0),np.eye(3),level=99.,**k)
carpart("car0",dmg=0,crack=False,bag=False,lamps=(1,1)); carpart("car1",dmg=1.,crack=False,bag=True)
GLM=w.mat("ffffff",GLASS,.02,wear=0,fr=0); WMI=WM(); PF={}
def panes(nm):
    i=B.names.index(nm); a,b=B.vr[i]; x,y=B.tr[i]; P_=np.concatenate(w.p)[a:b]; F=np.concatenate(w.f)[x:y]; m=np.concatenate(w.mi)[x:y]; c=P_[F-a].mean(1)/KS; q_=P_[F-a]; n_=np.cross(q_[:,1]-q_[:,0],q_[:,2]-q_[:,0]); side_=np.abs(n_[:,0])>.62*np.maximum(np.linalg.norm(n_,axis=1),1e-12); return F,m,c,(m==WMI),(m==GLM)&side_&(c[:,0]>.55)&(c[:,2]>-.24)&(c[:,2]<.90)&(c[:,1]>.93),(m==WMI)&side_&(c[:,0]>.55)&(c[:,2]>-.24)&(c[:,2]<.90)&(c[:,1]>.93)
PF={n:panes(n) for n in("car0","car1")}
def dup(nm,sel):   # the driver's window as its own moving glass
    i=B.names.index("car1"); a,b=B.vr[i]; F=PF["car1"][0][sel]; P_=np.concatenate(w.p)[a:b]; N_=np.concatenate(w.n)[a:b]; u_,inv=np.unique(F-a if F.min()>=a else F,return_inverse=True)
    with B.part(nm): w.add(P_[u_],N_[u_],np.zeros((len(u_),2)),inv.reshape(-1,3),w.mat("ffffff",GLASS,.02,wear=0,fr=0))
dup("win",PF["car1"][4])
RN_=500; RG0=np.linspace(-1,1,RN_); RG0=np.sign(RG0)*(np.abs(RG0)*.085+.915*np.abs(RG0)**6)*62; RF=gridF(RN_,RN_)
NX_=3600; _bi=[(i,j) for i in range(7) for j in range(7-i)]; _ix={k:n for n,k in enumerate(_bi)}; SUBW=np.array([[1-(i+j)/6,i/6,j/6] for i,j in _bi]); SUBF=np.array([[_ix[(i,j)],_ix[(i+1,j)],_ix[(i,j+1)]] for i in range(6) for j in range(6-i)]+[[_ix[(i+1,j)],_ix[(i+1,j+1)],_ix[(i,j+1)]] for i in range(5) for j in range(5-i)])
with B.part("river"): X,Z=np.meshgrid(FC[0]+RG0,FC[1]+RG0,indexing="ij"); w.add(np.stack([X,0*X,Z],-1),np.stack([0*X,0*X+1,0*X],-1),np.stack([X,Z],-1),RF,WM(),edge=np.zeros(X.size)); w.add(np.zeros((NX_*28,3))+np.array([0,-90,0]),np.zeros((NX_*28,3))+np.array([0,1,0]),np.zeros((NX_*28,2)),(SUBF[None]+np.arange(NX_)[:,None,None]*28).reshape(-1,3),WM(),edge=np.zeros(NX_*28))
PX,PZ=np.meshgrid(np.linspace(-.90,.90,110),np.linspace(-1.9,1.0,170),indexing="ij"); PFc=gridF(110,170)
with B.part("pool"): w.add(np.stack([PX,0*PX,PZ],-1),np.stack([0*PX,0*PX+1,0*PX],-1),np.stack([PX,PZ],-1),PFc,WM())
with B.part("duck"): duck((0,0,0),1.45)
with B.part("phone"): phone((0,0,0),np.eye(3),"00:41",1.)
with B.part("lampin"): w.lamp((-.55*KS,1.36*KS,.12*KS),.55,.22,"fff0dc",5,rot(75))
with B.part("fish"): fish3(w,(0,0,0),np.eye(3),.92)
with B.part("fishes"): [fish3(w,(g_[0],g_[1],g_[2]),rot(0,g_[3]),g_[4]) for g_ in((-1.6,.6,-2.2,8,.40),(1.4,1.1,-2.8,-14,.34),(.2,1.7,-3.4,12,.30))]
DR=Drops.make("drops",9500,3,w.mat("e6f7fb",PAINT,.12,wear=0,fr=0)); BU=Drops.make("bub",900,5,w.mat("dff4fa",PAINT,.04,wear=0,fr=0)); DB=Drops.make("deb",150,2,w.mat("6d675c",ROCK,.9,fr=0))
CN_=120; 
with B.part("crown"): a_=np.linspace(0,2*pi,241); w.grid(np.zeros((14,241,3))+np.array([0,-80,0])+np.random.default_rng(1).normal(0,.01,(14,241,3)),WM(),flip=True,edge=.10+.95*np.linspace(0,1,14)**1.3)
B.open(); CROWN_E=B.vr[B.ix["crown"]]
def use_car(nm,p,R,lv,li,win=0.):   # lv: world height of river, li: water height inside (world) or None
    B.put(nm,p,R,1.,spinw if nm=="car0" else None); F,m,c,wt,dg,dw=PF[nm]; y=(c@R.T*KS+p)[:,1]; keep=~wt|((y<lv+.0)&(True if li is None else y>li)&(R[1,1]>0)); keep&=~dg if nm=="car1" else True
    if win>.02: keep&=~dw
    if 16.5<TNOW[0]<25: keep&=~(wt&(c[:,2]>.30)&(np.abs(c[:,0])<.74))
    x,yy=B.tr[B.ix[nm]]; G=np.where(keep[:,None],F,0); B.f[x:yy]=G; B.nx[nm]=1
    if nm=="car1" and win<.97: B.put("win",p+R@np.array((-.02*win,-.40*win,.02*win))*KS,R)
WA=[0.]; _v=B.p0[slice(*B.vr[B.ix["car0"]])]/KS; WHL=[np.where((np.abs(_v[:,0])>.60)&(np.hypot(_v[:,2]-z_,_v[:,1]-.34)<.352))[0] for z_ in(1.33,-1.30)]
def spinw(q,n):
    q=q.copy(); n=n.copy(); ca,sa=cos(WA[0]),sin(WA[0])
    for i,z_ in zip(WHL,(1.33,-1.30)): y,z=q[i,1]-.34*KS,q[i,2]-z_*KS; q[i,1]=.34*KS+y*ca-z*sa; q[i,2]=z_*KS+y*sa+z*ca; y,z=n[i,1].copy(),n[i,2].copy(); n[i,1]=y*ca-z*sa; n[i,2]=y*sa+z*ca
    return q,n
SPQ=np.random.default_rng(2); NS=9500; SA=SPQ.uniform(0,2*pi,NS); SV=SPQ.uniform(.35,1.,NS)**.8; SU=SPQ.uniform(.35,1.12,NS); SR_=.0035+.022*SPQ.random(NS)**5; SB=SPQ.uniform(0,.38,NS); SG=SPQ.random(NS)
def do_splash(T,p,R):
    s=T-TE
    if s<0 or s>2.0: return
    f=R@(KS*np.array((0,.5,1.7))); e=ah(V0*.86*TE)+UD*1.9; q=s-SB; ok=q>0; vx,vz=np.cos(SA)*SV*2.6+UD[0]*1.7,np.sin(SA)*SV*2.6+UD[1]*1.7; vy=SU*6.1*(1.15-.55*SV); dr=1-np.exp(-q*.9); x=e[0]+np.cos(SA)*.75+UD[0]*SB*2.2+vx*dr/.9; z=e[1]+np.sin(SA)*.75+UD[1]*SB*2.2+vz*dr/.9; y=vy*q-4.9*q*q; ok&=y>-.02; DR.put(np.c_[x,y,z][ok],(SR_*np.clip(1.25-q*.35,.4,1))[ok])
    if False:
        a=np.linspace(0,2*pi,241); g=np.random.default_rng(6); e_=sum(np.sin(a*k_+g.uniform(0,6)+s*1.5)*v for k_,v in((3,.25),(7,.22),(13,.20),(23,.18),(41,.13))); hh=max(0,3.5*s-4.4*s*s)*1.05; r0=.85+1.5*s; tt=np.linspace(0,1,14)[:,None]; o=1+.38*tt**1.4; h=hh*(.60+.40*e_)*tt; cx,cz=e+UD*s*1.2; Q=np.stack([cx+r0*o*np.cos(a),h-.06,cz+r0*1.25*o*np.sin(a)],2); du=np.gradient(Q,axis=1); dv_=np.gradient(Q,axis=0); n=np.cross(du,dv_); n/=np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-6)
        if hh>.05: B.mesh("crown",Q,n)
def water_now(t,T,p,R,amp=.75,hole=True,wake=1.):
    X=FC[0]+RG0[:,None]+0*RG0[None]; Z=FC[1]+RG0[None]+0*RG0[:,None]; Y=waves(X,Z,t,amp); s=T-TE; fo=np.zeros_like(X)
    if s>0:
        e=ah(V0*.86*TE)+UD*1.5; r=np.hypot(X-e[0],Z-e[1])
        for c_,a0,w0 in((2.6,.26,.55),(1.9,.13,.45)): rr_=.9+c_*s; Y+=a0*math.exp(-s*.75)*np.exp(-((r-rr_)/(w0+.12*s))**2)*np.cos((r-rr_)*2.2)
        Y-=.55*math.exp(-s*4.5)*np.exp(-(r/1.3)**2)*S(s,0,.10); fo+=np.clip(1.5*math.exp(-s*.55)-np.abs(r-(1.0+1.35*s))*(.75/(1+.5*s)),0,.88)*S(s,0,.15)+np.clip(.8*math.exp(-s*.6)-r*.14,0,.7); fo=np.clip(fo-1.0*(1-S(s,-.02,.22)),0,1)
    q=(np.stack([X,0*X,Z],-1)-np.array([p[0],0,p[2]]))@R/KS; dh=np.maximum(np.abs(q[...,0])/1.12,np.abs(q[...,2])/2.35); near=np.clip(np.clip(1.32-dh,0,1)*(1 if T>TE else 0)*S(T,TE,TE+.4)-.5*(1-S(T,TE,TE+.22)),0,1); fo=np.maximum(fo,near*wake if wake>.3 else .42*(near>.93)*(wake>.05)); Y+=.030*np.sin(dh*16-t*7)*np.exp(-np.maximum(dh-1,0)*2.2)*(dh>1)*wake*(T>TE)
    dx=np.gradient(Y,axis=0)/np.gradient(RG0)[:,None]; dz=np.gradient(Y,axis=1)/np.gradient(RG0)[None]; n=np.stack([-dx,np.ones_like(Y),-dz],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); Pn=np.stack([X,Y,Z],-1); F=RF
    if hole and T>TE*.6: a=np.abs(q[...,0])<1.0; k_=(np.abs(q[...,0])<1.1)&(np.abs(q[...,2])<2.3); cand=k_.ravel()[RF].any(1); fq=RF[cand]; V_=Pn.reshape(-1,3); iv=np.zeros(len(V_),bool); uq=np.unique(fq); iv[uq]=inside((V_[uq]-p)@R/KS); cn=iv[fq].sum(1); ci=np.where(cand)[0]; bad=np.zeros(len(RF),bool); bad[ci[cn>0]]=1; st_=fq[(cn>0)&(cn<3)][:NX_]; F=RF[~bad]; eV=np.einsum('ab,fbk->fak',SUBW,V_[st_]).reshape(-1,3); eN=np.einsum('ab,fbk->fak',SUBW,n.reshape(-1,3)[st_]).reshape(-1,3); eO=np.einsum('ab,fb->fa',SUBW,fo.ravel()[st_]).ravel(); eF=(SUBF[None]+np.arange(len(st_))[:,None,None]*28).reshape(-1,3); eF=eF[~inside((eV[eF].mean(1)-p)@R/KS)]; F=np.concatenate([F,eF+len(V_)]); Pn=np.concatenate([V_,eV]); n=np.concatenate([n.reshape(-1,3),eN]); fo=np.concatenate([fo.ravel(),eO])
    B.mesh("river",Pn,n,F,fo)
def pool_now(t,p,R,li,zmax=.42):   # water inside, always level with the world
    X=p[0]+PX*KS*1.05; Z=p[2]+PZ*KS*1.05; Y=li+.010*np.sin(X*7+t*3.1)+.007*np.sin(Z*9-t*4.3)+.005*np.sin(X*15-Z*11+t*6); Q=np.stack([X,Y,Z],-1); L_=(Q.reshape(-1,3)[PFc].mean(1)-p)@R/KS; k_=inside(L_)&(L_[:,2]<zmax+.0); B.mesh("pool",Q,None,PFc[k_])
SCR=dict(turn=.2,mouth="shout",open=1,brow=1,lift=.8,eyes="wide",gaze=(.2,-.2),sweat=1,hl=(-.36,.26),hr=(.36,.26))
def wverts(sel):
    i=B.names.index("car1"); a,b=B.vr[i]; F=PF["car1"][0][sel]; F=F-a if F.min()>=a else F; return B.p0[a:b][np.unique(F)]/KS
_c=PF["car1"][2]; _g=PF["car1"][1]==GLM; WV1=wverts(PF["car1"][4]); WV2=wverts(_g&(_c[:,0]>.5)&(_c[:,2]<-.28)&(_c[:,2]>-1.0)&(_c[:,1]>.9)); WVA=wverts(PF["car1"][4]|(_g&(_c[:,0]>.5)&(_c[:,2]<-.28)&(_c[:,2]>-1.0)&(_c[:,1]>.9)))
def hull(c,p,R,V,off=(0,0,0)):
    q=(V+np.array(off))@R.T*KS+np.array(p)-c.eye; z=q@c.f; o=np.array([c.proj(tuple(v+c.eye),W,H)[:2] for v in q[::max(1,len(q)//900)]],"f4"); return cv2.convexHull(o.reshape(-1,1,2))[:,0],float(z.min())
OPEN=[None]   # screen mask of the window hole, for the side shots
def winmask(c,p,R,dep):
    h1,z1=hull(c,p,R,WV1); h2,z2=hull(c,p,R,WV2); m=np.zeros((H,W),"u1"); [cv2.fillPoly(m,[np.round(h).astype("i4")],255) for h in(h1,h2)]; oc=(((dep<min(z1,z2)-.07))*255).astype("u1"); oc=cv2.medianBlur(oc,2*(H//160)+1); n_,lb,st_,_=cv2.connectedComponentsWithStats((oc>127).astype('u1')); wf=np.bincount(lb.ravel(),weights=WET.ravel(),minlength=n_)/np.maximum(st_[:,4],1); ok=np.array([i>0 and (st_[i,1]+st_[i,3]>=H-2 or (wf[i]<.3 and st_[i,4]>H*W*.0015)) for i in range(n_)]); oc=(ok[lb]*255).astype('u1'); OPEN[0]=oc; m[oc>127]=0; return m,h1,h2
def glass(u,c,p,R,dep,win):   # the pane itself: tint, shine, rubber frame and a bright top edge that travels down
    m,h1,h2=winmask(c,p,R,dep); g1,_=hull(c,p,R,WV1,(-.02*win,-.42*win,.02*win)); o=u.copy(); a=W/1080; x0,y0=g1.min(0); x1,y1=g1.max(0); w_,h_=x1-x0,y1-y0
    def dr(k):
        def poly(q): k.new_path(); [k.line_to(float(x),float(y)) for x,y in q]; k.close_path()
        for q,on in((g1,1),(h2,0)):
            k.save(); poly(q); k.clip(); k.set_source_rgba(.62,.90,1,.20); k.paint(); qx0,qy0=q.min(0); qx1,qy1=q.max(0); ww,hh=qx1-qx0,qy1-qy0
            for f,wd_,al in((.16,.13,.34),(.34,.045,.30),(.74,.09,.22)): x=qx0+ww*f; k.new_path(); k.move_to(x+hh*.42,qy0); k.line_to(x+hh*.42+ww*wd_,qy0); k.line_to(x+ww*wd_,qy1); k.line_to(x,qy1); k.close_path(); k.set_source_rgba(1,1,1,al); k.fill()
            k.restore()
        poly(g1); k.set_line_join(cr.LINE_JOIN_ROUND); k.set_line_width(11*a); k.set_source_rgba(.10,.36,.44,.55+.35*min(1,win*6)); k.stroke_preserve(); k.set_line_width(6*a); k.set_source_rgba(.80,1,1,.55+.45*min(1,win*6)); k.stroke()
    sprite(o,dr,0,0,W,H); f=cv2.GaussianBlur(m,(0,0),.9*a+.3).astype("f4")[...,None]/255; r=u*(1-f)+o*f; r=np.ascontiguousarray(np.clip(r,0,255).astype("u1"))
    fr=np.zeros((H,W),"u1"); [cv2.polylines(fr,[np.round(q*8).astype("i4")],True,255,max(1,int(9*a)),cv2.LINE_AA,3) for q in(h1,h2)]; vis=cv2.dilate(m,np.ones((max(3,int(13*a)),)*2,"u1")); oc=OPEN[0]; fr=np.where(oc>127,0,fr); f=(fr.astype("f4")/255)[...,None]; return np.ascontiguousarray((r*(1-f)+np.array((22,20,26))*f).astype("u1"))
def wline(xx,y,k_,t): return y+k_*(.012*np.sin(xx/k_*14+t*4.1)+.008*np.sin(xx/k_*27-t*5.3))
def ang(c,p,R): a=c.proj(pt(p,R,(.37,.6,-.15)),W,H); b=c.proj(pt(p,R,(.37,1.2,-.15)),W,H); return math.atan2(b[0]-a[0],a[1]-b[1])
def driver(u,dep,c,p,R,d,who="hero",bias=.26,roof=True,light=(1.03,1.02,1.02),extra=0.,low=None,at=None,noocc=None,cut=None,mask=None):
    X,Y,k,Z=c.proj(drv(p,R,-.06) if at is None else at,W,H)
    if Z<.35: return
    D=dep
    if roof: D=dep.copy(); y=int(np.clip(c.proj(pt(p,R,(.37,1.46,.10)),W,H)[1],0,H)); D[:y]=np.minimum(D[:y],Z-9)
    if noocc is not None: y=int(np.clip(noocc,0,H)); D=D.copy(); D[:y]=9e3
    if cut is not None: yy,xx=np.mgrid[:H,:W].astype('f4'); D=np.where(yy<wline(xx,cut,k,TNOW[0]),9e3,-9).astype('f4')
    if DKP[0] is not None and (noocc is not None or cut is not None):
        x_,y_,k_,z_=c.proj(tuple(DKP[0]+np.array((0,.10,0))),W,H); yy,xx=np.ogrid[:H,:W]; q=(np.abs(dep-z_)<.16)&((xx-x_)**2+(yy-y_)**2<(.17*k_)**2); D=np.where(q,np.minimum(dep,D) if cut is not None else dep,D).astype('f4')
    if mask is not None: D=np.where(mask>0,9e3,-9).astype('f4')
    elif bias>.2 and ( 25.2<TNOW[0]<26.1): oc=(D<Z-bias).astype('u1'); oc2=cv2.morphologyEx(oc,cv2.MORPH_OPEN,np.ones((int(H/38),1),'u1')); D=np.where((oc>0)&(oc2==0),9e3,D).astype('f4'); yw=int(np.clip(c.proj(tuple(np.array(pt(p,R,(.80,0,-.05)))*np.array((1,0,1))+np.array((0,-.05,0))),W,H)[1],0,H)); D[:yw]=np.where(WET[:yw]>0,9e3,D[:yw]); yh=int(c.proj(pt(p,R,(.37,.765,-.10)),W,H)[1]) if TNOW[0]>25.62 else 99999; xa,xb=int(max(0,X-.30*k*SC)),int(max(0,X+.30*k*SC)); D[max(0,yh-int(.32*k*SC)):(yh if yh<99999 else 0),xa:xb]=9e3; D[max(0,yh):]=-9; oc=cv2.medianBlur(((D<Z-bias)*255).astype('u1'),2*(H//110)+1); D=np.where(oc>127,-9,9e3).astype('f4')
    man(u,D,c,drv(p,R,-.06) if at is None else at,spin(lap(d),np.clip(ang(c,p,R)*.8+extra,-.6,.6)),light=light,bias=bias)
    if cut is not None and cut<H+20:
        def rp_(q):
            xs=np.linspace(X-.27*k*SC,X+.27*k*SC,40)
            for dy,wd_,al in((.010,.020,.22),(0,.007,.75)):
                q.new_path(); [q.line_to(float(x),float(wline(x,cut,k,TNOW[0])+dy*k)) for x in xs]; g=cr.LinearGradient(xs[0],0,xs[-1],0); [g.add_color_stop_rgba(o,.80,.95,1,al*v) for o,v in((0,0),(.15,1),(.85,1),(1,0))]; q.set_source(g); q.set_line_width(wd_*k); q.set_line_cap(cr.LINE_CAP_ROUND); q.stroke()
        q0=u.copy(); sprite(u,rp_,0,0,W,H)
        if DKP[0] is not None: x_,y_,k_,z_=c.proj(tuple(DKP[0]+np.array((0,.10,0))),W,H); yy,xx=np.ogrid[:H,:W]; q=(np.abs(dep-z_)<.16)&((xx-x_)**2+(yy-y_)**2<(.17*k_)**2)&(z_<Z); u[q]=q0[q]
exec(open("shots_main.py").read())
