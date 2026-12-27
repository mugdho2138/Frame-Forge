# a whole bathtub, seen as a bathtub: rim, feet, tap, tiles, water to the top, the plug and its chain
wt=w.mat("f6f7f6",ro=.08,wear=0,fr=0); ch=w.mat("e2e6ea",STEEL,.10,1); bk=w.mat("1d1f24",CLOTH,.55,fr=0); WL,LL,YW=1.0,1.72,.86
from scipy.interpolate import PchipInterpolator as _P
_pr=np.array([(1.0,.0),(.70,.0),(.42,.01),(.24,.10),(.13,.36),(.07,.70),(.035,.95),(.0,1.03),(-.06,1.065),(-.125,1.04),(-.14,.98),(-.09,.92),(-.04,.70),(.05,.34),(.17,.05),(.30,-.07),(.60,-.11)]); _u=np.linspace(0,1,len(_pr)); _q=_P(_u,_pr)(np.linspace(0,1,150)); _a=np.linspace(0,2*pi,221); _se=lambda v:np.sign(v)*np.abs(v)**.86
w.grid(np.stack([(WL-_q[:,:1])*_se(np.cos(_a))[None],np.repeat(_q[:,1:],221,1),(LL-_q[:,:1])*_se(np.sin(_a))[None]],2),wt)
for sx in(-1,1):
    for sz in(-1,1): w.lathe([(.0,-.36),(.085,-.355),(.10,-.30),(.055,-.22),(.075,-.12),(.12,-.02),(.0,.02)],ch,30,c=(sx*.52,.0,sz*1.05))
def flo(k,A_,B_):
    n=12
    for i in range(n):
        for j in range(n): k.rectangle(i*A_/n,j*B_/n,A_/n,B_/n); k.set_source_rgba(*hx("e9e2d4" if (i+j)%2 else "2f8f9c")); k.fill()
    k.set_line_width(5); k.set_source_rgba(*hx("cfd6d4")); [(k.move_to(i*A_/n,0),k.line_to(i*A_/n,B_),k.move_to(0,i*B_/n),k.line_to(A_,i*B_/n)) for i in range(n+1)]; k.stroke()
