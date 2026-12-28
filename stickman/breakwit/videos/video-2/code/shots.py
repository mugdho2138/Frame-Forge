from sets import *; from stickman.sable.poses import POSES; from dataclasses import replace; from cast import sable
sys_k=float(sys.argv[2]); spp=int(sys.argv[3]); S=lambda fn,*a,**q:shoot(f"out/s{fn}.png",*a,k=sys_k,spp=spp,**q)
WK=POSES["moving"]["walk"]; SIT=dict(hips=(0,.50,-.05),lf=(-.20,.04,.34),rf=(.20,.04,.34),lk=(-.3,.6,1),rk=(.3,.6,1),ground=False); F=dict(lh="fist",rh="fist")
def s01():
    start(); exterior((-24,24),beam=(4,-9,0)); sky(.125); e,a,l=(2.3,-14.6,1.05),(-.5,2,5.0),22
    p=scr(e,a,l,.02,4.3); actor("sable",replace(WK,view=30,face="calm",head=(-12,6,0),scarf=16),p,e); area((-2,-16,5),(p[0],p[1],1),2,210,(.75,.85,1)); area((3,-6,5),(p[0],p[1],1.2),1,260,(1,.74,.42)); S("01",e,a,l,expo=.85)
def s02():
    start(); exterior((-24,24),beam=(8,-6,0)); sky(.125); e,a,l=(-4.6,-13.5,1.52),(1.6,0,2.35),30
    actor("sable",Pose(view=52,face="shocked",head=(4,0,0),scarf=172),scr(e,a,l,-.50,1.75),e); w=scr(e,a,l,.44,5.6); actor("wife",Pose(view=-62,lf=(-.10,.09,-.26),rf=(.10,.04,.28),lk=(0,0,1),lw=(-.24,.93,.16),rw=(.24,.93,-.14),ground=False,face="calm",mouth="flat"),w,e)
    area((w[0]-2,w[1]-3,4.5),(w[0],w[1],1),1.2,330,(1,.84,.62)); area((e[0]-2,e[1]-1,3),scr(e,a,l,-.4,1.8,1.4),1.5,75,(.72,.84,1)); S("02",e,a,l,expo=.75,fstop=5.6,focus=scr(e,a,l,0,2.6,1.5))
def s03():
    start(); exterior((-24,24),beam=(8,-6,0)); sky(.125); e,a,l=(1.2,-12.6,1.50),(-1.4,0,1.60),52
    actor("sable",Pose(view=10,face="shocked",scarf=170),scr(e,a,l,0,1.0),e,px=6,box=(-150,-560,300,330)); area((e[0]+1.5,e[1]-.6,2.6),scr(e,a,l,0,1.0,1.55),.8,34,(.78,.88,1)); area((e[0]-2.4,e[1]+2.2,2.2),scr(e,a,l,0,1.0,1.55),.5,60,(1,.72,.40)); S("03",e,a,l,expo=.8,fstop=2.2,focus=scr(e,a,l,0,1.0,1.5))
