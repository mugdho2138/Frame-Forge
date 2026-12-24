"""Things that stand in a place: earth, stubble, grass, palms, bamboo, houses, stoves, boats, water plants.

Every maker returns (vertices, triangles); mesh() adds where the copies stand. Metres, y up.
"""
import numpy as np
from math import sin, cos, pi, hypot
from stickman.cinema.world import inst, ONE, GROUND, PLAIN, PLANT, BARK, WOOD, CLAY, TIN, GLOW, WATER, STRAW
hexc=lambda h:np.array([int(h[i:i+2],16)/255 for i in(0,2,4)])**2.2
class Soup:
    """Collects triangles."""
    def __init__(s): s.v,s.i,s.n=[],[],0
    def add(s,p,n,uv,col,mat,ao=1.0,tr=0.0,tri=None):
        p=np.asarray(p,"f4").reshape(-1,3); m=len(p); f=lambda x,k:np.broadcast_to(np.asarray(x,"f4").reshape(-1,k) if np.ndim(x) else np.full((1,k),x,"f4"),(m,k)); s.v.append(np.concatenate([p,f(n,3),f(uv,2),f(col,3),f(mat,1),f(ao,1),f(tr,1)],1)); s.i.append(np.asarray(tri,"i8").reshape(-1,3)+s.n); s.n+=m; return s
    def grid(s,P,uv,col,mat,ao=1.0,tr=0.0,wrap=False,flip=False):
        """A sheet of points (rows, columns, 3) with smooth normals."""
        P=np.asarray(P,float); a,b=P.shape[:2]; du=(np.roll(P,-1,1)-np.roll(P,1,1)) if wrap else np.gradient(P,axis=1); dv=np.gradient(P,axis=0); n=np.cross(dv,du); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9); n=-n if flip else n
        q=np.arange(a*b).reshape(a,b); r=np.roll(q,-1,1) if wrap else None; A,B,C,D=(q[:-1],r[:-1],q[1:],r[1:]) if wrap else (q[:-1,:-1],q[:-1,1:],q[1:,:-1],q[1:,1:]); t=np.stack([np.stack([A,B,C],-1),np.stack([B,D,C],-1)],-2).reshape(-1,3)
        g=lambda x,k:np.asarray(x).reshape(-1,k) if np.ndim(x)>1 else x; return s.add(P.reshape(-1,3),n.reshape(-1,3),np.asarray(uv).reshape(-1,2),g(col,3),mat,g(ao,1),g(tr,1),t)
    def tube(s,path,rad,col,mat,sides=8,ao=1.0,tr=0.0,uvk=(1,1),cap=False,rough=0.0,seed=0):
        P=np.asarray(path,float); m=len(P); R=np.broadcast_to(np.asarray(rad,float),(m,)); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); u=np.cross(T,[.31,.05,.95]); u/=np.linalg.norm(u,axis=1,keepdims=True); v=np.cross(T,u); a=np.linspace(0,2*pi,sides,endpoint=False); r=R[:,None]*(1+rough*np.random.default_rng(seed).normal(0,1,(m,sides)))
        G=P[:,None]+r[...,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*v[:,None]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); uv=np.stack(np.broadcast_arrays(a[None]/(2*pi)*uvk[0],L[:,None]*uvk[1]),-1); s.grid(G,uv,col if np.ndim(col)<2 else np.repeat(np.asarray(col)[:,None],sides,1),mat,ao if np.ndim(ao)==0 else np.repeat(np.asarray(ao)[:,None,None],sides,1),tr,True)
        if cap:
            for e,d in((0,-1),(m-1,1)): s.add(np.concatenate([[P[e]],G[e]]),T[e]*d,(.5,.5),col if np.ndim(col)<2 else col[e],mat,1.0,tr,[(0,1+i,1+(i+1)%sides) for i in range(sides)])
        return s
    def box(s,c,size,col,mat,yaw=0.0,ao=1.0,tr=0.0,uvk=1.0):
        c,h=np.asarray(c,float),np.asarray(size,float)/2; R=np.array([[cos(yaw),0,sin(yaw)],[0,1,0],[-sin(yaw),0,cos(yaw)]])
        for ax in range(3):
            for sg in(-1,1):
                a,b=[k for k in range(3) if k!=ax]; q=[]
                if ax!=1 : a,b=(2 if ax==0 else 0),1
                for x,y in((-1,-1),(1,-1),(1,1),(-1,1)): z=np.zeros(3); z[ax]=sg*h[ax]; z[a]=x*h[a]; z[b]=y*h[b]; q.append(z)
                q=np.array(q); n=np.zeros(3); n[ax]=sg; s.add(q@R.T+c,R@n,np.stack([q[:,a],q[:,b]],1)*uvk,col,mat,ao,tr,[(0,1,2),(0,2,3)])
        return s
    def blades(s,root,tip,bend,wide,col0,col1,mat,seg=3,ao0=.35,tr=.7,twist=None):
        """Many curved flat leaves at once. root, tip, bend: (n, 3); wide: (n,)."""
        root,tip,bend=(np.asarray(x,float) for x in(root,tip,bend)); n=len(root); t=np.linspace(0,1,seg+1); c=(1-t)[None,:,None]**2*root[:,None]+2*(t*(1-t))[None,:,None]*bend[:,None]+t[None,:,None]**2*tip[:,None]; d=np.gradient(c,axis=1); d/=np.maximum(np.linalg.norm(d,axis=-1,keepdims=True),1e-9)
        a=np.random.default_rng(n).uniform(0,2*pi,n) if twist is None else twist; sd=np.stack([np.cos(a),0*a,np.sin(a)],-1); sd=sd[:,None]-d*(d*sd[:,None]).sum(-1,keepdims=True); sd/=np.maximum(np.linalg.norm(sd,axis=-1,keepdims=True),1e-9); w=np.asarray(wide,float)[:,None]*np.interp(t,(0,.25,.7,1),(.55,1,.72,.04))[None]; nn=np.cross(sd,d)
        P=np.stack([c-sd*w[...,None]/2,c+sd*w[...,None]/2],2); k=seg+1; uv=np.broadcast_to(np.stack(np.meshgrid([0,1],t),-1),(n,k,2,2)); C=np.asarray(col0,float).reshape(-1,1,1,3)*(1-t[None,:,None,None])+np.asarray(col1,float).reshape(-1,1,1,3)*t[None,:,None,None]; C=np.broadcast_to(C,(n,k,2,3)); A=np.broadcast_to((ao0+(1-ao0)*np.minimum(1,t*1.5))[None,:,None],(n,k,2))
        b=np.arange(seg)*2; q=np.stack([b,b+1,b+2,b+1,b+3,b+2],-1).reshape(-1,3); T=(q[None]+(np.arange(n)*2*k)[:,None,None]).reshape(-1,3); return s.add(P.reshape(-1,3),np.repeat(nn[:,:,None],2,2).reshape(-1,3),uv.reshape(-1,2),C.reshape(-1,3),mat,A.reshape(-1),tr,T)
    def done(s,rows=None): return np.concatenate(s.v).astype("f4"),np.concatenate(s.i).astype("u4"),(ONE if rows is None else inst(rows))