w.sign((0,-.36,.2),8.4,8.4,flo,rot(-90),px=1400,wear=0,ro=.18)
[w.box((i*.40,-.16+j*.40,-3.1),(.388,.388,.05),w.mat("bfe0e2" if (i+j)%2 else "d6ecec",ro=.10,wear=0,fr=0),.010) for i in range(-9,10) for j in range(13)]
w.box((0,-.28,-3.04),(8,.18,.06),w.mat("ffffff",ro=.2,wear=0,fr=0),.02)
w.tube([(0,-.36,-2.05),(0,1.0,-2.05),(0,1.55,-2.05),(0,1.80,-1.93),(0,1.86,-1.72),(0,1.80,-1.52),(0,1.64,-1.46)],np.array([.05]*7),ch,22); w.lathe([(.0,0),(.065,.0),(.07,.05),(.05,.07),(.0,.07)],ch,28,c=(0,1.60,-1.46))
for sx in(-1,1): w.tube([(0,1.22,-2.05),(sx*.26,1.22,-2.05)],np.array([.03,.03]),ch,14); w.lathe([(.0,0),(.055,0),(.06,.05),(.0,.09)],ch,24,c=(sx*.27,1.22,-2.05)); [w.tube([(sx*.27-.10*cos(b_),1.30,-2.05-.10*sin(b_)),(sx*.27+.10*cos(b_),1.30,-2.05+.10*sin(b_))],np.array([.018,.018]),ch,10) for b_ in(.4,.4+pi/2)]
w.torus(.165,.020,ch,(0,.012,.30),rot(90),60,14)
with B.part("plug"): w.lathe([(.158,-.0),(.150,.040),(.122,.062),(.045,.070),(.040,.098),(.0,.102)],bk,50); w.torus(.028,.008,ch,(0,.122,0),None,24,10); [w.ball((.012*np.sin(i*.6),.155+i*.027,.02*np.sin(i*.35)),.0125,ch,10) for i in range(52)]
_r=np.linspace(0,1,120); _b=np.linspace(0,2*pi,200); BFc=gridF(120,200); _o=.052
X=(WL-_o)*_se(np.cos(_b))[None]*_r[:,None]; Z=(LL-_o)*_se(np.sin(_b))[None]*_r[:,None]
with B.part("wat"): w.add(np.stack([X,0*X+YW,Z],-1),np.stack([0*X,0*X+1,0*X],-1),np.stack([X,Z],-1),BFc,w.mat("2a8fa0",WATER,.02,wear=0,fr=0))
with B.part("duck"): duck((0,0,0),2.6)
w.lamp((-1.6,4.6,2.2),1.8,1.4,"fff4e6",15,rot(100)); w.lamp((2.6,3.4,2.4),1.2,1.2,"cfe6ff",9,rot(70,-30)); B.names.append("lamps"); q_=B._n(); B.vr.append((B.vr[-1][1],q_[0])); B.tr.append((B.tr[-1][1],q_[1])); B.open()
def frame(t):
    if not 28.9<=t<=31.2: return None
    st=S(t,29.5,29.75)*(.6+.4*sin((t-29.5)*2*pi*2.1))*(1-S(t,30.55,30.75)); B.put("lamps"); B.put("plug",(.004*sin(t*60)*st,.010*st,.30)); r=np.hypot(X-.01,Z-.30); H_=lambda x,z,rr:YW+.0045*np.sin(x*9+z*4+t*4)+.003*np.sin(x*15-z*13-t*6)+.007*(.3+st)*np.sin(rr*26-t*20)*np.exp(-rr*2.2); Y=H_(X,Z,r); e_=.004; dx=(H_(X+e_,Z,np.hypot(X+e_-.01,Z-.3))-Y)/e_; dz=(H_(X,Z+e_,np.hypot(X-.01,Z+e_-.3))-Y)/e_
    n=np.stack([-dx,np.ones_like(Y),-dz],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True); B.mesh("wat",np.stack([X,Y,Z],-1),n)
    dk=np.array((.44-.05*sin(t*.8),YW+.018+.006*sin(t*2.7),-.62)); B.put("duck",dk,rot(4*sin(t*2.1),50+9*sin(t*.7),5*sin(t*1.7))); water((.34,.08,.055),(.10,.50,.60),YW,.30)
    e,a,fv=path(t,[(28.9,dk+np.array((-.35,.55,.76)),dk+np.array((0,.10,0)),44),(29.12,dk+np.array((-.36,.85,1.05)),dk+np.array((-.06,.05,.05)),44),(29.62,(.95,3.95,3.75),(.02,.42,-.10),50),(30.55,(.70,3.80,3.55),(.02,.42,-.08),49),(30.95,dk+np.array((-.38,.80,.98)),dk+np.array((-.05,.06,.03)),44),(31.2,dk+np.array((-.35,.55,.76)),dk+np.array((0,.10,0)),44)]); c=Cam(tuple(e),tuple(a),fv,0,3.0); u,dep=show(c,t,look(sun=(.3,.85,.45),sc=(6,5.6,5)),.86,int(t*FPS)); up=.08*st
    al=S(t,29.55,29.8)*(1-S(t,30.5,30.7))
    if al>0:   # the water pushing down on the plug
        def arr(k):
            for i,(ox,oz) in enumerate(((-.30,.36),(.30,.36),(0,.62))):
                b=.05*sin(t*9+i); X0,Y0,kk,_=c.proj((ox*1.25,.80-b,oz+.02),W,H); X1,Y1,_,_=c.proj((ox*.55,.17-b,.30+(oz-.30)*.55),W,H); dx_,dy_=X1-X0,Y1-Y0; L_=math.hypot(dx_,dy_); k.save(); k.translate(X0,Y0); k.rotate(math.atan2(dy_,dx_)); h=.072*kk; k.move_to(0,-h*.5); k.line_to(L_-h*1.5,-h*.5); k.line_to(L_-h*1.5,-h*1.25); k.line_to(L_,0); k.line_to(L_-h*1.5,h*1.25); k.line_to(L_-h*1.5,h*.5); k.line_to(0,h*.5); k.close_path(); k.set_line_join(cr.LINE_JOIN_ROUND); k.set_source_rgba(.05,.35,.62,.9*al); k.set_line_width(h*.28); k.stroke_preserve(); k.set_source_rgba(.90,.98,1,.95*al); k.fill(); k.restore()
        sprite(u,arr,0,0,W,H)
    q0=(.004*sin(t*60)*st,1.56+up*.3,.30); q1=(-1.7,2.35+up,-1.3); fa=S(min((np.array(q)-c.eye)@c.f for q in(q0,q1)),1.7,2.5)
    if fa>0: v=u.copy(); finger(v,c,q0,q1,.066,.066); u=cv2.addWeighted(v,fa,u,1-fa,0) if fa<1 else v
    return u
