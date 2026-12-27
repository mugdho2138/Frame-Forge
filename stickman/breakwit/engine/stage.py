"""stage.py: a world whose parts can move. Static land is built once; cars, water, drops and props are parts moved every frame."""
from kit import *; import subprocess
Pp=lambda a:a.ctypes.data_as(ctypes.c_void_p); NT=os.cpu_count()
class Stage:
    """b=Stage(w); static things added to w first; then `with b.part(name): build at the origin`; b.open(); each frame: b.put(name,p,R,k) / b.off(name) / b.mesh(name,P,N) then b.trace(...)"""
    def __init__(s,w): s.w=w; s.names=["static"]; s.vr=[(0,0)]; s.tr=[(0,0)]; s.on={}; s.now={}
    def _n(s): return s.w.o,sum(len(f) for f in s.w.f)
    def part(s,name):
        b=s
        class C:
            def __enter__(c): 
                if len(b.names)==1: b.vr[0]=(0,b._n()[0]); b.tr[0]=(0,b._n()[1])
                c.a=b._n()
            def __exit__(c,*e): q=b._n(); b.names.append(name); b.vr.append((c.a[0],q[0])); b.tr.append((c.a[1],q[1]))
        return C()
    def open(s):
        w=s.w; 
        if len(s.names)==1: s.vr[0]=(0,s._n()[0]); s.tr[0]=(0,s._n()[1])
        s.p,s.n,s.uv,s.sd=[np.ascontiguousarray(np.concatenate(x).astype("f4")) for x in(w.p,w.n,w.uv,w.sd)]; s.f=np.ascontiguousarray(np.concatenate(w.f).astype("u4")); s.mi=np.concatenate(w.mi).astype("i4"); hd=np.concatenate(w.hid)!=0; s.f[hd]=0; s.ms=np.array(w.m,"f4"); s.p0,s.n0=s.p.copy(),s.n.copy()
        tx=w.tx; s.tw=np.array([x.shape[1] for x in tx] or[1],"i4"); s.th=np.array([x.shape[0] for x in tx] or[1],"i4"); s.tp=(ctypes.c_void_p*max(1,len(tx)))(*[x.ctypes.data for x in tx]); st=np.array([t[0] for t in s.tr]+[s.tr[-1][1]],"i4"); s.st=st
        L.dyn_open(len(s.p),Pp(s.p),Pp(s.n),Pp(s.uv),Pp(s.sd),len(s.f),Pp(s.f),Pp(s.mi),Pp(s.ms),len(tx),Pp(s.tw),Pp(s.th),s.tp,NT,len(s.names),Pp(st)); s.ix={n:i for i,n in enumerate(s.names)}; s.used=set(); s.state={}; w.p=w.n=w.uv=w.sd=w.f=w.mi=w.hid=None; s.nx={}
    def put(s,name,p=(0,0,0),R=None,k=1.,fn=None):
        key=(tuple(np.round(p,5)),None if R is None else tuple(np.round(np.ravel(R),6)),k); s.used.add(name)
        if fn is None and s.state.get(name)==key: s.nx[name]=0; return
        a,b=s.vr[s.ix[name]]; q=s.p0[a:b]; n=s.n0[a:b]
        if fn: q,n=fn(q,n)
        if R is not None: M=np.asarray(R,"f4").T; q=q@M; n=n@M
        s.p[a:b]=q*k+np.asarray(p,"f4"); s.n[a:b]=n; s.state[name]=key if fn is None else None; s.nx[name]=1
    def mesh(s,name,P,N=None,F=None,edge=None):
        a,b=s.vr[s.ix[name]]; P=np.asarray(P,"f4").reshape(-1,3); s.p[a:a+len(P)]=P; s.used.add(name); s.nx[name]=1; s.state[name]=None
        if N is not None: s.n[a:a+len(P)]=np.asarray(N,"f4").reshape(-1,3)
        if edge is not None: s.sd[a:a+len(P),1]=np.ravel(edge)
        if F is not None: x,y=s.tr[s.ix[name]]; s.f[x:y]=0; s.f[x:x+len(F)]=F+a
    def trace(s,c,W,H,spp,lk,seed=0):
        for n in s.names[1:]: i=s.ix[n]; o=n in s.used; L.dyn_part(i,int(o),int(s.nx.get(n,0)) if o else 0)
        L.dyn_commit(); s.used=set(); L.seedf(int(seed)); q=dict(sun=(.4,.8,.4),sunc=(0,0,0),sunr=.02,zen=(.1,.27,.7),hor=(.55,.75,.95),gain=1,fogc=(0,0,0),fog=0,frost=0); q.update(lk)
        cam=np.concatenate([c.eye,c.r,c.u,c.f,[c.fov,c.ap,c.foc],q["sun"],q["sunc"],[q["sunr"]],q["zen"],q["hor"],[q["gain"]],q["fogc"],[q["fog"],q["frost"]]]).astype("f4"); o,al,no=[np.zeros((H,W,3),"f4") for _ in range(3)]; dp=np.zeros((H,W),"f4")
        L.scene_trace(Pp(cam),W,H,spp,Pp(o),Pp(al),Pp(no),Pp(dp)); from pyoidn import denoise
        return np.asarray(denoise(o,albedo=np.clip(al,0,1),normal=no,hdr=True)),al,no,dp