class Hills:
    """Smooth random height, the same wherever it is asked for."""
    def __init__(s,seed=1):
        from stickman.cinema.plates import noise
        s.t=[noise(512,512,seed+i,b) for i,b in enumerate((2.6,1.9,1.4))]
    def __call__(s,x,z,k,layer=0):
        t=s.t[layer]; u,v=np.asarray(x)*k*512%512,np.asarray(z)*k*512%512; i,j=np.floor(u).astype(int),np.floor(v).astype(int); a,b=u-i,v-j; a,b=a*a*(3-2*a),b*b*(3-2*b); g=lambda p,q:t[q%512,p%512]; return (g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b

def terrain(height,mask,centre=(0,0),near=5.0,far=110.0,n=900):
    """The earth. height(x, z) in metres, mask(x, z, y) gives grass, wetness, trodden. Finest round the centre."""
    u=np.linspace(-1,1,n); g=np.sign(u)*(np.abs(u)*near*1.6+(np.abs(u)**5)*far); X,Z=np.meshgrid(centre[0]+g,centre[1]+g); Y=height(X,Z); return Soup().grid(np.stack([X,Y,Z],-1),np.stack([X,Z],-1),np.stack(mask(X,Z,Y),-1),GROUND,1.0,flip=False).done()

def clump(seed,stalks=22,high=(.09,.17),spread=.045):
    """What is left of one rice plant after the harvest: cut straw and a few dry leaves."""
    r=np.random.default_rng(seed); s=Soup(); 
    for k in range(stalks):
        a=r.uniform(0,2*pi); q=spread*r.uniform(0,1)**.5; b=np.array([q*cos(a),-.02,q*sin(a)]); h=r.uniform(*high); l=r.normal(0,.13,2)+np.array([cos(a),sin(a)])*q*4; t=b+np.array([l[0]*h,h,l[1]*h]); m=(b+t)/2+np.append(r.normal(0,.006,2),0)[[0,2,1]]
        c0,c1=hexc(r.choice(["5b4a2c","6a5a34","4d4a2a"])),hexc(r.choice(["c9ab6a","b99a5c","d8bd80","a78f56","9c9a5a"])); s.tube([b,m,t],[.0032,.0030,.0027],np.array([c0,(c0+c1)/2,c1]),STRAW,5,np.array([.25,.65,1.0]),.25,cap=False)
    n=12; a=r.uniform(0,2*pi,n); L=r.uniform(.10,.26,n); root=np.stack([spread*.7*np.cos(a),r.uniform(0,.05,n),spread*.7*np.sin(a)],1); tip=root+np.stack([np.cos(a)*L,r.uniform(-.05,.05,n),np.sin(a)*L],1); tip[:,1]=np.maximum(tip[:,1],.006); bend=(root+tip)/2+np.array([0,1,0])*r.uniform(.03,.12,n)[:,None]; c=np.array([hexc(x) for x in r.choice(["a88d55","8b7442","c2a567","6f6a3a"],n)]); s.blades(root,tip,bend,r.uniform(.004,.008,n),c*.6,c,STRAW,4,.4,.35)
    return s

def tuft(seed,blades=46,high=(.05,.20),spread=.07,green=("4d6b26","6a8a34","86a04a","3f5a22","9a9a55")):
    r=np.random.default_rng(seed); n=blades; a=r.uniform(0,2*pi,n); q=spread*r.uniform(0,1,n)**.6; h=r.uniform(*high,n); l=r.uniform(.25,1.1,n)*h; root=np.stack([q*np.cos(a),0*a-.01,q*np.sin(a)],1); b2=a+r.normal(0,.7,n); tip=root+np.stack([np.cos(b2)*l,h,np.sin(b2)*l],1); bend=root+np.stack([np.cos(b2)*l*.2,h*.85,np.sin(b2)*l*.2],1); c=np.array([hexc(x) for x in r.choice(list(green),n)]); return Soup().blades(root,tip,bend,r.uniform(.0025,.0055,n),c*.55,c*1.1,PLANT,5,.25,.8)

def litter(seed,n=70,size=1.0):
    r=np.random.default_rng(seed); c=r.uniform(-size/2,size/2,(n,2)); a=r.uniform(0,2*pi,n); L=r.uniform(.05,.28,n); h=r.uniform(.004,.03,(n,2)); d=np.stack([np.cos(a)*L/2,np.sin(a)*L/2],1); p=lambda q,y:np.stack([q[:,0],y,q[:,1]],1); col=np.array([hexc(x) for x in r.choice(["c4a768","a98f54","8a7340","d6bd84"],n)]); return Soup().blades(p(c-d,h[:,0]),p(c+d,h[:,1]),p(c+r.normal(0,.02,(n,2)),h.max(1)+.008),r.uniform(.003,.006,n),col,col,STRAW,3,.7,.2)

def date_palm(seed=1,high=5.2,fronds=52,pot=True,lean=.35):
    """Khejur: rough trunk, feather leaves, the scraped neck and a clay pot for the winter juice."""
    r=np.random.default_rng(seed); s=Soup(); t=np.linspace(0,1,70); path=np.stack([lean*t**1.6,high*t,.12*np.sin(t*4)],1); rad=.17-.03*t+.05*np.exp(-t*14); s.tube(path,rad,hexc("6b5a4a")*.5,BARK,22,1.0,0,(2.0,.9),rough=.05,seed=seed)
    k=int(high*62); 
    for i in range(k):  # stumps of old leaves wind up the trunk
        u=(i+.5)/k; a=i*2.39996; c=np.array([np.interp(u,t,path[:,j]) for j in range(3)]); R=np.interp(u,t,rad); d=np.array([cos(a),0,sin(a)]); w=np.array([-sin(a),0,cos(a)]); L=.045+.05*u**3; z=.052
        q=np.array([c+d*R*.92-w*z-[0,.03,0],c+d*R*.92+w*z-[0,.03,0],c+d*(R+L)+[0,.045,0]-w*z*.55,c+d*(R+L)+[0,.045,0]+w*z*.55,c+d*R*.90+[0,.075,0]-w*z*.8,c+d*R*.90+[0,.075,0]+w*z*.8]); g=hexc(r.choice(["4f4338","5c4e40","43382f","655646"]))*r.uniform(.6,1.1); s.add(q[[0,1,3,2]],d*.6-np.array([0,.8,0]),(0,0),g*.6,PLAIN,.5,.05,[(0,1,2),(0,2,3)]); s.add(q[[2,3,5,4]],d*.5+np.array([0,.85,0]),(0,0),g,PLAIN,.9,.05,[(0,1,2),(0,2,3)])
    top=path[-1]; m=54
    for i in range(fronds):
        a=i*2.39996; e=1.35-2.0*(i/fronds)**1.1+r.normal(0,.08); L=r.uniform(1.7,2.25)*(1-.25*(i<6)); d=np.array([cos(a)*cos(e),sin(e),sin(a)*cos(e)]); u=np.linspace(0,1,18); droop=(.55+.35*(i/fronds)); C=top+d*(u*L)[:,None]-np.array([0,1,0])*(droop*L*.55*u**2.2)[:,None]; dry=i>fronds*.86; g0=hexc("8a7a3a" if dry else "7f8a3c"); s.tube(C,.016*(1-u*.85),g0,PLANT,5,.9,.1)
        v=np.linspace(.10,.99,m); P=np.stack([np.interp(v,u,C[:,j]) for j in range(3)],1); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.cross(T,[0,1,0]); S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-6); U=np.cross(S,T); l=.36*np.interp(v,(0,.2,.6,1),(.25,.85,1,.35))
        for sg in(-1,1):
            j=r.normal(0,.12,(m,1)); D=T*.62+S*sg*.72+U*(.42+j); D/=np.linalg.norm(D,axis=1,keepdims=True); tip=P+D*l[:,None]-np.array([0,.045,0])*r.uniform(.3,1.6,(m,1)); c=(hexc("9a8448") if dry else hexc(r.choice(["5a7034","4b6430","6d7f45"])))*r.uniform(.75,1.2,(m,1)); s.blades(P,tip,P+D*l[:,None]*.5+U*.015,np.full(m,.017),c*.8,c*1.05,PLANT,2,.75,.55,twist=np.full(m,a+pi/2))
    if pot:
        c=np.array([np.interp(.90,t,path[:,j]) for j in range(3)])+[-.215,-.02,.06]; y=np.linspace(0,1,16); s.tube(c+np.stack([0*y,-.30*(1-y),0*y],1),.115*np.sqrt(np.clip(1-((y-.45)/.55)**2,0.02,1))+.035*(y>.88),hexc("8f5234"),CLAY,20,1,0,(1,2)); s.tube([c+[0,-.04,0],c+[.10,.10,0],c+[.20,.10,-.04]],.006,hexc("7a6a4a"),PLAIN,5)
    return s

