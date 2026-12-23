"""An English valley: the farm, six thousand oaks with a heart left open between them, and the hill it points to. """
import sys; from pathlib import Path as _P; _H=_P(__file__).resolve().parent; sys.path[:0]=[str(_H.parents[2]),str(_H)]
from math import pi,sin,cos
import numpy as np
from matplotlib.path import Path as Poly
from stickman.geom import Shape,Solid,LAYER,lin,mat,STRIDE
R=np.random.default_rng
class Big(Solid):
    def cells(self,size=20.0): return super().cells(size)
GROWN={}
def finish(s):
    """The mesh, with the feet and phases of the things that grow."""
    b=Big(np.concatenate(s.v),np.concatenate(s.f)); q=GROWN.pop(id(s),None)
    if q:
        g=np.zeros((len(b.v),4),"f4"); at=np.r_[0,np.cumsum([len(x) for x in s.v])]
        for i,a in q: g[at[i]:at[i+1]]=a
        b.grow=g
    return b
# ---- the heart ----------------------------------------------------------------------------------------------------
K=1.95
def heart(k=K,n=400):
    t=np.linspace(0,2*pi,n,endpoint=False); return np.c_[16*np.sin(t)**3*k,(13*np.cos(t)-5*np.cos(2*t)-2*np.cos(3*t)-np.cos(4*t))*k]
EDGE=heart(); HP=Poly(EDGE); TIP=EDGE[:,1].min(); FIELD=(-60,60,-62,58)     # tip looks along -z, to the hill
HILL=(0.0,-372.0,118.0); HOME=(-24.0,-262.0)
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def _n(x,z,f,seed):
    r=R(seed); a=r.uniform(0,2*pi,(7,2)); y=0
    for i in range(7): d=a[i,0]; y=y+np.sin((x*np.cos(d)+z*np.sin(d))*f*(1+.23*i)+a[i,1])/(1+.35*i)
    return y/3.2
def ridged(x,z,f,seed): return 1-np.abs(_n(x+9*_n(x,z,f*1.7,seed+5),z,f,seed))*1.7
def water_x(z): return 27+6*np.sin((np.asarray(z)+250)*.045)+.10*np.clip(np.asarray(z)+262,0,200)*np.cos(np.asarray(z)*.02)
def mount(x,z):
    """The mountain: ledges and cliffs, a bed for the stream and a shelf for the house."""
    dx=(x-HILL[0])/118; dz=(z-HILL[1])/np.where(z>HILL[1],98,150); r=np.sqrt(dx*dx+dz*dz); h=HILL[2]*np.clip(1-r,0,1.2)**1.12
    env=ss(1.25,.75,r); h=h+env*(21*ridged(x,z,.024,1)+9*ridged(x,z,.060,2)+4*_n(x,z,.13,3)+1.5*_n(x,z,.31,4))-env*14
    h=np.maximum(h,0); w_=.75*_n(x,z,.018,6)+.30*_n(x,z,.05,7)                                                       # broken ledges that rise and run out
    for k,m in((23.0,.62),(6.1,.42)):
        f=h/k+w_*(1 if k>9 else 2); b=np.floor(f); q=f-b; st=(b+ss(.36,.84,q)-w_*(1 if k>9 else 2))*k; mx=m*ss(5,22,h)*np.clip(.65+.7*_n(x,z,.028,8+int(k)),0,1); h=h*(1-mx)+st*mx
    d=np.hypot((x-HOME[0])/1.25,z-HOME[1]); s_=ss(46,17,d)**1.5; h=h*(1-s_)+25.0*s_                                      # the shelf
    w=np.exp(-((x-water_x(z))/4.2)**2)*ss(-395,-372,z)*ss(-120,-170,z); return h-3.0*w*ss(1,8,h)
def far(x,z):
    e=ss(-455,-560,z); a=ss(150,330,np.abs(x))*ss(-150,-330,z); return e*(120+105*ridged(x,z,.0088,11)+34*ridged(x,z,.026,12))+a*(1-e)*(38+42*ridged(x,z,.013,14))
def bank(x,z): return 15*ss(79,112,z-4.5*np.sin(x*.022))*(1+.35*_n(x,z,.06,21))
def ground(x,z):
    x,z=np.asarray(x,float),np.asarray(z,float)
    d=np.maximum(np.maximum(np.abs(x)-115,0),np.maximum(np.maximum(-z-72,z-95),0)); k=ss(0,120,d)*ss(-190,-130,z)
    roll=5.5*np.sin(x*.013+1)*np.cos(z*.011)+3.2*np.sin(x*.029-z*.017)
    return k*roll+mount(x,z)+far(x,z)+bank(x,z)
def clear(x,z,pad=0):
    """Where no tree stands: the heart and the track that leaves its tip."""
    p=np.c_[x,z]; inside=Poly(heart(K*(1+pad/28.0))).contains_points(p); return inside|((np.abs(x)<4.3+pad*.6)&(z<TIP+4))
# ---- instancing: one small mesh copied many times with its own size, turn and shade ---------------------------------
def tile(s,shape,pos,scale,yaw,tint,sky=None,grow=None):
    """grow=(channel, phase of each copy) lets the copies rise from the ground while the film runs."""
    v,f=np.concatenate(shape.v).astype("f4"),np.concatenate(shape.f); pos,scale,yaw,tint=(np.asarray(q_,"f4") for q_ in(pos,scale,yaw,tint)); n,m=len(pos),len(v)
    if not n: return
    c,q=np.cos(yaw)[:,None],np.sin(yaw)[:,None]; sc=np.asarray(scale,"f4").reshape(n,-1)*np.ones((1,3),"f4")
    out=np.repeat(v[None],n,0); x,y,z=(v[:,i][None]*sc[:,i:i+1] for i in range(3))
    out[:,:,0]=x*c+z*q+pos[:,0:1]; out[:,:,1]=y+pos[:,1:2]; out[:,:,2]=-x*q+z*c+pos[:,2:3]
    a,b=v[:,3][None],v[:,5][None]; out[:,:,3]=a*c+b*q; out[:,:,5]=-a*q+b*c
    out[:,:,8:11]*=np.asarray(tint)[:,None,:]
    if sky is not None: out[:,:,11]*=np.asarray(sky)[:,None]
    if grow is not None: GROWN.setdefault(id(s),[]).append((len(s.v),np.repeat(np.c_[pos,grow[0]*1000+np.asarray(grow[1],float)],m,0).astype("f4")))
    s.v.append(out.reshape(-1,STRIDE).astype("f4")); s.f.append((f[None]+np.arange(n)[:,None,None]*m).reshape(-1,3)+s.n); s.n+=n*m
def ico(sub=1):
    t=(1+5**.5)/2; v=[(-1,t,0),(1,t,0),(-1,-t,0),(1,-t,0),(0,-1,t),(0,1,t),(0,-1,-t),(0,1,-t),(t,0,-1),(t,0,1),(-t,0,-1),(-t,0,1)]
    f=[(0,11,5),(0,5,1),(0,1,7),(0,7,10),(0,10,11),(1,5,9),(5,11,4),(11,10,2),(10,7,6),(7,1,8),(3,9,4),(3,4,2),(3,2,6),(3,6,8),(3,8,9),(4,9,5),(2,4,11),(6,2,10),(8,6,7),(9,8,1)]
    v=[np.array(a)/np.linalg.norm(a) for a in v]
    for _ in range(sub):
        g,c=[],{}
        def mid(a,b):
            k=(min(a,b),max(a,b))
            if k not in c: m=v[a]+v[b]; v.append(m/np.linalg.norm(m)); c[k]=len(v)-1
            return c[k]
        for a,b,d in f: x,y,z=mid(a,b),mid(b,d),mid(d,a); g+=[(a,x,z),(b,y,x),(d,z,y),(x,y,z)]
        f=g
    return np.array(v),np.array(f)