def s04():
    start(); bricks("hb",(.24,.24,.25),(.21,.21,.22),(.13,.13,.14),.5,.16,.85,.012); B(-40,-40,-.1,40,40,0,"asph",0); B(-40,2.4,-.1,40,40,.06,"grass",0); B(-2.6,2.4,0,2.6,7,.07,"conc2",0)
    B(-7,7,0,7,14,3.4,"hb",.02); o=box((-7.6,6.4,3.4),(7.6,14.6,3.6),M["dark"],.02); cyl((0,10.5,4.9),7.4,2.7,"dark",(0,0,pi/4),.3); B(-1.9,6.93,0,1.9,7.0,2.4,"white",.01); [B(-1.9,6.9,z,1.9,6.94,z+.03,"dark",0) for z in(.6,1.2,1.8)]
    for x in(-4.6,4.6): B(x-.75,6.9,1.0,x+.75,6.98,2.3,"white",.01); B(x-.66,6.88,1.08,x+.66,6.92,2.22,"warm" if x<0 else "cglass",0); B(x-.02,6.86,1.08,x+.02,6.9,2.22,"white",0); B(x-.66,6.86,1.63,x+.66,6.9,1.67,"white",0)
    car((-.75,2.2,0),pi+.42,(.20,.23,.27)); car((3.9,7.0-1.2,0),-.35,(.03,.03,.035))
    import cairocffi as cr; n=1024; s=cr.ImageSurface(cr.FORMAT_ARGB32,n,n); k=cr.Context(s); rg=np.random.default_rng(4); k.set_source_rgba(.30,.008,.01,1)
    for _ in range(190):
        a=rg.normal(.5,.9); d=abs(rg.normal(0,250)); x,y=400+cos(a)*d,430-sin(a)*d*.8; r=max(2,rg.exponential(9)*(1-d/900)); k.save(); k.translate(x,y); k.rotate(-a); k.scale(1+d/260,1); k.arc(0,0,r,0,6.3); k.restore(); k.fill()
    for x,y,ln,wd in((352,440,310,15),(395,430,420,19),(440,450,230,12),(480,420,340,10),(320,470,150,9)): k.set_line_width(wd); k.set_line_cap(1); k.move_to(x,y); k.curve_to(x+5,y+ln*.3,x-5,y+ln*.6,x+2,y+ln); k.stroke(); k.arc(x+2,y+ln,wd*.75,0,6.3); k.fill()
    k.set_line_width(46); k.set_line_cap(1); k.move_to(330,435); k.curve_to(390,400,450,440,520,405); k.stroke(); s.write_to_png("tex/blood.png")
    e,a,l=(2.0,-3.9,1.45),(-.15,2.6,1.42),27
    # blood on the wing facing us: a decal a hair above the bodywork, laid on by shrinkwrap
    c=[o for o in bpy.data.objects if o.name.startswith("car")][0]; dl=pic((-.75+-.2,-.6,1.45),(.75,-.95,1.45),(.75,-.95,.15),(-.95,-.6,.15),"tex/blood.png",rough=.12)
    me=dl.data; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=60,use_grid_fill=True); bm.to_mesh(me); q=dl.modifiers.new("s","SHRINKWRAP"); q.target=c; q.wrap_method="PROJECT"; q.use_project_y=True; q.use_positive_direction=True; q.use_negative_direction=True; q.offset=.006
    for i,(x,y) in enumerate(((.9,-1.35),(-1.0,-1.75),(1.95,-.3))): cyl((x,y,.10),.10,.20,"yell",(0,0,pi/4),.035); words(str(i+1),.085,(x+.01,y-.086,.09),"black",(pi/2-.33,0,.25),.002)
    [ball((x,y,.002),r,"blood",(1.4,1,.03)) for x,y,r in((.55,-1.15,.16),(.80,-1.02,.07),(.30,-1.35,.05),(.62,-1.42,.035),(1.02,-1.2,.03))]
    tp=mat("tape",(.75,.55,.03),.4); 
    def tape(p,q,sag):
        P=[Vector(p).lerp(Vector(q),i/30)+Vector((0,0,-sag*4*(i/30)*(1-i/30))) for i in range(31)]; me=bpy.data.meshes.new("tp"); V=[v+Vector((0,0,z)) for v in P for z in(.045,-.045)]; me.from_pydata(V,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(30)]); me.materials.append(tp); link(bpy.data.objects.new("tp",me)); u=(Vector(q)-Vector(p)).normalized(); an=math.atan2(u.y,u.x)
        for j in range(1,30,9): words("POLICE LINE  DO NOT CROSS",.045,P[min(j+3,30)]+Vector((u.y*.006,-abs(u.x)*.006,0)),"black",(pi/2,0,an),.0006)
    tape((-2.4,-1.75,.98),(3.2,-1.35,1.02),.10)
    for x,y in((-2.4,-1.75),(3.2,-1.35)): cyl((x,y,.5),.035,1.02,"steel"); cyl((x,y,.02),.16,.04,"dark")
    J=actor("sable",Pose(view=-24,face="sad",lw=(-.10,.98,-.16),rw=(.10,.98,-.16),le=(-1,0,-.4),re=(1,0,-.4),head=(6,14,0),scarf=20),scr(e,a,l,.40,4.6),e); actor("guard",Pose(view=-34,face="cold",lw=(-.24,1.22,.24),le=(-1,-.5,-.2),lh="grip",hips=(0,.912,0)),scr(e,a,l,.80,5.2),e)
    for p,c_ in(((-6,-1,2.4),(.05,.15,1)),((6.2,-.5,2.6),(1,.03,.03))): spot(p,(0,1.5,1),4200,c_,95,.15,.8)
    area((1,-6,5),(0,2,0),3,330,(.65,.76,1)); area((-1,6.7,3.1),(-1,3,0),1.5,120,(1,.76,.45)); sky(.05,tint=(.35,.5,1.0)); S("04",e,a,l,expo=.75)