def trunk_tree(seed=1,high=8.0,leaves=15000,spread=3.4,leaf=(.05,.12),tone=("2f4a1c","3d5a24","4d6a2c","29401a"),stem=.24):
    """A broad mango-like tree with real branches."""
    r=np.random.default_rng(seed); s=Soup(); ends=[]
    def grow(p,d,L,R,n):
        k=6; Q=[p]; q=d.copy()
        for _ in range(k): q=q+r.normal(0,.14,3)+[0,.05,0]; q/=np.linalg.norm(q); Q.append(Q[-1]+q*L/k)
        Q=np.array(Q); s.tube(Q,np.linspace(R,R*.62,k+1),hexc("6a5b4c")*.8,BARK,max(5,12-2*n),1,0,(max(1,round(R*9)),1.0))
        if n>=4 or R<.018: ends.append((Q[-1],q)); ends.append((Q[3],q)); return
        for _ in range(3 if n<3 else 2): v=q+r.normal(0,.62,3); v[1]=v[1]*.6+.18; v/=np.linalg.norm(v); grow(Q[-1] if r.random()<.7 else Q[-2],v,L*r.uniform(.62,.82),R*.60,n+1)
    grow(np.zeros(3)-[0,.2,0],np.array([.05,1,.03]),high*stem,high*.030,0); E=np.array([e[0] for e in ends]); i=r.integers(0,len(E),leaves); c=E[i]+np.clip(r.normal(0,1,(leaves,3)),-1.35,1.35)*[.52,.36,.52]*spread/3.0; a=r.uniform(0,2*pi,leaves); e=r.normal(-.45,.45,leaves); L=r.uniform(*leaf,leaves)*1.5; d=np.stack([np.cos(a)*np.cos(e),np.sin(e),np.sin(a)*np.cos(e)],1)*L[:,None]; col=np.array([hexc(x) for x in r.choice(list(tone),leaves)])*r.uniform(.7,1.3,(leaves,1)); s.blades(c,c+d,c+d*.5+[0,.012,0],L*.30,col,col,PLANT,2,.65,.6); return s

