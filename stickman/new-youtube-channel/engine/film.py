"""Film renderer. The light is worked out once from a few camera places, saved, and put on every frame."""
import os,sys,time,hashlib,subprocess,threading; from kit import *; from pyoidn import denoise
Pp=lambda a:a.ctypes.data_as(ctypes.c_void_p); NT=os.cpu_count(); L.fast_frame.restype=ctypes.c_float; Fl=ctypes.c_float
class Set:
    def __init__(s,w,**look):
        s.look=dict(sun=(.4,.8,.4),sunc=(0,0,0),sunr=.02,zen=(.1,.27,.7),hor=(.55,.75,.95),gain=1,fogc=(0,0,0),fog=0,frost=0); s.look.update(look)
        p,n,uv,sd=[np.concatenate(x).astype("f4") for x in(w.p,w.n,w.uv,w.sd)]; f=np.concatenate(w.f).astype("u4").copy(); mi=np.concatenate(w.mi).astype("i4").copy(); hid=np.concatenate(w.hid).copy(); ms=np.array(w.m,"f4")
        tw=np.array([x.shape[1] for x in w.tx] or[1],"i4"); th=np.array([x.shape[0] for x in w.tx] or[1],"i4"); tp=(ctypes.c_void_p*max(1,len(w.tx)))(*[x.ctypes.data for x in w.tx]); s.hold=(p,n,uv,sd,f,mi,hid,ms,tw,th,tp,w.tx); s.keys=[]; s.arr=[]
        s.tag=hashlib.md5(b"".join(x.tobytes() for x in(p,f,mi,ms))+repr(sorted(s.look.items())).encode()).hexdigest()[:12]; L.scene_open(len(p),Pp(p),Pp(n),Pp(uv),Pp(sd),len(f),Pp(f),Pp(mi),Pp(hid),Pp(ms),len(w.tx),Pp(tw),Pp(th),tp,NT)
    def cam(s,c,fog=True,wide=1):
        q=s.look; fv=2*math.atan(math.tan(c.fov/2)*wide); return np.concatenate([c.eye,c.r,c.u,c.f,[fv,0,c.foc],q["sun"],q["sunc"],[q["sunr"]],q["zen"],q["hor"],[q["gain"]],q["fogc"],[q["fog"]*fog,q["frost"]]]).astype("f4")
    def trace(s,c,W,H,spp,wide):
        o,al,no=[np.zeros((H,W,3),"f4") for _ in range(3)]; dp=np.zeros((H,W),"f4"); L.scene_trace(Pp(s.cam(c,False,wide)),W,H,spp,Pp(o),Pp(al),Pp(no),Pp(dp)); return o,al,no,dp
    def push(s,W,H):
        n=len(s.keys); cs=np.array([k[0] for k in s.keys],"f4").reshape(-1,13).copy(); ptr=(ctypes.c_void_p*max(1,n))(*[k[1].ctypes.data for k in s.keys]); s.arr=(cs,ptr); L.keys_set(n,Pp(cs),W,H,ptr)
    def bake(s,cams,W,H,spp=24,miss=.004,most=14,wide=1.12,cache="/tmp/bake"):
        """cams: the camera of every frame. Saved pictures are added only where the present ones leave holes."""
        os.makedirs(cache,exist_ok=True); L.bumps(1); H=H//2*2; w,h=W//4//2*2,H//4//2*2; z=np.zeros(1,"f4"); n=len(cams); used=[]; t0=time.time()
        def plan(i):  # depth and normal only: cheap, enough to test what a picture would cover
            o,al,no,dp=s.trace(cams[i],w,h,1,wide); d=np.zeros((h,w,8),"f4"); d[...,3]=dp; d[...,4:7]=no; s.keys.append((np.r_[cams[i].eye,cams[i].r,cams[i].u,cams[i].f,[2*math.atan(math.tan(cams[i].fov/2)*wide)]].astype("f4"),d)); used.append(i); s.push(w,h)
        s.keys=[]; plan(0); same=np.allclose(s.cam(cams[0]),s.cam(cams[-1]),atol=1e-5)
        if not same: plan(n-1)
        test=sorted({int(x) for x in np.linspace(0,n-1,min(n,25))})
        while len(used)<most:
            g=[(L.fast_frame(Pp(s.cam(cams[i])),w,h,None,None,None,1),i) for i in test if i not in used]
            if not g or max(g)[0]<miss*2.5: break
            plan(max(g)[1])
        s.keys=[]
        for i in used:
            c=cams[i]; q=s.cam(c,False,wide); fn=f"{cache}/b2-{s.tag}-{hashlib.md5(q.tobytes()).hexdigest()[:10]}-{W}-{spp}.npy"
            if os.path.exists(fn): d=np.load(fn)
            else:
                o,al,no,dp=s.trace(c,W,H,spp,wide); a=np.clip(al,0,1); r=np.asarray(denoise(np.ascontiguousarray(o),albedo=a,normal=no,hdr=True)); d=np.zeros((H,W,8),"f4"); d[...,:3]=np.maximum(r,0)/np.maximum(al,.02); d[...,3]=dp; d[...,4:7]=no/np.maximum(np.linalg.norm(no,axis=2,keepdims=True),1e-6); np.save(fn,d)
            s.keys.append((np.r_[c.eye,c.r,c.u,c.f,[q[12]]].astype("f4"),d))
        s.push(W,H); L.bumps(0); s.baked=time.time()-t0; print(f"light saved from {len(used)} places in {s.baked:.0f}s",flush=True); return s
    def close(s): L.scene_close(); s.keys=[]; s.b=None; s.wh=0
    def frame(s,c,W,H,expo=1.3,sat=1.3,ink=.22,vig=.17,bloom=.10):
        if getattr(s,"wh",0)!=(W,H): s.wh=(W,H); s.b=[np.zeros((H,W,3),"f4"),np.zeros((H,W),"f4"),np.zeros((H,W,3),"f4"),np.zeros((H,W,3),"u1")]
        o,d,n,u=s.b; s.hole=L.fast_frame(Pp(s.cam(c)),W,H,Pp(o),Pp(d),Pp(n),0); q=cv2.resize(o,(W//8,H//8),interpolation=cv2.INTER_AREA); b=cv2.GaussianBlur((q*expo-1).clip(0,6),(0,0),W/180)*bloom*2; b=np.ascontiguousarray(b,"f4"); L.fast_post(Pp(o),Pp(b),W//8,H//8,Pp(u),Fl(expo),Fl(sat),Fl(ink),Fl(vig)); return u,d
def sprite(u,draw,x0,y0,x1,y1,dep=None,Z=0,light=(1,1,1),fy=0,hh=0):
    H,W=u.shape[:2]; x0,y0,x1,y1=max(0,int(x0)),max(0,int(y0)),min(W,int(x1)+1),min(H,int(y1)+1)
    if x1<=x0 or y1<=y0: return
    sf=cr.ImageSurface(cr.FORMAT_ARGB32,x1-x0,y1-y0); k=cr.Context(sf); k.translate(-x0,-y0); draw(k); a=np.frombuffer(sf.get_data(),"u1"); li=np.array(light,"f4"); L.over(Pp(u),W,H,Pp(a),x1-x0,y1-y0,sf.get_stride(),x0,y0,None if dep is None else Pp(dep),Fl(Z),Pp(li),Fl(fy),Fl(hh))
def man(u,dep,c,at,draw,lamp=None,light=(1.03,1.02,1.02),tilt=0,shade=1,bias=.05):
    H,W=u.shape[:2]; X,Y,k,Z=c.proj(at,W,H)
    if Z<.45: return
    Z=c.proj(np.add(at,(0,1.15,0)),W,H)[3] if tilt else Z
    def sh(q): q.translate(X,Y+.01*k); q.scale(k*.34,k*.05); g=cr.RadialGradient(0,0,0,0,0,1); g.add_color_stop_rgba(0,.02,.04,.10,.6); g.add_color_stop_rgba(1,.02,.04,.10,0); q.set_source(g); q.arc(0,0,1,0,6.3); q.fill()
    if shade: sprite(u,sh,X-.4*k,Y-.08*k,X+.4*k,Y+.1*k)
    def dr(q): q.translate(X,Y); q.scale(k,k); draw(q)
    sprite(u,dr,X-1.0*k,Y-2.3*k,X+1.0*k,Y+.12*k,dep,Z-bias,light,Y,1.8*k)
    if lamp:
        x,y,_,_=c.proj(np.add(at,lamp),W,H); r=.28*k
        def gl(q): g=cr.RadialGradient(x,y,0,x,y,r); g.add_color_stop_rgba(0,1,.95,.78,.55); g.add_color_stop_rgba(.3,1,.95,.78,.2); g.add_color_stop_rgba(1,1,.95,.78,0); q.set_source(g); q.paint()
        sprite(u,gl,x-r,y-r,x+r,y+r)
class Out:
    def __init__(s,fn,W,H,fps,crf=17,preset="fast"): s.p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(fps),"-i","-","-c:v","libx264","-preset",preset,"-crf",str(crf),"-pix_fmt","yuv420p","-movflags","+faststart",fn],stdin=subprocess.PIPE)
    def add(s,u): s.p.stdin.write(u.tobytes())
    def end(s): s.p.stdin.close(); s.p.wait()
