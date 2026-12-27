"""Put the parts together: no cuts, matched moves. python3 join.py SRC OUT.mp4 [W H]   SRC/{main,main_alt,pedal,bath}/00000.jpg"""
import sys,cv2,numpy as np,json,os,subprocess; NF=int(os.environ.get("NF","1716")); S_,O=sys.argv[1:3]; W,H=[int(x) for x in sys.argv[3:5]] if len(sys.argv)>4 else (1080,1920); FPS=30; sys.argv=["movie.py","none","0","0","1",str(W),str(H),"9","16","1","/tmp/none"]
src=open("movie.py").read(); a=src.index("def text_c"); b=src.index("def show("); c=src.index("wd=json=None"); d=src.index("def pose("); from film import sprite; import cairocffi as cr; from math import pi,sin; CY=.815; exec(src[a:b]); exec(src[c:d].replace("wd=json=None; ",""))
R0=lambda s,f:cv2.imread(f"{S_}/{s}/{f:05d}.jpg"); R=lambda s,f:mainp(f) if s=="main" else R0(s,f); sm=lambda t,a,b:(lambda u:u*u*(3-2*u))(min(1,max(0,(t-a)/(b-a))))
GR=[None]
def gain():   # cabin light: the small light change at 781/782 spread over 14 frames
    if GR[0] is None: a,b=[cv2.GaussianBlur(cv2.resize(R0("main",k),(135,240),interpolation=cv2.INTER_AREA).astype("f4")+6,(0,0),9) for k in(781,782)]; GR[0]=np.log(b/a)
    return GR[0]
GA={}
def ease(u,f,A,B,c,n):   # passing through the windscreen changes the light at once: spread it over 2n frames
    if c not in GA: a,b=[x.reshape(-1,3).astype("f4") for x in(cv2.resize(A,(68,120),interpolation=cv2.INTER_AREA),cv2.resize(B,(68,120),interpolation=cv2.INTER_AREA))]; GA[c]=(a.mean(0),a.std(0),b.mean(0),b.std(0))
    ma,sa,mb,sb=GA[c]; r=np.clip(sb/sa,.6,1.6); k=.5*sm(f,c-n,c+.5) if f<=c else -.5*(1-sm(f,c+.5,c+1+n))
    if abs(k)<.004: return u
    v=u.astype("f4"); T=(v-ma)*r+mb if k>0 else (v-mb)/r+ma; return np.clip(v+(T-v)*abs(k),0,255).astype("u1")
def rush(u,t,b):   # water comes over the lens, bubbles race up
    from math import cos
    g=np.random.default_rng(4); w,h=W//2,H//2; bg=cv2.GaussianBlur(cv2.resize(u,(w,h),interpolation=cv2.INTER_AREA),(0,0),w*.09); y=np.linspace(0,1,h)[:,None,None]; col=(np.array((205,190,96))*(1-y)+np.array((120,84,18))*y).astype("f4"); x=np.linspace(0,1,w)[None,:,None]; rip=1+.10*np.sin(x*9+t*7+y*5)*np.sin(y*14-t*11+x*4); im=np.clip((bg*.22+col*.80)*rip,0,255).astype("u1"); im=np.ascontiguousarray(im[...,::-1])
    def dr(k):
        k.scale(.5,.5)
        for i in range(170):
            X_,Y_,r,v=g.random()*W,g.random()*1.5*H,W*(.004+.055*g.random()**3.2),H*(.9+1.2*g.random()); X_+=W*.012*sin(t*13+i); yy=(Y_-v*t)%(1.5*H)-.2*H; q=cr.RadialGradient(X_-r*.35,yy-r*.35,r*.1,X_,yy,r); q.add_color_stop_rgba(0,1,1,1,.85); q.add_color_stop_rgba(.30,.85,.97,1,.25); q.add_color_stop_rgba(.8,.75,.93,.97,.18); q.add_color_stop_rgba(1,1,1,1,.75); k.set_source(q); k.arc(X_,yy,r,0,6.3); k.fill()
    sprite(im,dr,0,0,w,h); im=cv2.resize(im[...,::-1],(W,H),interpolation=cv2.INTER_CUBIC); yy=np.linspace(0,1,H)[:,None]; xx=np.linspace(0,1,W)[None]
    lv=1.12-1.30*b[0]+.022*np.sin(xx*11+t*9)+.012*np.sin(xx*23-t*13) if b[1]==0 else None   # rising line
    m=np.clip((yy-lv)*60,0,1) if b[1]==0 else np.full((H,W),1-b[1]); m=m[...,None].astype("f4"); o=u*(1-m)+im*m
    if b[1]==0: e=np.exp(-((yy-lv)*95)**2)[...,None]*.5; o=o*(1-e)+255*e
    return np.clip(o,0,255).astype("u1")