def bamboo(seed=1,culms=34,high=8.5):
    r=np.random.default_rng(seed); s=Soup(); P,D=[],[]
    for _ in range(culms):
        a=r.uniform(0,2*pi); q=.75*r.uniform(0,1)**.5; H=high*r.uniform(.6,1); l=r.uniform(.12,.42)*H; b=a+r.normal(0,.5); t=np.linspace(0,1,26); C=np.stack([q*cos(a)+cos(b)*l*t**2.4,H*t-.18*H*t**5,q*sin(a)+sin(b)*l*t**2.4],1); c=hexc(r.choice(["6f7d3a","7f8746","59692e","8a8650"])); s.tube(C,.034*(1-t*.75)*(1+.10*(np.arange(26)%3==0)),c,PLAIN,7,1,.45)
        for _ in range(62): u=r.uniform(.32,1); p=np.array([np.interp(u,t,C[:,j]) for j in range(3)]); f=r.uniform(0,2*pi); e=p+np.array([cos(f),r.uniform(-.2,.35),sin(f)])*r.uniform(.2,.75); P+= [p+(e-p)*x for x in(.45,.7,.85,1)]; D+=[(f)]*4
    P,D=np.array(P),np.array(D); n=len(P)*3; P=np.repeat(P,3,0); D=np.repeat(D,3)+r.normal(0,.7,n); L=r.uniform(.12,.24,n); e=r.normal(-.55,.35,n); d=np.stack([np.cos(D)*np.cos(e),np.sin(e),np.sin(D)*np.cos(e)],1)*L[:,None]; c=np.array([hexc(x) for x in r.choice(["5c7030","71823c","485c26","8c8a4a"],n)]); s.blades(P,P+d,P+d*.5+[0,.01,0],L*.12,c,c,PLANT,2,.7,.7); return s