def s05():
    start(); g=mat("floorw",(.17,.09,.045),.38,bump=((9,.2,.003),),col2=(.09,.045,.022),vscale=2.5)
    for i in range(-14,15):
        x=i*.14; o=B(x,-3,-.05,x+.137,5,0,g,.002)
    B(-3,3.6,0,3,3.7,3,"white",0); B(-3,3.56,0,3,3.6,.14,"white",.01)
    # the bed above us: slats, frame, a hanging sheet
    B(-1.1,.0,.46,1.1,1.95,.52,"matt",.02); [B(-1.05,y,.425,1.05,y+.09,.455,"wood",.004) for y in np.arange(.1,1.9,.2)]; B(-1.12,1.9,.385,1.12,1.96,.47,"wood",.01); [B(x-.04,y-.04,0,x+.04,y+.04,.3,"wood",.008) for x in(-1.02,1.02) for y in(.16,1.86)]
    me=bpy.data.meshes.new("sheet"); n=140; V=[]; Q=[]
    for i in range(n+1):
        x=-1.2+2.4*i/n
        for j,z in enumerate(np.linspace(.60,.40+.018*sin(x*7)+.012*sin(x*19),12)): V.append((x,1.99+.018*sin(x*31)*(1-(z-.38)/.3)+.008*sin(x*67),z))
    for i in range(n):
        for j in range(11): Q.append((i*12+j,i*12+j+1,i*12+j+13,i*12+j+12))
    me.from_pydata(V,[],Q); me.materials.append(M["white"]); [setattr(p,"use_smooth",True) for p in me.polygons]; link(bpy.data.objects.new("sheet",me))
    # kitchen knife, 32 cm, lying with its edge towards us
    with_=[]; before=set(bpy.data.objects); prof=[(0,.0),(.0,.042),(.10,.041),(.15,.034),(.185,.018),(.202,0)]; bl=bpy.data.meshes.new("blade"); th=.0012; V=[(x,y,z) for z in(-th,th) for x,y in prof]; m_=len(prof); Fz=[tuple(range(m_))[::-1],tuple(range(m_,2*m_))]+[(i,(i+1)%m_,m_+(i+1)%m_,m_+i) for i in range(m_)]; bl.from_pydata(V,[],Fz); bl.materials.append(mat("bladem",(.66,.68,.70),.30,.35,bump=((60,.05,.001),),col2=(.30,.012,.012),vscale=9,spread=(.55,.60))); link(bpy.data.objects.new("blade",bl))
    B(-.012,.001,-.008,.002,.036,.008,"steel",.002); B(-.128,.004,-.010,-.010,.033,.010,"black",.006); [cyl((x,.018,.0),.0042,.0215,"steel") for x in(-.10,-.07,-.04)]
    pr=bpy.data.objects.new("knife",None); link(pr)
    for o in set(bpy.data.objects)-before:
        if o is not pr: o.parent=pr
    pr.location=(.02,.56,.018); pr.rotation_euler=(radians(12),0,radians(17)); pr.scale=(1.75,1.75,1.75)
    rr=random.Random(3); [ball((-.02+rr.gauss(0,.16),.58+rr.gauss(0,.09),.0006),rr.uniform(.004,.02),"blood",(1.3,1,.05)) for _ in range(34)]; ball((.10,.60,.0005),.055,"blood",(1.6,.8,.02))
    for _ in range(0): ball((rr.uniform(-.8,.8),rr.uniform(.2,1.7),.003),rr.uniform(.002,.006),"matt",(1.6,1,.6))
    # shoes and torch of the officer who finds it
    e,a,l=(.03,-.22,.205),(.0,1.0,.135),27; actor("guard",Pose(view=-8,face="serious",lf=(-.15,.05,0),rf=(.15,.05,.05)),(.40,2.30,0),e,px=4)
    J=(-.42,2.12,.16); d=(Vector((.05,.50,.02))-Vector(J)).normalized(); c=cyl(Vector(J)-d*.09,.021,.17,"dark"); c.rotation_euler=d.to_track_quat("Z","Y").to_euler(); c=cyl(Vector(J)+d*.02,.024,.06,"dark",r2=.034); c.rotation_euler=d.to_track_quat("Z","Y").to_euler(); ball(Vector(J)+d*.05,.03,"cool",(1,1,1)); spot(Vector(J)+d*.09,(.05,.50,.01),150,(1,.95,.82),50,.012,.6)
    from cast import PAPER; 
    area((.3,1.6,.30),(.40,2.3,.12),.3,5,(1,.93,.84)); area((0,2.9,2.2),(0,2.2,0),1.4,26,(1,.80,.55)); area((-.3,.95,.36),(.05,.5,0),.45,3.0,(.8,.9,1)); area((-.9,-.3,.30),(0,.5,0),.3,3.2,(.5,.66,1)); area((.7,.05,.30),(0,.5,.03),.2,1.6,(1,.86,.7)); dark((.1,.14,.25),.08); S("05",e,a,l,expo=.9,fstop=9,focus=(-.05,.66,.02))