def blob(s,p,r,c,seed=0,sub=1,rough=.16,layer="foliage",lo=.25,tilek=.62):
    """A crown: round, a little lumpy, dark underneath."""
    v,f=ico(sub); k=1+rough*(np.sin(v[:,0]*5+seed)*np.sin(v[:,1]*4+seed*2)+np.sin(v[:,2]*6+seed*3)*.6); q=v*k[:,None]*np.asarray(r)+np.asarray(p,float)
    i=len(s.v); s.add(q,v/np.asarray(r),np.c_[np.arctan2(v[:,2],v[:,0]+1e-6)*np.mean(np.asarray(r))*1.0+seed*.37,q[:,1]*1.15+seed*.21]*tilek,f,c,layer); s.v[i][:,11]=lo+(1-lo)*np.clip(v[:,1]*.55+.55,0,1); return s
def cards(s,p,r,n,c,seed,size=.75,up=.35,mid=None):
    """Sprays of leaves around a point. Their light follows the round crown, so the tree reads as one soft mass."""
    g=R(seed); r=np.asarray(r,float); q=np.asarray(p,float); P=[];N=[];T=[];C=[];S=[]; mid=q if mid is None else np.asarray(mid,float); c0=np.array(lin(c) if isinstance(c,str) else c)
    for i in range(n):
        y=1-2*(i+.5)/n; a=i*2.39996+seed; u=np.array([(1-y*y)**.5*cos(a),y*.92+.10,(1-y*y)**.5*sin(a)]); w=q+u*r*g.uniform(.88,1.06); m=w-mid; m=m/max(1e-6,np.linalg.norm(m))*.65+u*.55+(0,.22,0)
        b,t=g.uniform(0,pi),g.uniform(-.95,.95); k=size*g.uniform(.78,1.25); U=np.array([cos(b),0,sin(b)])*k; V=np.array([-sin(b)*sin(t),cos(t),cos(b)*sin(t)])*k
        if u[1]>.45: V=np.array([-sin(b),g.uniform(-.35,.35),cos(b)])*k                                              # the top is closed from above
        P+=[w-U/2-V/2,w+U/2-V/2,w+U/2+V/2,w-U/2+V/2]; N+=[m]*4; T+=[(0,0),(1,0),(1,1),(0,1)]; l=.52+.48*np.clip(m[1]*.7+.4,0,1); C+=[c0*g.uniform(.82,1.22)*np.array([g.uniform(.92,1.16),1,g.uniform(.85,1.05)])]*4; S+=[l]*4
    f=np.arange(n)[:,None]*4; f=np.concatenate([f+[0,1,2],f+[0,2,3]]); j=len(s.v); s.add(P,N,T,f,np.array(C),"leaf"); s.v[j][:,11]=S; return s
def leafy(s,p,r,n,c,seed,size,mid):
    """Small sprays that lie on a lobe like tiles, tipped outward at random: a full round crown, no flat plates."""
    g=R(seed); q=np.asarray(p,float); r=np.asarray(r,float); i=np.arange(n); y=1-1.72*(i+.5)/n; a=i*2.39996+seed; u=np.c_[np.sqrt(1-y*y)*np.cos(a),y,np.sqrt(1-y*y)*np.sin(a)]
    w=q+u*r*g.uniform(.90,1.10,(n,1)); m=w-np.asarray(mid,float); m/=np.linalg.norm(m,axis=1)[:,None]; m=.50*m+.62*u+(0,.16,0); m/=np.linalg.norm(m,axis=1)[:,None]
    o=u+g.normal(0,.42,(n,3)); o/=np.linalg.norm(o,axis=1)[:,None]; U=np.cross(o,g.normal(size=(n,3))); U/=np.linalg.norm(U,axis=1)[:,None]; V=np.cross(o,U); k=(size*g.uniform(.8,1.25,n))[:,None]/2; U,V=U*k,V*k
    P=np.stack([w-U-V,w+U-V,w+U+V,w-U+V],1).reshape(-1,3); T=np.tile([(0,0),(1,0),(1,1),(0,1)],(n,1)); f=i[:,None]*4; f=np.concatenate([f+[0,1,2],f+[0,2,3]])
    l=.40+.60*np.clip(m[:,1]*.62+.45,0,1); C=np.array(lin(c))*g.uniform(.80,1.25,(n,1))*np.c_[g.uniform(.88,1.22,n),np.ones(n),g.uniform(.8,1.05,n)]; j=len(s.v); s.add(P,np.repeat(m,4,0),T,f,np.repeat(C,4,0),"leaf"); s.v[j][:,11]=np.repeat(l,4); return s
def oak(level,seed):
    """level -1 is seen only from high above, 0 from far away, 1 from some steps, 2 from beside it."""
    if level<0:
        s=Shape(); g=R(seed+50); s.tube([(0,-.1,0),(0,1.9,0)],(.16,.10),"6b5642","bark",n=4); mid=np.array((0,2.3,0))
        for i,(x,y,z,r) in enumerate([(cos(i*2.094+seed)*.62,2.42+g.uniform(-.1,.15),sin(i*2.094+seed)*.62,.80) for i in range(3)]+[(0,2.95,0,.78)]):
            blob(s,(x,y,z),np.array((1,.86,1))*r,"4a8233",i+seed*2.3,1,.22,lo=.30+.2*(i==3)); leafy(s,(x,y,z),np.array((1,.86,1))*r*1.05,8,"4f8f34",seed*40+i,.82,mid)
        return s
    s=Shape(); g=R(seed+50); top=np.array((g.normal(0,.10),1.75,g.normal(0,.1))); q=[(0,0,0),(g.normal(0,.05),.8,g.normal(0,.05)),top]
    s.tube([(0,-.1,0)]+q,(.24,.17,.12,.09) if level else (.17,.15,.10,.08),"6b5642","bark",n=(5,8,12)[level]); mid=np.array((0,2.45,0))
    n1=7 if level else 4; L=[(cos(i*2*pi/n1+seed)*.78,2.22+g.uniform(-.18,.22),sin(i*2*pi/n1+seed)*.78,.60) for i in range(n1)]+[(cos(i*2*pi/4+seed*2)*.46,2.88+g.uniform(-.1,.14),sin(i*2*pi/4+seed*2)*.46,.56) for i in range(4 if level else 2)]+[(g.normal(0,.08),3.30,g.normal(0,.08),.50),(0,2.35,0,.78)]
    if level:
        for i in range(6):
            a=i*1.05+seed; e=top+(cos(a)*.85,.45+g.uniform(0,.4),sin(a)*.85); s.tube([top-(0,.5,0),(top+e)/2+(0,-.08,0),e],(.075,.05,.02),"6b5642","bark",n=5)
    if level==2:
        for i in range(5): a=i*1.26+seed; s.tube([(cos(a)*.08,.30,sin(a)*.08),(cos(a)*.28,.05,sin(a)*.28),(cos(a)*.52,-.06,sin(a)*.52)],(.10,.065,.02),"6b5642","bark",n=6)
    for i,(x,y,z,r) in enumerate(L):
        rr=np.array((1,.86,1))*r*g.uniform(.90,1.10); hi=(y-2.0)/1.4; blob(s,(x,y,z),rr*(.93 if level else 1.10),("2b5222" if level else ("3f742c" if hi<.4 else "4f8a35")),i+seed*2.3,2 if level==2 else 1,.10 if level else .20,lo=.20+.25*max(0,hi))
        if i<len(L)-1: leafy(s,(x,y,z),rr*(1.02 if level else 1.16),(11,44,105)[level],"4f8f34",seed*40+i,(.80,.46,.31)[level],mid)
    return s