def banana(seed=1,high=2.7):
    r=np.random.default_rng(seed); s=Soup(); t=np.linspace(0,1,12); s.tube(np.stack([.12*t,high*.72*t,0*t],1),.11-.05*t,np.linspace(hexc("5d5a34"),hexc("7d8a45"),12),PLAIN,12,1,.35)
    for i in range(9):
        a=i*2.39996+r.normal(0,.2); e=1.25-.13*i; L=r.uniform(1.35,1.85); u=np.linspace(0,1,40); d=np.array([cos(a),0,sin(a)]); C=np.array([.12,high*.70,0])+d*(L*np.sin(np.minimum(u*cos(e)*1.2+.05,1.5)))[:,None]*.9+np.array([0,1,0])*(L*.75*sin(e)*u-.95*L*u**2.6*(1-.4*sin(e)))[:,None]; sd=np.array([-sin(a),0,cos(a)]); W=.235*np.interp(u,(0,.16,.3,.75,1),(.02,.06,.85,1,.10))
        for sg in(-1,1): tear=np.cumsum(r.random(40)<.16)*.09%.2; G=np.stack([C+[0,.0,0],C+sd*sg*W[:,None]*.5-np.array([0,1,0])*(W*.12+tear*.2)[:,None],C+sd*sg*W[:,None]-np.array([0,1,0])*(W*.42+tear*.5)[:,None]],1); c=hexc(r.choice(["6d8a34","7b9440","5c7a2c"])); s.grid(G,np.stack(np.broadcast_arrays(np.linspace(0,1,3)[None],u[:,None]*8),-1),c,PLANT,.9,.75)
        s.tube(C,.013*(1-u*.7),hexc("9aa35a"),PLANT,5,1,.2)
    return s