def mainp(f):
    if 878<f<=883: return R0("main",878)
    u=R0("main",f)
    if u is None: return u
    if 774<=f<=790: k=.5*sm(f,773,781.5) if f<782 else -.5*(1-sm(f,781.5,790.5)); G=cv2.resize(np.exp(gain()*k),(W,H),interpolation=cv2.INTER_CUBIC); u=np.clip((u.astype("f4")+6)*G-6,0,255).astype("u1")
    if 554<=f<=570: u=ease(u,f,R0('main',561),R0('main',562),561,7)
    if 617<=f<=634: u=ease(u,f,R0('main',625),R0('main',626),625,8)
    if 552<=f<=584 or 608<=f<=636: u=mblur(u,R0("main",f+1))
    if 1516<=f<=1556: u=rush(u,(f-1510)/FPS,(sm(f,1522,1530.2),sm(f,1531,1548)))
    if 1044<=f<=1078: u=rush(u,(f-1040)/FPS,(sm(f,1043,1055),sm(f,1064,1079)))
    return u
DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def mblur(u,v,am=.5):   # a real shutter: the picture smears along its own movement while the camera turns fast
    if u is None or v is None: return u
    a,b=[cv2.cvtColor(cv2.resize(x,(W//4,H//4),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY) for x in(u,v)]; fl=cv2.GaussianBlur(DIS.calc(a,b,None),(0,0),6); mg=float(np.median(np.hypot(fl[...,0],fl[...,1])))*4; k=am*min(1,max(0,(mg-14)/30))
    if k<=.02: return u
    fl=cv2.resize(fl,(W,H),interpolation=cv2.INTER_LINEAR)*4; y,x=np.mgrid[:H,:W].astype("f4"); s=np.zeros((H,W,3),"f4"); n=9
    for q in np.linspace(-.5,.5,n): s+=cv2.remap(u,x+fl[...,0]*float(q*k),y+fl[...,1]*float(q*k),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    return np.clip(s/n,0,255).astype("u1")
def zoom(im,k,cx=.5,cy=.5): M=np.float32([[k,0,(1-k)*cx*W],[0,k,(1-k)*cy*H]]); return cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def blurz(im,k): return cv2.addWeighted(im,.5,zoom(im,1+k),.5,0) if k>.004 else im
def mix(A,B,u,cx=.5,cy=.5,z=.22): return cv2.addWeighted(blurz(zoom(A,1+z*u,cx,cy),.05*sin(pi*u)),1-u,blurz(zoom(B,1/(1+z*.0)*(1+z*.55*(1-u)),cx,cy),.04*sin(pi*u)),u,0)
def duckpos(im):
    q=cv2.cvtColor(cv2.resize(im,(W//4,H//4),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2HSV); m=cv2.inRange(q,(22,150,150),(34,255,255)); n,l,st,ce=cv2.connectedComponentsWithStats(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),"u1")))
    if n<2: return None
    i=1+int(np.argmax(st[1:,4])); x,y,w,h=st[i,:4]; return np.array(((x+w/2)*4,(y+h/2)*4,max(h*4.,W*.12)))
def duckmix(A,B,u):
    a,b=duckpos(A),duckpos(B)
    if a is None or b is None: return mix(A,B,u,z=.1)
    c=a*(1-u)+b*u; o=[]
    for im,d in((A,a),(B,b)): k=np.clip(c[2]/d[2],.7,1.45); o.append(cv2.warpAffine(im,np.float32([[k,0,c[0]-k*d[0]],[0,k,c[1]-k*d[1]]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE))
    return cv2.addWeighted(o[0],1-u,o[1],u,0)
def header(im):
    h=int(H*.085); q=im.copy(); cv2.rectangle(q,(0,0),(W,h),(26,20,14),-1); cv2.putText(q,"HOME   12 min",(int(W*.24),int(h*.72)),cv2.FONT_HERSHEY_DUPLEX,W/1080*2.1,(255,255,255),max(1,int(W/1080*4)),cv2.LINE_AA); return q
from hook import X,Bf
def get(f):
    if f<91: return R("main",f)
    if f>=Bf: return R("main_alt",143) if f-X==143 else old(f-X)
    A=R("hook",f); t=f/FPS
    if 99<=f<=114: A=ease(A,f,R('hook',106),R('hook',107),106,7)
    if f<125: A=mblur(A,R("hook",f+1))
    if t<4.42: return A
    Q=np.float32(json.load(open(f"{S_}/hq/{f:05d}.json"))); B=R("main_alt",f-X); u=sm(t,4.42,4.78); z=sm(t,4.62,5.62); full=np.float32([[0,0],[W,0],[W,H],[0,H]])
    c0=Q.mean(0); k0=np.linalg.norm(Q[1]-Q[0])/W; k=np.exp(np.log(1/k0)*z); ce=c0*(1-z)+np.float32([W/2,H/2])*z; Mz=np.float32([[k,0,ce[0]-k*c0[0]],[0,k,ce[1]-k*c0[1]]]); A2=cv2.warpAffine(A,Mz,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    q=Q@Mz[:,:2].T+Mz[:,2]; e=z**3; q=q*(1-e)+full*e; hd=1-sm(t,4.95,5.35); Bh=cv2.addWeighted(header(B),hd,B,1-hd,0); P=cv2.getPerspectiveTransform(full,q.astype("f4")); w=cv2.warpPerspective(Bh,P,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); m=cv2.warpPerspective(np.full((H,W),255,"u1"),P,(W,H)); m=(cv2.GaussianBlur(m,(0,0),1.2).astype("f4")/255*u); 
    if z>.985: m=np.maximum(m,(z-.985)/.015)
    m=m[...,None]; return (A2*(1-m)+w*m).astype("u1")
def old(f):
    t=f/FPS
    if t<6.52: return R("main",f)
    if t<6.92: return mix(R("main",f),R("pedal",f),sm(t,6.52,6.92),.55,.55)
    if t<9.60 or (t<10 and not os.path.exists(f"{S_}/main/{f:05d}.jpg")): return R("pedal",f)
    if t<9.98 and os.path.exists(f"{S_}/main/{f:05d}.jpg"): return mix(R("pedal",f),R("main",f),sm(t,9.60,9.98),.5,.40)
    if t<29.0: return R("main",f)
    if t<29.4: return duckmix(R("main",f),R("bath",f),sm(t,29.0,29.4))
    if t<30.72: return R("bath",f)
    if t<31.08: return duckmix(R("bath",f),R("main",f),sm(t,30.72,31.08))
    return R("main",f)
if __name__=="__main__":
    N=int(sys.argv[-1]) if False else NF; p=subprocess.Popen(f"ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i audio/mix.wav -map 0:v -map 1:a -c:v libx264 -preset medium -crf 17 -maxrate 24M -bufsize 40M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 224k -shortest -movflags +faststart {O}".split(),stdin=subprocess.PIPE)
    for f in range(N): u=np.ascontiguousarray(get(f)[...,::-1]); caption(u,f/FPS); p.stdin.write(u.tobytes())
    p.stdin.close(); p.wait(); print("ok")
