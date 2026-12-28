import sys,os; os.chdir('/home/claude/studio3d'); sys.path.insert(0,'.'); sys.argv=["movie.py","main","0","0","1","270","480","270","480","1","/tmp/T"]; exec(open("movie.py").read().split('if __name__')[0])
import crew
def layer(w,h,f):
    s=cr.ImageSurface(cr.FORMAT_ARGB32,w,h); k=cr.Context(s); k.set_line_cap(1); k.set_line_join(1); f(k); return np.frombuffer(s.get_data(),'u1').reshape(h,s.get_stride()//4,4)[:,:w].astype('f4').copy()
def over(b,a,o=1.): al=a[...,3:]/255*o; b[:]=b*(1-al)+a[...,:3]*o
SW,SH_=1000,2060
# ---------- the screen: a flooding car ----------
cab=cv2.imread('/tmp/T/cab.png').astype('f4'); sc=SH_/1700; cab=cv2.resize(cab,None,fx=sc,fy=sc,interpolation=cv2.INTER_CUBIC); x0=110; s=cab[60:60+SH_,x0:x0+SW].copy()
s=np.clip((s-10)*1.10,0,255)
PL=s.copy(); WL=1490
yy,xx=np.mgrid[:SH_,:SW].astype('f4'); h_=cv2.cvtColor(PL.clip(0,255).astype('u1'),cv2.COLOR_BGR2HSV); q_=((h_[...,0]>4)&(h_[...,0]<34)&(h_[...,1]>120)&(h_[...,2]>90)&(xx>560)&(yy>1000)).astype('u1'); q_=cv2.morphologyEx(q_,cv2.MORPH_CLOSE,np.ones((41,41),'u1')); n_,lb,st_,_=cv2.connectedComponentsWithStats(q_); q_=cv2.dilate((lb==1+st_[1:,4].argmax()).astype('u1'),np.ones((45,45),'u1')); sm=cv2.resize(PL.clip(0,255).astype('u1'),(250,515),interpolation=3); sm=cv2.resize(cv2.inpaint(sm,cv2.resize(q_,(250,515),interpolation=0),5,cv2.INPAINT_TELEA),(SW,SH_),interpolation=2).astype('f4'); w_=cv2.GaussianBlur(q_.astype('f4'),(0,0),6)[...,None]; s=s*(1-w_)+sm*w_; yy,xx=np.mgrid[:SH_,:SW].astype('f4'); wl=WL+13*np.sin(xx/92+.6)+7*np.sin(xx/41+2)
U=1150; MX,MY=490,2590
d=dict(turn=.0,eyes="wide",gaze=(0,.05),mouth="o",open=1.,brow=.95,lift=.09,sweat=1)
crew.stick.NOARM=True; body=pose("hero_car",3.0,d)
def man_(k): k.save(); k.translate(MX,MY); k.scale(U,U); body(k); k.restore()
m=layer(SW,SH_,man_); crew.stick.NOARM=False
sh=cv2.GaussianBlur(m[...,3],(0,0),34)[...,None]/255; s*=1-.45*sh
low=np.clip((yy-wl)/6,0,1)[...,None]
mm=m.copy(); jx=(xx+7*np.sin(yy/38)); ref=cv2.remap(m,jx,yy,1); mm=m*(1-low)+ref*low
al=mm[...,3:]/255*(1-.30*low); s=s*(1-al)+mm[...,:3]*(1-.30*low)
# water over everything below the line
deep=np.clip((yy-wl)/620,0,1)[...,None]; tint=np.array((150,92,14),'f4'); s=np.where(low>0,s*(1-low*(.26+.44*deep))+tint*low*(.26+.44*deep),s)
def surf(k):
    pts=[(x,WL+13*sin(x/92+.6)+7*sin(x/41+2)) for x in range(-5,SW+6,5)]
    for wd_,c,o in((30,(.55,.88,1),.30),(9,(.93,.99,1),.95)):
        k.move_to(*pts[0]); [k.line_to(*q) for q in pts]; k.set_line_width(wd_); k.set_source_rgba(*c,o); k.stroke()
over(s,layer(SW,SH_,surf))
# arms: from the shoulders to palms flat on the glass
def arms(k):
    for q in(-1,1):
        a=(MX+q*150,1585); h=(MX+q*385,1235); 
        for gr,c in((16,(.62,.70,.82)),(0,hx(INK)[:3])):
            k.set_source_rgba(*c,1); k.set_line_width(56+gr); k.move_to(*a); k.curve_to(a[0]+q*120,a[1]+20,h[0]+q*30,h[1]+230,*h); k.stroke(); k.arc(h[0],h[1],66+gr/2,0,6.3); k.fill()
        g=cr.RadialGradient(h[0],h[1],0,h[0],h[1],50); g.add_color_stop_rgba(0,.55,.52,.60,.85); g.add_color_stop_rgba(.75,.42,.38,.46,.7); g.add_color_stop_rgba(1,.2,.16,.2,0); k.set_source(g); k.arc(h[0],h[1],50,0,6.3); k.fill()
        k.set_line_width(6); k.set_source_rgba(1,1,1,.75); k.arc(h[0],h[1],84,3.6,5.2); k.stroke()
A_=layer(SW,SH_,arms); A_*=1-m[...,3:]/255*np.clip((yy-1380)/30,0,1)[...,None]; o=1-.45*low; s=s*(1-A_[...,3:]/255*o)+A_[...,:3]*o
hsv=cv2.cvtColor(PL.clip(0,255).astype('u1'),cv2.COLOR_BGR2HSV); dk=((hsv[...,0]>4)&(hsv[...,0]<34)&(hsv[...,1]>150)&(hsv[...,2]>120)&(xx>560)&(yy>1100)).astype('u1'); dk=cv2.morphologyEx(dk,cv2.MORPH_CLOSE,np.ones((41,41),'u1')); n_,lb,st_,_=cv2.connectedComponentsWithStats(dk); dk=(lb==1+st_[1:,4].argmax()).astype('f4'); dk=cv2.GaussianBlur(dk,(0,0),1.6); dy=34; T_=np.float32(((1,0,0),(0,1,dy))); dk=cv2.warpAffine(dk,T_,(SW,SH_)); du=cv2.warpAffine(PL,T_,(SW,SH_)); ys=np.where(dk.max(1)>.5)[0]; wb=ys[-1]-.24*(ys[-1]-ys[0])+8*np.sin(xx/40); un=np.clip((yy-wb)/8,0,1); dk=dk*(1-.55*un); s=s*(1-dk[...,None])+du*dk[...,None]
# call screen on the glass
top=np.clip(1-yy/700,0,1)[...,None]**.8; s=s*(1-.80*top)+np.array((46,14,10),'f4')*.80*top
bt=np.clip((yy-1650)/380,0,1)[...,None]; s=s*(1-.55*bt)+np.array((40,16,6),'f4')*.55*bt
def ui(k):
    def tx(t,x,y,z,f="Archivo Black",c=(1,1,1),mid=True,glow=0):
        k.select_font_face(f); k.set_font_size(z); e=k.text_extents(t); X=x-(e[2]/2+e[0] if mid else 0); k.move_to(X,y); k.text_path(t); k.set_source_rgba(*c,1); k.fill()
    tx("17:42",70,92,42,mid=False)
    for i in range(4): k.set_source_rgba(1,1,1,1 if i<1 else .30); k.rectangle(760+i*17,92-(12+i*8),11,12+i*8); k.fill()
    k.set_source_rgba(1,1,1,.9); k.set_line_width(4); k.rectangle(850,60,66,32); k.stroke(); k.set_source_rgba(1,.25,.2,1); k.rectangle(855,65,12,22); k.fill()
    tx("911",SW/2,395,300); tx("Calling...  00:41",SW/2,490,68,c=(1,.62,.50))
    X,Y=SW/2,1880; k.set_source_rgba(.93,.20,.16,1); k.arc(X,Y,98,0,6.3); k.fill()
    k.save(); k.translate(X,Y+6); k.new_path(); k.set_source_rgba(1,1,1,1); k.set_line_cap(0); k.set_line_width(25); k.move_to(-50,8); k.curve_to(-30,-20,30,-20,50,8); k.stroke()
    for q in(-1,1): k.save(); k.translate(q*46,9); k.rotate(q*.42); rr(k,-18,-15,36,36,8); k.fill(); k.restore()
    k.restore()
    # crack, top right
    r=np.random.default_rng(8); C=(905,600)
    k.set_source_rgba(1,1,1,.8)
    for a in np.linspace(0,6.28,13)[:-1]:
        x,y=C; a+=r.uniform(-.2,.2); k.move_to(x,y); k.set_line_width(r.uniform(2,4.5))
        for j in range(r.integers(2,5)): a+=r.uniform(-.35,.35); l=r.uniform(35,85); x+=l*cos(a); y+=l*sin(a); k.line_to(x,y)
        k.stroke()
over(s,layer(SW,SH_,ui))
def shine(k):
    for x,w_,o in((120,150,.13),(330,46,.10)): k.move_to(x+420,0); k.line_to(x+420+w_,0); k.line_to(x+w_-330,SH_); k.line_to(x-330,SH_); k.close_path(); k.set_source_rgba(1,1,1,o); k.fill()
over(s,layer(SW,SH_,shine))
# ---------- the phone ----------
bz=34; PW,PH=SW+2*bz,SH_+2*bz; mg=60; TW_,TH_=PW+2*mg,PH+2*mg
def case(k):
    k.save(); k.translate(mg,mg); rr(k,-16,-16,PW+32,PH+32,138); g=cr.LinearGradient(0,0,PW,PH); [g.add_color_stop_rgba(a,*c,1) for a,c in((0,(.75,.86,.92)),(.12,(.20,.25,.30)),(.5,(.42,.50,.56)),(.88,(.10,.13,.17)),(1,(.50,.62,.68)))]; k.set_source(g); k.fill()
    for y,h in((420,130),(600,230)): rr(k,PW+10,y,20,h,8); k.set_source_rgba(.25,.31,.36,1); k.fill()
    rr(k,0,0,PW,PH,122); k.set_source_rgba(.012,.015,.022,1); k.fill(); k.restore()
ph=layer(TW_,TH_,case)
mk=layer(SW,SH_,lambda k:(rr(k,0,0,SW,SH_,94),k.set_source_rgba(1,1,1,1),k.fill()))[...,3:]/255
z=ph[mg+bz:mg+bz+SH_,mg+bz:mg+bz+SW]; z[...,:3]=z[...,:3]*(1-mk)+s.clip(0,255)*mk
def cam_(k): k.translate(TW_/2,mg+bz+74); k.arc(0,0,20,0,6.3); k.set_source_rgba(0,0,0,1); k.fill(); k.arc(-5,-5,5,0,6.3); k.set_source_rgba(.4,.55,.8,1); k.fill()
c_=layer(TW_,TH_,cam_); ph=ph*(1-c_[...,3:]/255)+c_
# ---------- the river ----------
W2,H2=1080,1920
bg=cv2.imread('/tmp/T/deep.png').astype('f4'); Y,X=np.mgrid[:H2,:W2].astype('f4'); bg=cv2.GaussianBlur(bg,(0,0),2.2)
v=np.clip(Y/H2,0,1)[...,None]; bg*=(1.0-.62*v); bg=bg*np.array((1.05,.86,.62),'f4'); r_=np.hypot((X-540)/760,(Y-900)/1150)[...,None]; bg*=np.clip(1.12-.42*r_**2,.2,1.2)
halo=np.exp(-(((X-540)/430)**2+((Y-960)/760)**2)**1.6)[...,None]; bg+=halo*np.array((120,95,30),'f4')*.55
sc=1690/PH; a=math.radians(7.5); R2=np.array(((cos(a),-sin(a)),(sin(a),cos(a))))
cor=[(mg,mg),(mg+PW,mg),(mg+PW,mg+PH),(mg,mg+PH)]; loc=[(-PW/2*.97,-PH/2),(PW/2*.97,-PH/2),(PW/2*1.03,PH/2),(-PW/2*1.03,PH/2)]
dst=np.float32([R2@np.array(q)*sc+np.array((540,972)) for q in loc]); M=cv2.getPerspectiveTransform(np.float32(cor),dst)
ss=2; M2=np.diag((ss,ss,1.))@M; P=cv2.resize(cv2.warpPerspective(ph,M2,(W2*ss,H2*ss),flags=cv2.INTER_AREA if 0 else cv2.INTER_LINEAR),(W2,H2),interpolation=cv2.INTER_AREA)
sd=cv2.GaussianBlur(cv2.warpAffine(P[...,3],np.float32(((1,0,26),(0,1,46))),(W2,H2)),(0,0),38)[...,None]/255; bg*=1-.62*sd
def bub(k,L):
    for x,y,r in L:
        g=cr.RadialGradient(x-r*.3,y-r*.35,r*.1,x,y,r); [g.add_color_stop_rgba(o,.80,.97,1,a_) for o,a_ in((0,.10),(.7,.12),(.92,.55),(1,.85))]; k.set_source(g); k.arc(x,y,r,0,6.3); k.fill()
        k.set_source_rgba(1,1,1,.95); k.save(); k.translate(x-r*.38,y-r*.42); k.rotate(-.7); k.scale(r*.24,r*.13); k.arc(0,0,1,0,6.3); k.restore(); k.fill()
rg=np.random.default_rng(12); back=[(rg.uniform(20,1060),rg.uniform(20,1900),rg.uniform(6,24)) for _ in range(46)]
over(bg,layer(W2,H2,lambda k:bub(k,back)),.7); 
bg=bg*(1-P[...,3:]/255)+P[...,:3]
q=M@np.array((mg+bz+905,mg+bz+600,1)); q=q[:2]/q[2]
fr=[(q[0]+10+rg.normal(0,10+i*2.6),q[1]-i*21-rg.uniform(0,16),rg.uniform(7,15+i*.75)) for i in range(26)]+[(70,1760,44),(1010,1640,34),(38,1560,22),(1040,1810,52),(60,330,30)]
over(bg,layer(W2,H2,lambda k:bub(k,fr)))
g=cv2.GaussianBlur(np.clip(bg-205,0,255),(0,0),24); bg=bg+g*.5
b=bg.clip(0,255).astype('u1'); bl=cv2.GaussianBlur(b,(0,0),1.6); b=cv2.addWeighted(b,1.35,bl,-.35,0)
cv2.imwrite('/tmp/T/thumb.png',b); cv2.imwrite('/tmp/T/t.jpg',cv2.resize(b,(720,1280),interpolation=3),[1,92])