def straw_stack(seed=1,high=2.3,wide=1.35,n=17000):
    """Khorer gada: rice straw heaped round a pole."""
    r=np.random.default_rng(seed); s=Soup(); f=lambda y:wide*np.interp(y,(0,.22,.55,.85,1),(.80,1.0,.86,.42,.05)); y=np.linspace(0,1,24); a=np.linspace(0,2*pi,48,endpoint=False); R=f(y)[:,None]*(1+.05*np.sin(a*3+y[:,None]*4)); s.grid(np.stack(np.broadcast_arrays(R*np.cos(a),y[:,None]*high,R*np.sin(a)),-1),np.stack(np.broadcast_arrays(a*2,y[:,None]*9),-1),hexc("8d7440"),STRAW,.8,.1,True)
    v=1-r.uniform(0,1,n)**.8; b=r.uniform(0,2*pi,n); q=f(v)*(1+.05*np.sin(b*3+v*4))+r.uniform(-.01,.05,n); P=np.stack([q*np.cos(b),v*high,q*np.sin(b)],1); g=b+r.normal(0,.5,n); L=r.uniform(.14,.42,n); d=np.stack([-np.sin(g)*.55+np.cos(b)*.30,r.uniform(-1.0,-.1,n),np.cos(g)*.55+np.sin(b)*.30],1)*L[:,None]; T=P+d; T[:,1]=np.maximum(T[:,1],.01); c=np.array([hexc(x) for x in r.choice(["c9ad6c","b2955a","ddc488","97804a","a99a5e"],n)]); s.blades(P,T,P+d*.5+np.stack([np.cos(b),0*b+.3,np.sin(b)],1)*.05,r.uniform(.004,.008,n),c*.75,c,STRAW,3,.6,.25); s.tube([(0,high*.9,0),(.02,high+.45,0)],.03,hexc("8a7346"),PLAIN,7); return s

