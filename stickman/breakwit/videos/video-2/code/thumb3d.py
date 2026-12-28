"""3D thumbnails of video 2, built with the banner's own prison (world3d.py) and rendered in Cycles.
   blender -b --factory-startup --python thumb3d.py -- A|B OUT.png SCALE SAMPLES ASSETS_DIR     (needs SABLE, the folder that holds stickman/sable)"""
import sys,os,json; HERE=os.path.dirname(os.path.abspath(__file__)); a=sys.argv[sys.argv.index("--")+1:]; KIND=a[0]
sys.argv=["world3d","banner",os.path.abspath(a[1]),a[2],a[3],os.path.abspath(a[4])]
src=open(os.environ["SABLE"]+"/stickman/sable/world3d.py",encoding="utf8").read().split("# ── the two pictures ──")[0]
src=src.replace("/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf",HERE.replace("\\","/")+"/fonts/Anton-Regular.ttf"); exec(src)
RW,RH=1080,1920; Y0=0.0; DIST=17.0; CAMZ=-5.2
RUBY=mat("ruby letters",(.66,.010,.008),.55,bump=((40,.10,.004),)); IVORY=mat("ivory letters",(.93,.91,.86),.38,bump=((40,.10,.004),))
def word(s,m,px0,px1,py0,py1,y,depth=.7):
    """3D letters that fill this rectangle of the picture"""
    p,q=at(px0,py1,y),at(px1,py0,y); o=text(s,m,q.z-p.z,(p.x,y,p.z),depth,.035); bpy.context.view_layer.update()
    o.scale.x=(q.x-p.x)/o.dimensions.x; bpy.context.view_layer.update(); x=min((o.matrix_world@Vector(c)).x for c in o.bound_box); o.location.x+=p.x-x; return o
def razor(P,r=.045):
    """concertina wire along points P, thick enough to read when small"""
    tube(P,r,WIRE,res=3)
    for i in range(6,len(P)-6,11):
        u=(P[i+1]-P[i-1]).normalized(); s=u.cross(Vector((.3,1,.2))).normalized(); q=u.cross(s)
        for k in (s,q): tube([P[i]-k*.17,P[i]+k*.17],.026,WIRE,res=2)
def helix(p,q,r,turns):
    p,q=Vector(p),Vector(q); n=int(turns*40); return [p.lerp(q,i/n)+Vector((0,cos(i/40*2*pi)*r*.8,sin(i/40*2*pi)*r)) for i in range(n+1)]
def alarm(p,watts,s=1.):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=14,radius=.26*s); me=bpy.data.meshes.new("alarm"); bm.to_mesh(me); me.materials.append(mat("alarm",(1,.05,.03),emit=(1,.03,.015),strength=16)); link(bpy.data.objects.new("alarm",me)).location=p
    box(p+Vector((-.36,.0,-.46))*s,p+Vector((.36,.7,-.18))*s,DARK)
    for q in (-1,0,1): tube([p+Vector((q*.31,-.3,-.25))*s,p+Vector((q*.31,-.3,.13))*s,p+Vector((q*.13,-.13,.35))*s],.03*s,STEEL)
    d=bpy.data.lights.new("red","POINT"); d.energy=watts; d.color=(1,.05,.03); d.shadow_soft_size=.25; link(bpy.data.objects.new("red",d)).location=p+Vector((0,-.9,0))
def sky(cx,cy,half,y): card(ASSETS+"/sky.png",at(cx-half,cy-half*.84,y),at(cx+half,cy-half*.84,y),at(cx+half,cy+half*1.16,y),at(cx-half,cy+half*1.16,y),emit=1.0,shadow=False)
def ledge(p,q,m): return box(p,q,m,.05,.02)
def moonwindow(x0,x1,y0,y1,WY,rods,G,W=9.5):
    """a barred prison window in the back wall, the night behind it"""
    p,q=at(x0,y0,WY),at(x1,y1,WY); wall(-W,W,G,at(0,-60,WY).z+1,WY,[(p.x,q.z,q.x,p.z)]); frame(p.x,q.z,q.x,p.z,WY)
    for r in rods: x=at(r,0,WY).x; tube([(x,WY+.1,q.z-.1),(x,WY+.1,p.z+.1)],.12,STEEL,res=8)
    return p,q