def sapling(seed):
    s=Shape(); g=R(seed); s.tube([(0,0,0),(.01,.5,0),(.03,1.05,.01)],(.022,.018,.008),"7a6048","bark",n=4); s.lathe([(.055,0),(.055,.46)],"d9d2b8","cloth",n=6); s.box((.10,.36,0),(.03,.72,.03),"b08a5a","wood")
    cards(s,(.02,.95,0),(.20,.28,.20),9,"7fb548",seed,.34); return s
def bands(z,cols,edges=(41,17,-10),soft=4.0):
    """Spring, summer, autumn and winter lying one behind the other."""
    c=np.array(cols,float); out=np.repeat(c[:1],len(z),0)
    for e,q in zip(edges,c[1:]): k=ss(-soft,soft,e-z+3*np.sin(z*3.1))[:,None]; out=out*(1-k)+q*k
    return out
def forest(s,g=1.0,rich=lambda x,z:np.zeros(len(x),bool),season="summer",n=6000,seed=3,skip=None,k=1.0,grow=None,hide=None):
    """Exactly n oaks. g is their age, 0 to 1."""
    r=R(seed); x0,x1,z0,z1=FIELD; st=1.30; X,Z=np.meshgrid(np.arange(x0,x1,st),np.arange(z0,z1,st)); X=X.ravel()+r.uniform(-.40,.40,X.size); Z=Z.ravel()+r.uniform(-.40,.40,Z.size)
    ok=~clear(X,Z,1.0); X,Z=X[ok],Z[ok]
    keep=np.sort(r.permutation(len(X))[:n]); X,Z=X[keep],Z[keep]; assert len(X)==n,len(X)
    P=np.c_[X,ground(X,Z),Z]
    ph=None if grow is None else np.asarray(grow(X,Z),float)
    if skip is not None:
        q=~skip(X,Z); P,X,Z=P[q],X[q],Z[q]; n=len(X)
        if ph is not None: ph=ph[q]
    GR=lambda i: None if ph is None else (1,ph[i])          # the camera looks from here
    if hide is not None: P[hide(X,Z),1]-=90   # a way for the camera; all other trees stay as they are
    yaw=r.uniform(0,2*pi,n); u=r.random(n)
    if season=="summer": t=np.c_[.78+.42*u,.82+.32*u,.72+.34*r.random(n)]
    elif season=="spring": t=np.c_[1.05+.45*u,1.02+.26*u,.85+.25*u]
    elif season=="autumn": t=np.c_[3.6+3.0*u,1.0+.85*(1-u),.5+.25*r.random(n)]
    elif season=="year": t=bands(Z,((2.15,1.46,1.55),(.80,.86,.88),(9.0,1.25,.45),(11.5,4.7,30.0)))*(.84+.32*u)[:,None]*np.c_[np.ones(n),1+.5*(r.random(n)-.4)*((Z<17)&(Z>-10)),np.ones(n)]
    else: t=np.c_[4.6+.5*u,2.7+.3*u,7.0+.8*u]                                   # frost on the crowns
    if g<.15:
        for q_ in range(4): i=np.arange(n)%4==q_; tile(s,sapling(q_),P[i],k*(.75+.5*u[i])[:,None],yaw[i],t[i],grow=GR(i))
        return P
    size=(.30+1.42*g)*(.84+.34*r.random(n)); near=np.asarray(rich(X,Z)).astype(int); w_=r.random(n)<.12; t[w_]*=np.array((1.22,1.08,.85))
    for lv in (-1,0,1,2):
        for q_ in range(5): i=(np.arange(n)%5==q_)&(near==lv); tile(s,oak(lv,q_),P[i],size[i][:,None],yaw[i],t[i],grow=GR(i))
    return P