def s06():
    start(); cell(); cellbars(-.02,False); e,a,l=(.38,-.62,1.30),(-.30,1.8,1.10),22
    actor("sable",Pose(view=30,lean=(27,0),slump=8,lw=(-.02,.74,.40),rw=(.06,.71,.42),le=(-1,-.4,.2),re=(1,-.4,.2),lh="grip",rh="grip",head=(-14,8,0),face="tired",scarf=80,**SIT),(-.46,1.62,.06),e,glow=.12,contact=False); area((.8,-.6,2.5),(-.5,1.7,.9),.7,24,(1,.84,.62)); dark((.3,.4,.6),.10); S("06",e,a,l,expo=.55)
def s07():
    global BEAM
    start(); exterior((-24,-3.4+0),cars=True,beam=(8,-6,0)); sky(.125,rz=.4); X=-12.6; e,a,l=(X+.95,2.55,1.0),(X-.05,-.3,3.05),24
    P=replace(POSES["moving"]["climb"],lean=(4,0),head=(6,-8,0),view=0,scarf=168,lk=(-.9,.2,.6),rk=(.9,.2,.6)); p=(X,-.12,1.32); actor("sable",P,p,e,contact=False,glow=.10)
    spot((X+7,10,9),(X,0,2.9),5200,(.82,.91,1),24,.08,.5); area((X-3,-4,6),(X,0,3),1.5,230,(1,.74,.42)); S("07",e,a,l,expo=.55,roll=.05)
def s08():
    start(); exterior((-24,-3.4),beam=(-13.5,-1,3.5)); sky(.125); X=-12.0; e,a,l=(X-2.35,-2.75,4.55),(X+1.0,2.6,5.35),23
    P=Pose(view=56,hips=(0,1.02,0),lean=(26,0),slump=8,lf=(-.12,.42,-.30),lk=(-.1,.1,1),rf=(.14,.62,.42),rk=(.2,.8,.7),lw=(-.18,1.10,.44),rw=(.20,1.08,.40),le=(-.6,-.2,-.6),re=(.6,-.2,-.6),lh="grip",rh="grip",head=(-14,-6,0),ground=False,face="determined",scarf=176)
    actor("sable",P,(X-.55,-.06,3.42),e,contact=False); spot((X-9,-8,9),(X,0,4.6),2600,(.80,.90,1),26,.1,.6); S("08",e,a,l,expo=.75)