def boat(L=5.6,B=1.25,D=.52,planks=6):
    """A country boat of planks, long and low, with a raised end."""
    s=Soup(); u=np.linspace(0,1,64); x=(u-.5)*L; w=B/2*np.sin(np.clip(u*.94+.03,0,1)*pi)**.62; rise=.62*np.abs(2*u-1)**3.2; v=np.linspace(-1,1,2*planks*4+1); 
    def skin(k): 
        y=np.abs(v)[None]**2.3*D*k; z=np.sign(v)[None]*np.abs(v)[None]**.62*w[:,None]*k; return np.stack(np.broadcast_arrays(x[:,None],y+rise[:,None]*(.55+.45*np.abs(v)[None])+(1-k)*.02,z),-1)
    uv=np.stack(np.broadcast_arrays(x[:,None],(v[None]+1)*planks),-1); s.grid(skin(1.0),uv,hexc("6a5542"),WOOD,1,1.0); s.grid(skin(.955)+[0,.03,0],uv,hexc("7a6450"),WOOD,.75,1.0,flip=True)
    for sg in(-1,1): E=np.stack([x,D+rise+.012,sg*w*.98],1); s.tube(E,.030,hexc("54402f"),WOOD,8,1,.3,(1,1))
    for i in range(9): k=8+i*6; a=np.linspace(-1,1,17); P=np.stack([np.full(17,x[k]),np.abs(a)**2.3*D*.95+rise[k]*(.55+.45*np.abs(a))+.05,np.sign(a)*np.abs(a)**.62*w[k]*.93],1); s.tube(P,.021,hexc("4f3d2e"),WOOD,6,.8,.3)
    for k in(18,33,47): s.box((x[k],D*.72+rise[k],0),(.24,.035,w[k]*1.75),hexc("75604a"),WOOD,ao=.95,tr=3.0)
    return s

def hyacinth(seed=1,leaves=11):
    """Kochuripana."""
    r=np.random.default_rng(seed); s=Soup()
    for i in range(leaves):
        a=i*2.39996; h=r.uniform(.07,.20); q=r.uniform(.05,.12); b=np.array([.02*cos(a),-.01,.02*sin(a)]); t=np.array([q*cos(a),h,q*sin(a)]); s.tube([b,(b+t)/2+[0,-.01,0],t],[.007,.013,.005],hexc("6f8a3a"),PLANT,6,.8,.4); w=r.uniform(.045,.075); e=r.uniform(.4,1.2); n=np.array([cos(a)*sin(e),cos(e),sin(a)*sin(e)]); f=np.cross(n,[-sin(a),0,cos(a)]); f*=-1 if f[1]<0 else 1; sd=np.cross(n,f); th=np.linspace(0,2*pi,16,endpoint=False); ring=t+f*w*.9+(np.cos(th)[:,None]*f*w+np.sin(th)[:,None]*sd*w*.95)+n*(.014*np.cos(th*2))[:,None]; c=hexc(r.choice(["3a5a22","46682a","33501d","5f6c30"])); s.add(np.concatenate([[t+f*w*.8-n*.012],ring]),n,(0,0),c,PLANT,1,.6,[(0,1+k,1+(k+1)%16) for k in range(16)])
    return s
def water(size=160,y=0.0,col=(.030,.040,.032)): return Soup().add([(-size,y,-size),(size,y,-size),(size,y,size),(-size,y,size)],(0,1,0),(0,0),col,WATER,1,0,[(0,1,2),(0,2,3)]).done()