# ---- the land -------------------------------------------------------------------------------------------------------
ROADZ=72.0
def road_z(x): return ROADZ+4.5*np.sin(np.asarray(x)*.022)+.0009*np.asarray(x)**2
PAL=["5f8f42","76a048","4f8040","a3a552","d8b838","6f9a4c","947650","5a8c44","83a856","b8a45e"]
def pine(seed):
    s=Shape(); g=R(seed); s.tube([(0,0,0),(0,1.1,0),(0,4.4,0)],(.13,.10,.02),"5a4636","bark",n=6)
    for i in range(7):
        y=.85+.56*i; r=1.28*(1-i/8.2); n=11; a=np.arange(n)*2*pi/n+i*.4; zz=np.where(np.arange(n)%2==0,1.0,.66)*g.uniform(.9,1.1,n)
        top=np.c_[.04*np.cos(a),np.full(n,y+.95),.04*np.sin(a)]; midr=np.c_[np.cos(a)*r*.52*(.5+.5*zz),np.full(n,y+.40),np.sin(a)*r*.52*(.5+.5*zz)]; low=np.c_[np.cos(a)*r*zz,y-.10-.10*zz,np.sin(a)*r*zz]
        k=len(s.v); s.grid([top,midr,low],("2f5f3c","356a41","3c7446")[i%3],"foliage",closed=True); s.v[k][:,11]=np.repeat((.85,.6,.38),len(s.v[k])//3)
    return s
def boulder(seed):
    v,f=ico(2); g=R(seed); d=g.normal(size=(9,3)); d/=np.linalg.norm(d,axis=1)[:,None]; k=np.min(np.clip(.58+.30*g.random(9),0,1)[None]/np.maximum(v@d.T,1e-3),axis=1); q=v*np.minimum(k,1)[:,None]*(1,.72,.9); s=Shape(); n=q/np.linalg.norm(q,axis=1)[:,None]; s.add(q,n,q[:,:2],f,"77716c","rock"); s.v[-1][:,11]=.45+.55*np.clip(v[:,1]+.4,0,1); return s
def land(s,season="summer",canopy=1.0,gold=False,turf=None):
    r=R(11); f=np.arange
    ax=np.r_[f(-560,-200,8.),f(-200,-110,3.0),f(-110,110,1.35),f(110,200,3.0),f(200,561,8.)]; az=np.r_[f(-850,-500,7.),f(-500,-400,3.0),f(-400,-176,1.35),f(-176,-78,4.5),f(-78,92,1.6),f(92,140,3.),f(140,330,9.)]
    X,Z=np.meshgrid(ax,az,indexing="ij"); Y=ground(X,Z); e=.9; from scipy.ndimage import gaussian_filter as GF; k_=np.maximum(ss(-470,-510,Z),ss(195,215,np.abs(X))); Y=Y*(1-k_)+GF(Y,1.6)*k_; N=np.dstack([ground(X-e,Z)-ground(X+e,Z),np.full(X.shape,2*e),ground(X,Z-e)-ground(X,Z+e)]); N/=np.linalg.norm(N,axis=2)[...,None]
    C=np.zeros((*X.shape,3)); L=np.full(X.shape,float(LAYER["grass"])); L_=lambda c:np.array(lin(c)); var=.5+.5*_n(X,Z,.035,31)
    C[:]=L_("5f9142")*(1-var[...,None])+L_("86ab4a")*var[...,None]
    # a few meadows and gold fields in the valley, none on the mountain
    i=np.floor((X+18*np.sin(Z*.016))/86).astype(int); j=np.floor((Z+14*np.sin(X*.013)+40)/72).astype(int); h=((i*73856093)^(j*19349663))%len(PAL); val=(Z>-150)&(Z<100)&(np.abs(X)>120); pal=np.array([L_(c) for c in PAL]); C[val]=pal[h][val]
    home=(X>-132)&(X<118)&(Z>-74)&(Z<100); C[home]=(L_("5f8f40")*(1-var[...,None])+L_("76a24a")*var[...,None])[home]
    # rock where it is steep, flowers and heather on the ledges, snow far up
    slope=N[...,1]; hi=(Z<-150); ro=(.5+.5*_n(X,Z,.05,34))[...,None]; st=(.5+.5*np.sin(Y*.95+2.2*_n(X,Z,.03,36)+.05*X))[...,None]; rk=hi&(slope<.76)
    rc=(L_("62636c")*(1-ro)+L_("8f7a5e")*ro)*(.62+.50*st)*(1-.25*ss(.2,.7,_n(X,Z,.09,37))[...,None]); g_=ss(.55,.76,slope+.09*_n(X,Z,.12,33))[...,None]
    gr=C*.86; far_=ss(24,46,np.hypot(X-HOME[0],Z-HOME[1]))[...,None]; he=far_*ss(.25,.55,_n(X,Z,.055,35))[...,None]*(Y>14)[...,None]; gr=gr*(1-.55*he)+L_("94609c")*.55*he; go=far_*ss(.45,.70,_n(X,Z,.07,38))[...,None]*(Y>6)[...,None]; gr=gr*(1-.4*go)+L_("d2a52e")*.4*go
    from scipy.ndimage import gaussian_filter as GF
    cav=np.clip((Y-GF(Y,2.2))/1.5,-1,1)*.45+np.clip((Y-GF(Y,7))/6,-1,1)*.35; cav=np.where(Z<-480,cav*.6,cav)[...,None]; rc=rc*(1+cav)**1.5; gr=gr*(1+.6*cav)
    C[hi]=(rc*(1-g_)+gr*g_)[hi]; L[hi]=LAYER["rock"]
    back=ss(-490,-540,Z)[...,None]; C=C*(1-back)+back*((L_("46506a")*(1-ro)+L_("5f6076")*ro)*(.72+.40*st)*(1+cav)*(1-g_)+L_("4a6e55")*g_)
    sn=back[...,0]*ss(-9,9,Y-192-26*_n(X,Z,.022,36)-9*_n(X,Z,.08,39))*ss(.34,.56,slope); C=C*(1-sn[...,None])+L_("f4f7fd")*1.25*sn[...,None]; L[sn>.6]=0
    inside=HP.contains_points(np.c_[X.ravel(),Z.ravel()]).reshape(X.shape); C[inside]=L_("6d9c44")
    if gold: q=r.random(X.shape)[inside][:,None]; C[inside]=(L_("ffc414")*(1-q)+L_("ffe23c")*q)*1.25
    if turf: q=1-ss(turf[2],turf[2]+5,np.hypot(X-turf[0],Z-turf[1]))[...,None]; C=np.where(inside[...,None],C*(1-q)+L_("5f9440")*q,C)
    tr=(np.hypot(X,Z+4)<3.0)|((np.abs(X)<1.0)&(Z<-4)&(Z>-62)); C[tr&(Z>TIP-32)]=L_("a9c86a")
    wood=(X>FIELD[0]-1)&(X<FIELD[1]+1)&(Z>FIELD[2]-1)&(Z<FIELD[3]+1)&~clear(X.ravel(),Z.ravel(),.4).reshape(X.shape); sky=np.ones(X.shape); sky[hi]=.72+.28*slope[hi]
    if canopy>.2: C[wood]=L_("4a4628"); sky[wood]=.42
    wd=np.abs(X-water_x(Z)); C[(wd<5.5)&hi&(Z<-170)&(Y>.5)]*=.72
    if season in("winter","year"):
        w_=(Z<8) if season=="year" else np.ones(X.shape,bool); w_=w_&~(rk&(slope<.62)); C[w_]=C[w_]*.05+L_("eef2f8")*.95
    if season=="year": q=ss(20,30,Z)[...,None]; C=np.where(((Z>=8)&(Z<42))[...,None],C*np.array((1.7,.85,.6))*(1-q)+C*q,C)
    if season=="autumn": C=C*np.array([1.22,.96,.8])
    if season=="grey": C=C*np.array([.9,.86,.9])
    C*=(.94+.12*r.random(X.shape))[...,None]
    a,b=X.shape; q=(np.arange(a-1)[:,None]*b+np.arange(b-1)).ravel(); f=np.concatenate([np.stack([q,q+b,q+b+1],1),np.stack([q,q+b+1,q+1],1)])
    k=len(s.v); s.add(np.dstack([X,Y,Z]).reshape(-1,3),N.reshape(-1,3),(np.dstack([X+.3*Z,Z-.3*X])/7.7).reshape(-1,2),f,C.reshape(-1,3),"grass"); s.v[k][:,11]=sky.ravel(); s.v[k][:,12]=L.ravel()
    white=season in("winter","year"); wt=np.array([5.5,2.7,15.]) if white else 1
    pts=[(ii*86-18*np.sin(t*.016),t) for ii in range(-7,8) for t in np.arange(-150,320,2.6)]+[(t,jj*72-40-14*np.sin(t*.013)) for jj in range(-1,6) for t in np.arange(-560,560,2.6)]
    p=np.array(pts)+r.normal(0,.35,(len(pts),2)); ok=~((p[:,0]>-136)&(p[:,0]<122)&(p[:,1]>-78)&(p[:,1]<125))&(np.abs(p[:,1]-road_z(p[:,0]))>5)&(p[:,1]>-150)&~((np.abs(p[:,0]-water_x(p[:,1]))<13)&(p[:,1]<-60)&(p[:,1]>-155)); p=p[ok]
    hb=blob(Shape(),(0,.75,0),(1.8,1.25,1.4),"4a7834",1,1,.2); u=r.random(len(p)); tile(s,hb,np.c_[p[:,0],ground(*p.T),p[:,1]],(.8+.5*u)[:,None],r.uniform(0,6,len(p)),np.c_[.8+.4*u,.8+.3*u,.8+.2*u]*wt)
    q=np.r_[p[r.random(len(p))<.08],np.c_[r.uniform(-500,500,330),r.uniform(-175,300,330)]]; ok=~((q[:,0]>-128)&(q[:,0]<112)&(q[:,1]>-90)&(q[:,1]<100))&(np.abs(q[:,1]-road_z(q[:,0]))>6)&~((np.abs(q[:,0])<34)&(q[:,1]<0))&(np.abs(q[:,0]-water_x(q[:,1]))>9); q=q[ok]; u=r.random(len(q))
    for k_ in range(3): i_=np.arange(len(q))%3==k_; tile(s,oak(0,k_+7),np.c_[q[:,0],ground(*q.T),q[:,1]][i_],(1.7+1.3*u[i_])[:,None],6*u[i_],(np.c_[.75+.45*u,.85+.25*u,.7+.3*u]*wt)[i_])
    # pines on the ledges, boulders under the cliffs
    q=np.c_[r.uniform(-230,230,8200),r.uniform(-440,-165,8200)]; y=ground(*q.T); sl=1/np.sqrt(1+((ground(q[:,0]+1,q[:,1])-y)**2+(ground(q[:,0],q[:,1]+1)-y)**2)); dens=_n(q[:,0],q[:,1],.045,41)+.55-y/115
    ok=(sl>.74)&(dens>r.uniform(-.2,1.0,len(q)))&(np.abs(q[:,0]-water_x(q[:,1]))>7)&(np.hypot((q[:,0]-HOME[0])/1.35,q[:,1]-HOME[1])>19)&(y>1.0)&~((np.abs(q[:,0]-HOME[0]-2)<15)&(q[:,1]>HOME[1])); q,y=q[ok],y[ok]; u=r.random(len(q))
    for k_ in range(4): i_=np.arange(len(q))%4==k_; tile(s,pine(k_),np.c_[q[:,0],y-.2,q[:,1]][i_],np.c_[1.15+.9*u,1.4+1.3*u,1.15+.9*u][i_],6*u[i_],(np.c_[.85+.35*u,.9+.25*u,.85+.25*u]*(np.array([3,2.2,3]) if white else 1))[i_])
    q=np.c_[r.uniform(-190,190,420),r.uniform(-420,-180,420)]; y=ground(*q.T); ok=(y>3)&(np.hypot((q[:,0]-HOME[0])/1.3,q[:,1]-HOME[1])>17); q,y=q[ok],y[ok]; z_=np.arange(-385,-150,2.1); q=np.r_[q,np.c_[water_x(z_)+np.where(np.arange(len(z_))%2,1,-1)*r.uniform(4.0,6.2,len(z_)),z_]]; y=ground(*q.T); u=r.random(len(q))
    for k_ in range(4): i_=np.arange(len(q))%4==k_; tile(s,boulder(k_),np.c_[q[:,0],y+.1,q[:,1]][i_],(.5+2.3*u**3)[i_][:,None],6*u[i_],(np.c_[.85+.3*u,.85+.28*u,.85+.25*u])[i_])
    water(s); track(s); janet_home(s,white)
TRACK=np.array([(0,-6.4),(0,-40),(0,-64),(-5,-95),(-22,-128),(-48,-160),(-64,-194),(-62,-226),(-46,-246),(-30,-249.5),(-23.6,-252)],float)
def track(s):
    """The footpath: from the chair, out through the tip of the heart, over the fields and up to Janet's gate."""
    from scipy.interpolate import PchipInterpolator as I
    l=np.r_[0,np.cumsum(np.hypot(*np.diff(TRACK,axis=0).T))]; t=np.arange(0,l[-1],.7); x,z=I(l,TRACK[:,0])(t),I(l,TRACK[:,1])(t); d=np.c_[np.gradient(x),np.gradient(z)]; d/=np.linalg.norm(d,axis=1)[:,None]; r=R(2); w=np.linspace(-1,1,7); W=(.66+.5*ss(-40,-70,z))*(1+.08*np.sin(t*1.3))
    X=x[:,None]-d[:,1:]*w*W[:,None]; Z=z[:,None]+d[:,:1]*w*W[:,None]; Y=ground(X,Z)+.16+.55*ss(-150,-175,Z)-.06*w**2; k=len(s.v); s.grid(np.dstack([X,Y,Z]),"ffffff","dirt",tile=2,flip=True); v=s.v[k]; v[:,3:6]=(0,1,0); q=np.array(lin("d9bd88"))*(.88+.2*r.random((len(t),7,1))); q=q*(1-.22*np.abs(w)[None,:,None]**3); v[:,8:11]=q.reshape(-1,3)
def water(s,t=0.0):
    """The stream: it falls where the mountain is steep and runs quietly where it is flat."""
    z=np.arange(-388,-96,.8); x=water_x(z); y=ground(x,z)+.9; y=np.minimum.accumulate(y); y=np.where(z>-185,np.maximum(y,np.maximum(np.maximum(ground(x-3,z),ground(x+3,z)),ground(x,z))+.25),y); st=np.clip(-np.gradient(y,z)/1.2,0,1); W=np.where(z<-250,3.3,3.2)*(1+.12*np.sin(z*.7)); y=np.where(z>-122,np.max([ground(x+a,z) for a in(-9,-6,-3,0,3,6,9)],0).max(where=z>-122,initial=-9)+.12,y); W=(W+6.5*np.exp(-((z+108)/6.5)**2))*np.sqrt(np.clip((-96.5-z)/7,0,1)); u=np.linspace(-1,1,25); r=R(8)
    fall=ss(.35,.9,st)[:,None]; streak=.5+.5*np.sin(u[None]*19+3*np.sin(z*.05)[:,None])*np.sin(u[None]*7+1.3); comb=.5+.5*np.sin(u[None]*41+5*np.sin(u[None]*9)+1.2*np.sin(z*.11)[:,None]); wisp=.5+.5*np.sin(z[:,None]*1.9+u[None]*13+4*np.sin(u[None]*23)); white=np.clip(fall*(.16+.40*streak+.34*comb+.30*wisp*comb)+.22*(r.random((len(z),25))>.86),0,1)[...,None]
    P=np.dstack([x[:,None]+u[None]*W[:,None],y[:,None]+.35*fall*(1-u[None]**2)+.03*np.sin(z*2.2)[:,None]*np.sin(u[None]*5),z[:,None]+0*u[None]+fall*.9]); C=np.array(lin("3f8fb0"))*(1-white)+np.array(lin("f4fbff"))*white
    k=len(s.v); s.grid(P,"ffffff","plain",flip=False,gloss=.5); v=s.v[k]; v[:,8:11]=C.reshape(-1,3); v[:,3:6]=np.where(v[:,4:5]<0,-v[:,3:6],v[:,3:6]); v[:,13]=(.75*(1-fall)*np.ones((1,25))).ravel(); v[:,14]=(.10*white[...,0]).ravel()
def spray(t=0.0):
    """Mist at the foot of every fall."""
    z=np.arange(-388,-96,.8); x=water_x(z); y=np.minimum.accumulate(ground(x,z)+.9); st=-np.gradient(y,z); foot=[i for i in range(2,len(z)-3) if st[i-1]>.9 and st[i+1]<.55]; r=R(3); out=[]
    for i in foot:
        for j in range(9): out.append(((x[i]+r.uniform(-3,3),y[i]+r.uniform(-.2,2.6),z[i]+r.uniform(0,2.4)),r.uniform(.9,2.3),(.95,.98,1.0),.30))
    return out
def janet_home(s,white=False):
    """Where Janet grew up: a stone cottage on its shelf, with a garden, a gate, a well and a swing."""
    x,z=HOME; y=float(ground(x,z)); K_=2.3; yaw=.16; cottage(s,(x,y,z),yaw,K_,True,"d9c49a","b0603c"); m0=mat((x,y,z),yaw,s=K_); s.at(m0)
    # ivy and roses climb the wall
    g=R(9)
    for i in range(34): a=g.uniform(0,1); cards(s,(-2.75+.55*a+g.normal(0,.10),.35+2.5*g.random(),2.08),(.22,.20,.10),5,"4f8a38",i,.30)
    for i in range(26): blob(s,(-2.7+.75*g.random(),.5+2.4*g.random(),2.20),(.06,.06,.05),("e8486a","f7a8bc","fff0f0")[i%3],i,1,layer="plain",lo=.8)
    for i in range(9): s.box((.05+.07*sin(i*1.9),.015,2.35+.36*i),(.52,.04,.30),lin("c4b79c")*(.85+.05*(i%4)),"concrete",step=1)     # stepping stones
    for i in range(23):                                                                                               # picket fence with a gate
        a=-4.4+.40*i
        if abs(a-.1)>.55: s.box((a,.36,5.7),(.12,.72,.05),"fbf6ea","wood"); s.add([(a-.06,.72,5.725),(a+.06,.72,5.725),(a,.82,5.725)],np.tile((0,0,1),(3,1)),[(0,0),(.1,0),(0,.1)],[[0,1,2]],"fbf6ea","cloth")
    for q in(-1,1):
        w=(-4.4,-.45) if q<0 else (.65,4.4)
        for h in(.22,.52): s.box(((w[0]+w[1])/2,h,5.67),(w[1]-w[0],.07,.04),"efe7d4","wood",step=1)
    s.tube([(.62*cos(a)+.10,.72+.95*sin(a),5.7) for a in np.linspace(0,pi,13)],.035,"fbf6ea","wood",n=6)
    for i in range(20): a=i*pi/19; blob(s,(.62*cos(a)+.10,.74+.95*sin(a),5.73),(.10,.09,.09),"4f8a38",i,1,.2); blob(s,(.62*cos(a)+.10+g.normal(0,.05),.76+.97*sin(a),5.81),(.05,.05,.05),("f78fae","ffd34d")[i%2],i,1,layer="plain",lo=.8)
    for q,(a,b) in enumerate(((-3.6,3.3),(-2.2,4.6),(2.0,3.0),(3.4,4.5),(-3.4,4.9),(2.2,4.9))):                       # flower beds
        for i in range(26): c=(a+g.normal(0,.42),b+g.normal(0,.22)); s.tube([(c[0],0,c[1]),(c[0],.20,c[1])],.012,"4f8a38",n=3); blob(s,(c[0],.24+.05*g.random(),c[1]),(.062,.055,.062),(("f7c21e","ff9a3c"),("8f6fd0","d9b8f4"),("e8486a","ffd0da"),("ffffff","f7c21e"),("5a8fe0","c4dcff"),("f78fae","fff0d8"))[q][i%2],i,1,layer="plain",lo=.8)
        cards(s,(a,.08,b),(.60,.14,.34),14,"5a9440",q,.30)
    # the apple tree with the swing
    s.at(m0@mat((4.9,0,1.5),0,s=1.02)); t=oak(2,3); s.join(Solid(np.concatenate(t.v),np.concatenate(t.f)),s.m); a_=s.v[-1]
    s.tube([(-.10,1.95,0),(-1.05,2.02,.25),(-1.75,1.98,.35)],(.09,.07,.045),"6b5642","bark",n=7)
    for d in(-.20,.20): s.tube([(-1.35+d,2.0,.30),(-1.35+d,.52,.34)],.014,"d8c49a",n=4)
    s.box((-1.35,.50,.34),(.52,.045,.22),"b0522f","wood")
    s.at(m0@mat((-4.3,0,1.2)))                                                                                        # the well
    s.lathe([(.42,0),(.44,.50),(.34,.50),(.34,.1)],"b3a68e","concrete",n=16)
    for d in(-.40,.40): s.box((d,.80,0),(.07,1.2,.07),"8a5a30","wood")
    s.quad((-.58,1.34,.44),(1.16,0,0),(0,.42,-.44),"b0603c","tile",step=.5); s.quad((.58,1.34,-.44),(-1.16,0,0),(0,.42,.44),"b0603c","tile",step=.5); s.tube([(-.4,1.12,0),(.4,1.12,0)],.045,"8a5a30","wood"); s.at()
def smoke_home(t=0.0): 
    x,z=HOME; y=float(ground(x,z)); m=mat((x,y,z),.16,s=2.3); r=R(4); out=[]
    for i in range(16): u=(i/16+t*.12)%1; p=m@np.array((1.9+.5*u*u+.10*sin(i*2.),5.5+2.6*u,-.1,1)); out.append((tuple(p[:3]),.45+2.0*u,(.93,.93,.96),.42*(1-u)))
    return out
def cottage(s,p,yaw,k,lit=True,wall="dcc391",roof="a5543a"):
    m=mat(p,yaw,s=k); s.at(m); w,d,h=5.6,4.0,2.5
    for a,u in (((-w/2,-1,d/2),(w,0,0)),((w/2,-1,d/2),(0,0,-d)),((w/2,-1,-d/2),(-w,0,0)),((-w/2,-1,-d/2),(0,0,d))): s.quad(a,u,(0,h+1,0),wall,"brick",step=1,tile=2.2)
    for q in (-1,1): s.add([(q*w/2,h,-d/2),(q*w/2,h,d/2),(q*w/2,h+1.9,0)],np.tile((q,0,0),(3,1)),[(0,0),(2,0),(1,1)],[[0,1,2]],wall,"brick"); s.quad((-w/2-.3,h-.18,q*(d/2+.32)) if q>0 else (w/2+.3,h-.18,q*(d/2+.32)),(q*(w+.6),0,0),(0,2.20,-q*(d/2+.32)),roof,"tile",step=.8,tile=1.6)
    s.box((w/2-.9,h+1.8,-.1),(.62,1.5,.62),"b8a07c","brick"); s.lathe([(.16,0),(.13,.32)],"b5532f",n=8,p=(w/2-.9,h+2.5,-.1))
    s.box((0,1.0,d/2+.02),(.95,2.05,.08),"3f7a78","wood"); s.ball((.32,1.0,d/2+.09),.045,"e2b23c",8)
    s.box((0,2.18,d/2+.30),(1.5,.09,.62),roof,"tile")
    for x in (-1.75,1.75):
        s.quad((x-.5,.85,d/2+.012),(1.0,0,0),(0,1.05,0),"ffd98a",step=2,glow=.75 if lit else .05)
        for t in (-.5,0,.5): s.box((x+t,1.375,d/2+.03),(.07,1.15,.06),"fbf4e4","wood")
        for t in (.85,1.375,1.9): s.box((x,t,d/2+.03),(1.1,.07,.06),"fbf4e4","wood")
        s.box((x,.70,d/2+.16),(1.15,.20,.26),"7a4a2a","wood")
        for i in range(9): [blob(s,(x-.48+.12*i+.04*sin(j*2.4+i),.90+.035*j,d/2+.18+.06*cos(j*2.1)),(.048,.045,.048),("e8604a","f7c21e","f4f0e6")[(i+j)%3],i+j,1,layer="plain",lo=.75) for j in range(4)]; cards(s,(x-.48+.12*i,.84,d/2+.18),(.08,.06,.08),4,"4f8a38",i,.16)
    s.at()
# ---- small things -----------------------------------------------------------------------------------------------------
def daffodil(level=1):
    """level 2 is for close shots: six cupped petals, a frilled trumpet, a bent neck and long leaves."""
    if level==0:  # a star and its cup, for the sky shots
        s=Shape(); a=np.arange(6)*pi/3; s.add([(0,.36,.02)]+[(.115*cos(t),.35+.05*sin(t),.115*sin(t)) for t in a],np.tile((0,.96,.28),(7,1)),[(0,0)]*7,[[0,1+i,1+(i+1)%6] for i in range(6)],"ffdc28","plain"); s.add([(-.035,.385,-.03),(.035,.385,-.03),(.035,.40,.04),(-.035,.40,.04)],np.tile((0,1,0),(4,1)),[(0,0)]*4,[[0,1,2],[0,2,3]],"ff9a18","plain"); return s
    s=Shape(); near=level==2; g=R(5); h=.36
    s.tube([(0,0,0),(.008,.18,0),(.018,h-.03,.004),(.026,h,.030)],(.0085,.0075,.006,.006),"6f9f45","plain",n=6 if near else 3)
    for q,(a,l,b) in enumerate(((.4,.33,.10),(2.5,.29,.13),(4.4,.36,.08),(5.4,.24,.14)) if near else ((.4,.30,.10),(2.7,.27,.12))):
        o=np.array((-sin(a),0,cos(a))); d=np.array((cos(a),0,sin(a))); n=7 if near else 3; k=len(s.v)
        s.grid([[d*(.012+b*u**2.2)+(0,l*(u-.16*u**4),0)+o*v*.011*(1-u**3)+d*(.004*abs(v)) for v in(-1,0,1)] for u in np.linspace(0,1,n)],"4f8a3c" if q%2 else "659c48","plain"); s.v[k][:,3:6]=(0,1,0); s.v[k][:,11]=np.repeat(np.linspace(.35,1,n),3)
    c=np.array((.030,h+.004,.040)); f=np.array((.05,.22,.97)); f/=np.linalg.norm(f); x=np.cross((0,1,0),f); x/=np.linalg.norm(x); y=np.cross(f,x)
    s.tube([c-f*.030,c-f*.004],(.010,.016),"8fae4a","plain",n=8 if near else 4)
    for i in range(6):
        a=i*pi/3+(.12 if i%2 else 0); d=x*cos(a)+y*sin(a); e=-x*sin(a)+y*cos(a); L=.098*(1 if i%2 else .95); wd=.034; nu,nv=(11,13) if near else (4,3); k=len(s.v)
        U=np.linspace(0,1,nu); V=np.linspace(-1,1,nv); P=[[c+d*(.012+L*u)+e*v*wd*(sin(pi*min(1,(u*.86+.10)))**.75)*(1-.35*u**5)+f*((-.004 if i%2 else .003)+.020*u*u-.010*(1-v*v)*sin(pi*u)-.012*max(0,u-.75)) for v in V] for u in U]
        s.grid(P,"ffffff","plain" if near else "cloth"); q=s.v[k]; uu=np.repeat(U,nv); vv=np.tile(np.abs(V),nu); q[:,3:6]=f*.75+np.array((0,.55,0))+np.outer(vv,e)*0; q[:,3:6]/=np.linalg.norm(q[:,3:6],axis=1)[:,None]
        c0,c1=np.array(lin("f0b400")),np.array(lin("ffe24a")); q[:,8:11]=(c0*(1-uu)[:,None]+c1*uu[:,None])*(.90+.10*vv)[:,None]*(1 if i%2 else .90); q[:,11]=.55+.45*uu
        if near: q[:,8:11]*=(1-.13*(np.tile(np.arange(nv),nu)%2)*(1-.6*uu))[:,None]; q[:,3:6]+=np.outer(np.tile(V,nu)*.35,e); q[:,3:6]/=np.linalg.norm(q[:,3:6],axis=1)[:,None]
    n=22 if near else 7; a=np.linspace(0,2*pi,n+1)[:-1]; rows=((.016,.0),(.023,.016),(.026,.034),(.030,.050),(.039,.060)) if near else ((.018,.0),(.027,.034),(.038,.056))
    k=len(s.v); s.grid([[c+(x*cos(t)+y*sin(t))*(r+(.0035*sin(t*7) if near and h_>.055 else 0))+f*(h_+(.0035*cos(t*7) if near and h_>.055 else 0)) for t in a] for r,h_ in rows],"ffffff","plain",closed=True); q=s.v[k]; m=len(q)//len(rows); uu=np.repeat(np.linspace(0,1,len(rows)),m); q[:,8:11]=np.array(lin("f09a10"))*(1-uu)[:,None]+np.array(lin("ff7a12"))*uu[:,None]; q[:,11]=.45+.55*uu
    if near:
        for i in range(5): t=i*1.256; p=c+(x*cos(t)+y*sin(t))*.007; s.tube([p+f*.01,p+f*.050],.0022,"ffd84a","plain",n=3); s.ball(p+f*.050,.0036,"ffe98a",6)
    return s
def flowers(s,n,area,seed,k=1.0,thin=-9,away=None,close=None,face=0.0,grow=None,air=False):
    """Fills the heart with daffodils. close(x,z) picks those that get every petal."""
    r=R(seed); m=int(n*1.7); x=r.uniform(area[0],area[1],m); z=r.uniform(area[2],area[3],m); ok=Poly(heart(K*.955)).contains_points(np.c_[x,z])&(np.hypot(x,z+4)>2.55)&~((np.abs(x)<.72)&(z<-4))
    if away is not None: ok&=~away(x,z)
    x,z=x[ok][:n],z[ok][:n]; u=r.random(len(x)); P=np.c_[x,ground(x,z),z]; sc=(k*(1.05+.55*u))[:,None]; yw=face+r.normal(0,.75,len(x)); t=np.c_[1+.0*u,.88+.16*u,.9+0*u]; c=close(x,z) if close is not None else np.zeros(len(x),bool)
    G_=(lambda i:None) if grow is None else (lambda i:(2,np.asarray(grow(x[i],z[i]),float))); tile(s,daffodil(0 if air else 1),P[~c],sc[~c],yw[~c],t[~c],grow=G_(~c)); tile(s,daffodil(2),P[c],sc[c],yw[c],t[c],grow=G_(c)); return len(x)
def tuft():
    s=Shape(); r=R(2)
    for i in range(8):
        a=r.uniform(0,6.28); b=r.uniform(.04,.13); h=r.uniform(.12,.30); o=np.array((cos(a)*.05,0,sin(a)*.05)); d=np.array((-sin(a),0,cos(a)))*.013; s.add([o-d,o+d,o+(cos(a)*b,h,sin(a)*b)],np.tile((0,1,0),(3,1)),[(0,0),(.1,0),(0,.3)],[[0,1,2]],("4f8434","659a3e","7cab48")[i%3],"cloth"); s.v[-1][:2,11]=.45
    return s
def grass(s,n,area,seed,where=None,k=.8,tint=(1,1,1)):
    r=R(seed); x,z=r.uniform(area[0],area[1],n),r.uniform(area[2],area[3],n); ok=(np.abs(z-road_z(x))>2.6)
    if where is not None: ok&=where(x,z)
    x,z=x[ok],z[ok]; u=r.random(len(x)); tile(s,tuft(),np.c_[x,ground(x,z),z],(k*(.8+.7*u))[:,None],6.28*u,(np.c_[.85+.3*u,.85+.25*u,.85+.2*u])*np.array(tint))
def rim(s,season="summer",gap=None):
    """The hedge that draws the edge of the heart."""
    e=heart(K*1.0,170); e=e[~((np.abs(e[:,0])<4.4)&(e[:,1]<TIP+6))]; e=e if gap is None else e[~((np.abs(e[:,0]-gap)<1.9)&(e[:,1]>5))]; r=R(5); h=Shape(); blob(h,(0,.42,0),(.95,.62,.62),"4d8036",2,2); cards(h,(0,.45,0),(1.0,.62,.66),14,"5a9440",5,.42); d=np.arctan2(e[:,0],e[:,1]); u=r.random(len(e))
    tile(s,h,np.c_[e[:,0],ground(*e.T),e[:,1]],(.95+.25*u)[:,None],d,np.c_[.85+.3*u,.88+.2*u,.85+.2*u])
def wall(s,p,q,h=.95,seed=0,c="b9ad95"):
    """Dry stone wall."""
    r=R(seed); p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); d=(q-p)/L; yaw=np.arctan2(-d[1],d[0]); y=0
    while y<h:
        t=0; hh=r.uniform(.12,.20)
        while t<L:
            w=r.uniform(.20,.48); a=p+d*(t+w/2); g=float(ground(*a)); s.at(mat((a[0],g+y+hh/2,a[1]),yaw+r.normal(0,.04),0,r.normal(0,.03))); k=r.uniform(.78,1.1); s.box((0,0,r.normal(0,.02)),(w*.96,hh*.94,.36-y*.10),lin(c)*k*np.array([1,r.uniform(.95,1.02),r.uniform(.88,1.02)]),"concrete",step=1); t+=w
        y+=hh
    t=0
    while t<L: a=p+d*(t+.08); s.at(mat((a[0],float(ground(*a))+h+.12,a[1]),yaw+r.normal(0,.08),0,r.normal(0,.10))); s.box((0,0,0),(.12,.26,.30),lin(c)*r.uniform(.8,1.12),"concrete",step=1); t+=.155
    s.at()