def slab(P,y,t,m,bev=.05):
    """a flat plate with this outline (pixels of the picture)"""
    if m is BLOOD:
        for _ in range(3): P=[(a[0]*(1-t)+b[0]*t,a[1]*(1-t)+b[1]*t) for a,b in zip(P,P[1:]+P[:1]) for t in (.25,.75)]     # liquid has no corners
    import bmesh; bm=bmesh.new(); v=[bm.verts.new(at(a,b,y)) for a,b in P]; fc=bm.faces.new(v); g=bmesh.ops.extrude_face_region(bm,geom=[fc]); bmesh.ops.translate(bm,vec=(0,t,0),verts=[e for e in g["geom"] if isinstance(e,bmesh.types.BMVert)]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new("slab"); bm.to_mesh(me); me.materials.append(m); o=link(bpy.data.objects.new("slab",me)); b=o.modifiers.new("b","BEVEL"); b.width=bev; b.segments=4; return o
def tip(p,u,s):
    import bmesh; bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=40,radius1=.55*s,radius2=.02,depth=1.1*s); me=bpy.data.meshes.new("tip"); bm.to_mesh(me); me.materials.append(RUBY); k=link(bpy.data.objects.new("tip",me)); k.location=p; k.rotation_euler=u.to_track_quat("Z","Y").to_euler()
BLOOD=mat("blood",(.42,.004,.006),.10); BLACK=mat("board",(.012,.013,.017),.42,bump=((30,.12,.004),))
def blob(x,y,r,d,flat=.5):
    """a round drop of blood, r in pixels"""
    import bmesh; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=16,radius=r/100); me=bpy.data.meshes.new("drop"); bm.to_mesh(me); me.materials.append(BLOOD)
    for f in me.polygons: f.use_smooth=True
    o=link(bpy.data.objects.new("drop",me)); o.location=at(x,y,d); o.scale.z=flat if r>40 else 1
def drip(x,y0,y1,r,d):
    p,q=at(x,y0,d),at(x,y1,d); tube([p,p.lerp(q,.5),q],r*.0062,BLOOD,res=8); blob(x,y1,r,d)
def A():
    """the police photo: his board says he killed her, and she stands alive behind him"""
    WY=3.0; G=at(0,1840,0).z; moonwindow(455,1015,150,800,WY,(505,965),G); sky(700,420,620,20)
    slab([(80,1185),(1000,1185),(1000,1700),(80,1700)],-1.0,.28,BLACK,.07); slab([(62,1167),(1018,1167),(1018,1718),(62,1718)],-.86,.22,STEEL,.09)
    word("KILLED",IVORY,125,955,1278,1474,-1.35,.34); word("HER",RUBY,300,780,1500,1684,-1.4,.42)
    c=[at(955-70*t-60*sin(t*pi)*0+45*sin(t*pi),1150-235*t,-1.0) for t in [i/20 for i in range(21)]]; tube(c,.2,RUBY,res=10); u=(c[-1]-c[-3]).normalized(); tip(c[-1]+u*.4,u,1.0)
    box((-20,-16,G-.4),(20,WY,G),CONC,0)
    for _ in range(40): rock((R(-5,5),R(-6,2),G+.02),R(.04,.16))
    alarm(at(120,250,WY-.3),520,1.5)
    area((-6,-11,4),(0,0,-3),4,1650,(.84,.91,1.0)); area((6,-10,-6),(1,0,-4),4,420,(1,.32,.26)); spot((3,12,8),(-1,0,-5),4500,(.55,.74,1.0),70,.5)