def room(**q): start(); visiting(**q); desk(); dark((.5,.6,.7),.06)
SW=dict(hips=(0,.50,-.05),lf=(-.12,.04,.30),rf=(.12,.04,.30),lk=(-.1,.6,1),rk=(.1,.6,1),ground=False)
def guard_at_desk(e,view=-55,f="cold",m="",**q): actor("guard",Pose(view=view,face=f,mouth=m,lw=(-.16,.80,.36),rw=(.16,.80,.36),le=(-1,-.4,-.2),re=(1,-.4,-.2),lh="fist",rh="fist",head=(0,q.pop("nod",10),0),**SIT),(3.50,-4.62,.20),e,contact=False,**q)
def s09():
    room(); e,a,l=(-.42,.98,1.50),(-.98,-2.6,1.30),23
    actor("wife",Pose(view=6,lean=(5,0),face="calm",mouth="flat",lf=(-.15,.04,0),rf=(.15,.04,0),ground=False),(-.72,-.62,-.27),e,contact=False,px=4)
    actor("sable",Pose(view=16,face="shocked",lw=(-.30,.95,.06),rw=(.30,.95,.06),scarf=30,**F),(-1.95,-2.9,0),e); area((-1.4,.9,2.6),(-.8,-.8,1.2),.6,12,(.9,.96,1)); area((-.8,-2.2,2.6),(-.75,-.7,1.2),.6,24,(1,.92,.82)); S("09",e,a,l,expo=.4)
def s10():
    room(skip=(1,2)); e,a,l=(-2.45,-.06,1.40),(-.75,.075,1.38),27
    w=actor("wife",Pose(view=-75,lean=(16,0),head=(0,-2,0),face="proud",mouth="kiss",lw=(-.12,1.00,.22),rw=(.12,1.20,.36),le=(-.6,-1,0),re=(.6,-1,0),lh="flat",rh="flat",ld=(0,1,.2),rd=(0,1,.2)),(-.75,-.42,0),e,contact=False,px=4.5); hy=w["head"].y; w["obj"].location.y+=(-.016-.150*.955)-hy
    p=actor("inmate",Pose(view=68,lean=(-3,0),face="terrified",lw=(-.16,.90,.10),rw=(.16,.90,.10),head=(0,-2,0),**F),(-.75,.36,-.02),e,contact=False,px=4.5)
    area((-1.5,-1.3,2.5),(-.75,-.3,1.4),.5,26,(1,.90,.78)); area((-1.5,1.5,2.5),(-.75,.5,1.4),.5,22,(.70,.86,1)); S("10",e,a,l,expo=.35,fstop=4)
def kissmark():
    import cairocffi as cr; n=512; s=cr.ImageSurface(cr.FORMAT_ARGB32,n,n); k=cr.Context(s); rg=np.random.default_rng(2)
    def lip(up):
        k.new_path()
        if up: k.move_to(80,250); k.curve_to(140,190,190,140,225,150); k.curve_to(245,155,250,170,256,172); k.curve_to(262,170,267,155,287,150); k.curve_to(322,140,372,190,432,250); k.curve_to(350,236,300,228,256,234); k.curve_to(212,228,160,236,80,250)
        else: k.move_to(96,268); k.curve_to(160,262,210,256,256,260); k.curve_to(302,256,352,262,416,268); k.curve_to(370,340,310,372,256,372); k.curve_to(202,372,142,340,96,268)
        k.close_path()
    for u in(1,0): lip(u); k.set_source_rgba(.62,.02,.05,.92); k.fill()
    k.set_operator(cr.OPERATOR_DEST_OUT)
    for i in range(90): x=rg.uniform(90,430); y=rg.choice((200,315)); k.set_line_width(rg.uniform(1.5,4.5)); k.set_source_rgba(0,0,0,rg.uniform(.4,1)); k.move_to(256+(x-256)*.85,y-rg.uniform(20,60)); k.line_to(256+(x-256)*1.05,y+rg.uniform(20,60)); k.stroke()
    s.write_to_png("tex/kiss.png"); f=np.zeros((512,512,4),"f4"); yy,xx=np.mgrid[0:512,0:512]; d=np.exp(-((xx-256)**2+((yy-270)*1.1)**2)/150**2); f[...,:3]=.8; f[...,3]=d*.34
    from PIL import Image; Image.fromarray((f*255).astype("u1")).save("tex/fog.png")