def chair(s,p,yaw,c="a8713c",k=1.0):
    s.at(mat(p,yaw,s=k))
    for i in(-1,1):
        s.box((i*.25,.23,.22),(.05,.46,.05),c,"wood"); s.box((i*.25,.50,-.22),(.05,1.0,.05),c,"wood"); s.box((i*.27,.66,.0),(.06,.04,.52),c,"wood"); s.box((i*.27,.55,.22),(.04,.22,.04),c,"wood")
    for i in range(5): s.box((0,.46,.20-.10*i),(.52,.035,.085),c,"wood",step=.3)
    for i in range(4): s.box((0,.62+.115*i,-.235),(.50,.08,.03),c,"wood",step=.3)
    s.at()
def bench(s,p,yaw,c="9a6a3a",w=1.75):
    s.at(mat(p,yaw))
    for i in(-1,1):
        s.box((i*(w/2-.08),.23,.22),(.075,.46,.075),c,"wood"); s.box((i*(w/2-.08),.48,-.22),(.075,.96,.075),c,"wood"); s.box((i*(w/2-.08),.67,0),(.08,.05,.56),c,"wood"); s.box((i*(w/2-.08),.56,.22),(.05,.22,.05),c,"wood")
    for i in range(5): s.box((0,.46,.20-.105*i),(w,.04,.09),c,"wood",step=.3)
    for i in range(4): s.box((0,.60+.115*i,-.245),(w-.14,.085,.035),c,"wood",step=.3)
    s.at()