BLADE=[(985,320),(985,985),(978,1100),(955,1262),(880,1180),(785,1070),(690,945),(610,815),(570,700),(560,590),(560,320)]
def B():
    """the knife they found: she is alive in its steel"""
    WY=5.0; G=at(0,1840,0).z; T=at(0,1240,0).z; moonwindow(75,440,120,520,WY,(140,215,290,365),G,12); sky(290,300,520,24)
    wall(-7.5,7.5,G-.2,T-.5,0,[],bh=1.02,lintel=False); x=-7.6
    while x<7.6: w=R(1.7,2.4); ledge((x+.03,-.35,T-.5),(x+w-.03,1.3,T),random.choice(STONES)); x+=w
    slab(BLADE,-.05,.16,mat("blade",(.62,.66,.72),.16,metal=1.0) if "metal" in mat.__code__.co_varnames else STEEL,.05)
    slab([(545,285),(1000,285),(1000,325),(545,325)],-.2,.5,STEEL,.05); slab([(690,-80),(905,-80),(930,110),(905,290),(685,290),(668,110)],-.30,.66,BLACK,.2)
    for y in (45,140,235): p=at(798,y,-.34); tube([p,p+Vector((0,.1,0))],.17,STEEL,res=10)
    slab([(612,822),(650,845),(672,900),(715,925),(748,985),(800,1010),(835,1075),(893,1090),(925,1150),(968,1165),(955,1262),(880,1180),(785,1070),(690,945)],-.10,.10,BLOOD,.045)     # blood on the cutting edge
    for x,y0,y1,r in((655,890,985,9),(742,1010,1130,11),(838,1130,1192,9)): drip(x,y0,y1,r,-.16)
    for x,y,r in((900,1040,13),(935,1085,8),(868,1010,7),(940,1010,6)): blob(x,y,r,-.10)
    for x,y0,y1,r in((905,1236,1300,12),(935,1236,1365,15),(966,1236,1325,13),(992,1236,1282,9)): drip(x,y0,y1,r,-.42)
    blob(948,1240,62,-.30,.35)
    word("SHE'S",IVORY,75,515,1330,1640,-.6); word("DEAD?",RUBY,560,1005,1390,1640,-.75,1.0)
    box((-20,-16,G-.4),(20,1,G),CONC,0)
    for _ in range(50): rock((R(-5,5),R(-6,-.6),G+.02),R(.04,.16))
    alarm(at(500,640,WY-.3),380,1.3)
    area((-6,-11,4),(0,0,-3),4,1650,(.84,.91,1.0)); area((6,-10,-5),(2,0,-3),4,380,(1,.32,.26)); area((1,-7,6),(3,0,1),5,320,(.7,.85,1)); spot((-4,12,8),(1,0,-5),4500,(.55,.74,1.0),70,.5)
{"A":A,"B":B}[KIND]()
w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.10,.16,.30,1); w.node_tree.nodes["Background"].inputs[1].default_value=.22
c=bpy.data.cameras.new("c"); cam=link(bpy.data.objects.new("c",c)); cam.location=(0,Y0-DIST,CAMZ); cam.rotation_euler=(pi/2,0,0); sc.camera=cam
c.sensor_width=36; c.lens=36*DIST/(RH/100); c.shift_y=-CAMZ/(RH/100); c.clip_end=300
r=sc.render; r.engine="CYCLES"; y=sc.cycles; y.samples=SPP; y.use_adaptive_sampling=True; y.adaptive_threshold=.03; y.use_denoising=True; y.max_bounces=5; y.diffuse_bounces=2; y.glossy_bounces=3; y.transparent_max_bounces=8; y.sample_clamp_indirect=4
r.threads_mode="FIXED"; r.threads=int(os.environ.get("TH","11")); r.resolution_x,r.resolution_y,r.resolution_percentage=RW,RH,int(SCALE*100); r.image_settings.file_format="PNG"; r.image_settings.color_depth="16"
sc.view_settings.view_transform="Standard"; r.filepath=OUT; bpy.ops.render.render(write_still=True)