def s11():
    room(); kissmark(); e,a,l=(-.60,-.78,1.40),(-.76,.8,1.33),27; 
    pic((-.73,-.0145,1.55),(-.33,-.0145,1.55),(-.33,-.0145,1.15),(-.73,-.0145,1.15),"tex/fog.png",shadow=False); pic((-.585,-.017,1.40),(-.475,-.017,1.40),(-.475,-.017,1.30),(-.585,-.017,1.30),"tex/kiss.png",shadow=False)
    actor("inmate",Pose(view=6,face="terrified",lean=(-2,0),head=(0,0,0),lf=(-.15,.04,0),rf=(.15,.04,0),ground=False),(-.80,.40,-.20),e,contact=False,px=4.5)
    g=actor("wife",Pose(view=-20,face="smug",mouth="smile",**SW),(-.10,1.9,.18),e,contact=False,shadow=False,px=3); m=g["obj"].data.materials[0]; N,L=m.node_tree.nodes,m.node_tree.links; p=N["Principled BSDF"]; t=[n for n in N if n.type=="TEX_IMAGE"][0]; q=N.new("ShaderNodeMath"); q.operation="MULTIPLY"; q.inputs[1].default_value=.26; L.new(t.outputs[1],q.inputs[0]); L.new(q.outputs[0],p.inputs["Alpha"]); g["obj"].location.y-=1.86; g["obj"].scale=(1,1,1)
    bpy.data.objects.remove(g["obj"]) ; area((-1.4,1.2,2.5),(-.9,.8,1.3),.5,16,(.75,.88,1)); S("11",e,a,l,expo=.3,fstop=8,focus=(-.8,.3,1.3))
def photo():
    from PIL import Image,ImageFilter; from cast import make as mk; n=900; h=1080; y,x=np.mgrid[0:h,0:n].astype("f4"); t=y/h; im=np.dstack((.55+.25*t,.74+.12*t,.90-.05*t)); rg=np.random.default_rng(8)
    for cx,cy,r,c in[(rg.uniform(0,n),rg.uniform(420,560),rg.uniform(90,190),(.26+rg.uniform(-.04,.06),.45+rg.uniform(-.05,.08),.20)) for _ in range(26)]: m=np.clip((r-np.hypot(x-cx,y-cy))/14,0,1)[...,None]; im=im*(1-m)+np.array(c)*m*(1-.25*(y[...,None]-cy)/r)
    g=np.clip((y-640)/8,0,1)[...,None]; im=im*(1-g)+np.dstack((.36+.1*np.sin(x*.05+y*.1)*.2,.60+0*x,.26+0*x))*g; im=cv2_blur(im.astype("f4"),7)
    # swing
    import cv2
    for X in(300,600): cv2.line(im,(X,0),(X,760),(.45,.42,.38),7,cv2.LINE_AA)
    cv2.rectangle(im,(270,750),(630,778),(.55,.16,.12),-1,cv2.LINE_AA)
    s,mpp,an,J=mk("girl",Pose(view=0,lw=(-.33,1.28,.06),rw=(.33,1.28,.06),le=(-1,-.4,0),re=(1,-.4,0),lh="grip",rh="grip",lf=(-.12,.10,.30),rf=(.12,.10,.30),hips=(0,.56,0),lk=(-.1,.5,1),rk=(.1,.5,1),ground=False),3.0); H,W=s.shape[:2]; ox,oy=int(450-an[0]),int(770-J["hips"][1]-20); 
    Y0,X0=max(0,oy),max(0,ox); Y1,X1=min(h,oy+H),min(n,ox+W); q=s[Y0-oy:Y1-oy,X0-ox:X1-ox]; al=q[...,3:]; im[Y0:Y1,X0:X1]=im[Y0:Y1,X0:X1]*(1-al)+q[...,:3]*al; im=im*np.array((1.05,1.0,.88)); out=np.ones((1330,1020,3),"f4")*np.array((.93,.91,.86)); out[60:60+h,60:60+n]=im
    a=np.ones(out.shape[:2]+(1,)); Image.fromarray((np.dstack((out,a)).clip(0,1)*255).astype("u1")).save("tex/photo.png")