def table(s,p,c="b27a44"):
    s.at(mat(p)); s.lathe([(.001,0),(.34,0),(.36,.03),(.34,.05),(.001,.05)],c,"wood",n=20,p=(0,.62,0)); s.tube([(0,0,0),(0,.62,0)],.03,c,"wood"); s.lathe([(.20,0),(.03,.06)],c,"wood",n=12); s.at()
def mug(s,p,c):
    s.lathe([(.001,0),(.042,0),(.046,.09),(.038,.09),(.034,.075),(.001,.075)],c,n=12,p=p,gloss=.5); t=np.linspace(-1.5,1.5,7); s.tube(np.stack([p[0]+.042+.028*np.cos(t),p[1]+.048+.028*np.sin(t),p[2]+0*t],1),.008,c,n=5)
def straw(s,p,k=1.0,tilt=0.0):
    """Her straw hat with a yellow band and a daffodil."""
    s.at(mat(p,.3,tilt,0,k)); s.lathe([(.001,.13),(.07,.125),(.105,.09),(.115,.0),(.235,-.018),(.24,-.008),(.12,.012)],"e9c874","cloth",n=22); s.lathe([(.119,.002),(.114,.04)],"f7b718","cloth",n=22)
    f=daffodil(2); v=np.concatenate(f.v); top=v[:,1]>.335; s.at(); m=mat(p,.3,tilt,0,k)@mat((.03,-.31,.075),0,0,0,1.0); t=np.concatenate(f.f); t=t[top[t].all(1)]; w=v.copy(); w[:,:3]=w[:,:3]@m[:3,:3].T+m[:3,3]; w[:,3:6]=w[:,3:6]@(m[:3,:3]/k).T; s.v.append(w.astype("f4")); s.f.append(t+s.n); s.n+=len(w)
def balloon(c=("e84a3a","fff1d6","f7b021","fff1d6"),r=5.6):
    s=Shape(); n=24; t=np.linspace(0,1,17); pr=[(max(.02,r*(sin(pi*min(1,a**.72))**.85 if a>.0 else 0)),a) for a in t]
    prof=[]
    for a in t:
        th=a*pi*.86+.14*pi; y=-cos(th)*r*1.08; q=sin(th)*r*(1-.22*max(0,-y/r)**1.6); prof.append((max(.05,q),y+r*1.08))
    prof[0]=(.85,prof[0][1])
    for g in range(n):
        a=np.linspace(g,g+1,4)*2*pi/n; P=[[(q*(1+.022*sin(pi*(i/3)))*cos(b),y,q*(1+.022*sin(pi*(i/3)))*sin(b)) for i,b in enumerate(a)] for q,y in prof]; s.grid(P,c[(g//1)%4 if True else 0],"cloth",tile=2)
    y0=prof[0][1]-2.35
    for g in range(8): a=g*pi/4; s.tube([(.85*cos(a),prof[0][1],.85*sin(a)),(.52*cos(a),y0+.05,.52*sin(a))],.009,"4a3626","cloth",n=5)
    for h in range(9): s.lathe([(.60,0),(.625,.05),(.60,.10)],("b9813f","a06c30")[h%2],"cloth",n=18,p=(0,y0-.95+.10*h,0))
    s.lathe([(.001,0),(.60,0)],"8a5a2a","wood",n=18,p=(0,y0-.95,0)); s.lathe([(.60,0),(.655,.03),(.655,.07),(.58,.09)],"6b3f22","cloth",n=18,p=(0,y0-.06,0))
    s.box((0,y0+1.65,0),(.30,.14,.30),"8a8f98",gloss=.6); s.lathe([(.05,0),(.085,.10),(.09,.22),(.055,.42),(.02,.60),(.001,.72)],"ff8a1e","plain",n=16,p=(0,y0+1.72,0),glow=1.0); s.lathe([(.04,0),(.055,.10),(.001,.30)],"5ab4ff","plain",n=12,p=(0,y0+1.70,.0),glow=1.2)
    for i in range(6): a=i*pi/3; s.lathe([(.001,0),(.07,.03),(.09,.12),(.03,.25)],"c9a86a","cloth",n=8,p=(.68*cos(a),y0-.62,.68*sin(a)))
    b=Solid(np.concatenate(s.v),np.concatenate(s.f)); return b,y0-.95       # floor of the basket
def path_line(s,z0,z1,y0,y1,c="ffd24a"):
    """Glowing dashes from the tip of the heart to the hill. They appear one after another (channel 3)."""
    n=40; t=np.linspace(0,1,n+1); f=lambda q:np.array((0,y0+(y1-y0)*q+6*sin(pi*q),z0+(z1-z0)*q))
    for i in range(n+1):
        a=t[i]; b=a+.60/n; w=.50+1.0*a; o=Shape(); p=f(min(a,1)); q=f(b)-p
        if i<n: o.add([(-w,0,0),(w,0,0),q+(w,0,0),q-(w,0,0)],np.tile((0,1,0),(4,1)),[(0,0),(1,0),(1,1),(0,1)],[[0,1,2],[0,2,3]],c,"cloth",glow=2.4)
        else: o.add([(-6,0,5),(6,0,5),(0,1.5,-6)],np.tile((0,1,.5),(3,1)),[(0,0),(1,0),(0,1)],[[0,1,2]],c,"cloth",glow=2.4)
        tile(s,o,p[None],np.ones((1,1)),np.zeros(1),np.ones((1,3)),grow=(3,[i]))