def cv2_blur(i,s): import cv2; return cv2.GaussianBlur(i,(0,0),s)
def s12():
    room(); photo(); e,a,l=(-.66,.86,1.38),(-.72,-.8,1.33),26
    J=actor("wife",Pose(view=-6,lean=(6,0),face="smug",mouth="smile",lw=(-.30,1.50,.36),le=(-1,-.6,-.1),lh="flat",ld=(.1,1,.1),lf=(-.15,.04,0),rf=(.15,.04,0),ground=False),(-.80,-.42,-.22),e,contact=False,px=4.5)
    h=J["lwr"]; print("hand",h); E=Vector(e); d=h-E; q=E+d*((-.016-E.y)/d.y); c=q+Vector((0,0,.045)); w,hh=.072,.094; ro=-.10; f=lambda x,z:(c.x-(x*cos(ro)-z*sin(ro)),.0135,c.z+x*sin(ro)+z*cos(ro)); pic(f(-w,hh),f(w,hh),f(w,-hh),f(-w,-hh),"tex/photo.png",rough=.3)
    actor("sable",Pose(view=14,face="shocked",scarf=172,**F),(-1.98,-3.0,0),e); area((-1.2,.8,2.5),(-.7,-.5,1.3),.5,9,(.92,.96,1)); area((-.9,-1.6,2.6),(-.8,-.45,1.3),.5,18,(1,.90,.78)); S("12",e,a,l,expo=.4,fstop=9,focus=(-.7,-.16,1.3))
def s13():
    room(); e,a,l=(1.45,-5.45,1.52),(3.25,-4.40,1.42),25
    guard_at_desk(e,-40,"serious",nod=24); actor("sable",Pose(view=52,face="suspicious",head=(0,4,0),rw=(.18,1.06,.34),re=(.8,-.8,-.3),rh="fist",lh="fist",scarf=170),scr(e,a,l,-.50,1.55),e)
    area((2.80,-4.55,1.10),(3.6,-4.55,1.25),.42,13,(.50,.78,1),sy=.3); area((1.4,-3.6,2.7),(2.4,-4.6,1.3),.6,14,(1,.93,.82)); S("13",e,a,l,expo=.4)
def s14():
    room(skip=()); e,a,l=(1.75,-4.3,1.46),(-.42,-.95,1.40),36
    actor("sable",Pose(view=8,face="shocked",head=(0,4,0),scarf=12),scr(e,a,l,.42,1.22),e,px=5); actor("wife",Pose(view=34,face="devious",mouth="smile",**SW),(-.72,-1.05,.08),e,s=1.0)
    actor("inmate",Pose(view=40,face="crying",lw=(-.18,.88,.34),rw=(.18,.88,.34),lh="fist",rh="fist",**SIT),(-.80,.80,.10),e,contact=False)
    for o in bpy.data.objects:
        if o.type=="LIGHT": o.data.energy*=.42
    p=scr(e,a,l,.3,1.2,1.5); area((e[0]+.7,e[1]-.2,1.9),p,.4,7,(.62,.80,1)); spot((-.8,-1.7,2.85),(-.8,-.8,.9),150,(.95,.97,1),62,.12,.6); S("14",e,a,l,expo=.6,fstop=9,focus=p)
for n in sys.argv[1].split(","): globals()["s"+n]()
