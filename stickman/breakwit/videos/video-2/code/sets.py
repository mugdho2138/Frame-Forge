"""The prison of video 2, one connected place in metres: y goes from the car park (negative) into the prison (positive)."""
import bpy,bmesh,sys,math,random,os,numpy as np
from math import pi,sin,cos,radians
from mathutils import Vector,noise as mnoise
HERE=os.path.dirname(os.path.abspath(__file__)); SABLE=os.environ.get("SABLE") or os.path.abspath(HERE+"/../../../../../../sable"); sys.path.insert(0,HERE)
R=random.uniform; sc=None; link=lambda o:(bpy.context.scene.collection.objects.link(o),o)[1]
_s=open(SABLE+"/stickman/sable/world3d.py").read(); _a=_s.index("def mat("); _b=_s.index("STONES = "); _c=_s.index("def box("); _d=_s.index("def chain("); _e=_s.index("def area("); _f=_s.index("def text(")
exec(_s[_a:_b]+_s[_c:_d]+_s[_e:_f])
ANT=HERE+"/fonts/Anton-Regular.ttf"
M={}; BEAM=.55
def start(seed=3):
    global sc
    random.seed(seed); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; M.clear()
    m=lambda n,*a,**k:M.__setitem__(n,mat(n,*a,**k))
    m("conc",(.30,.31,.32),.85,bump=((2.2,.35,.05),(14,.35,.012),(70,.25,.003)),col2=(.17,.18,.19),vscale=.45,spread=(.35,.7))
    m("conc2",(.20,.21,.225),.85,bump=((3,.35,.04),(30,.3,.006)),col2=(.12,.125,.14),vscale=.6,spread=(.35,.7))
    m("asph",(.045,.048,.055),.62,bump=((40,.6,.008),(140,.5,.004)),col2=(.028,.030,.036),vscale=.35,spread=(.35,.7),wet=.32)
    m("steel",(.40,.42,.45),.36,1,bump=((30,.12,.004),),col2=(.20,.14,.11),vscale=5,spread=(.56,.74))
    m("dark",(.045,.05,.06),.5,.6,bump=((40,.12,.003),)); m("chrome",(.75,.77,.8),.16,1); m("black",(.012,.012,.014),.45); m("rubber",(.02,.02,.022),.8)
    m("white",(.70,.70,.68),.6,bump=((40,.1,.002),),col2=(.55,.55,.53),vscale=2); m("line",(.62,.62,.58),.7,col2=(.20,.20,.20),vscale=5,spread=(.5,.62)); m("yell",(.62,.45,.06),.6,col2=(.35,.25,.05),vscale=4,spread=(.5,.7))
    m("grass",(.045,.065,.030),.95,bump=((60,1,.05),),col2=(.085,.085,.045),vscale=1.2)
    m("warm",(1,.8,.5),emit=(1,.72,.38),strength=5); m("cool",(1,1,1),emit=(.80,.92,1),strength=9); m("dim",(.3,.3,.3),emit=(.75,.62,.38),strength=.9); m("redl",(1,.05,.03),emit=(1,.03,.015),strength=18)
    m("wood",(.20,.115,.06),.5,bump=((20,.2,.004),),col2=(.11,.06,.03),vscale=6); m("cloth",(.22,.25,.30),.95,bump=((9,.5,.03),(160,.4,.002)),col2=(.16,.18,.22),vscale=3); m("matt",(.42,.41,.37),.95,bump=((7,.4,.02),(140,.3,.002)),col2=(.32,.31,.28),vscale=3)
    m("paper",(.72,.70,.63),.8); m("rust",(.16,.07,.035),.9,col2=(.08,.04,.03),vscale=8); m("blood",(.16,.004,.004),.16)
    g=bpy.data.materials.new("glass"); g.use_nodes=True; N,L=g.node_tree.nodes,g.node_tree.links; N.clear(); o=N.new("ShaderNodeOutputMaterial"); x=N.new("ShaderNodeMixShader"); tr=N.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value=(.93,.975,.965,1); gl=N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value=.0; fr=N.new("ShaderNodeFresnel"); fr.inputs[0].default_value=1.35; q=N.new("ShaderNodeMath"); q.operation="MULTIPLY"; q.inputs[1].default_value=.30; L.new(fr.outputs[0],q.inputs[0]); L.new(q.outputs[0],x.inputs[0]); L.new(tr.outputs[0],x.inputs[1]); L.new(gl.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); M["glass"]=g
    g=bpy.data.materials.new("cglass"); g.use_nodes=True; p=g.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value=(.02,.03,.035,1); p.inputs["Roughness"].default_value=.03; p.inputs["Alpha"].default_value=.62; M["cglass"]=g
def B(x0,y0,z0,x1,y1,z1,m,b=.01): return box((min(x0,x1),min(y0,y1),min(z0,z1)),(max(x0,x1),max(y0,y1),max(z0,z1)),M[m] if isinstance(m,str) else m,b)
def T(p,r,m,closed=False,res=4): return tube(p,r,M[m] if isinstance(m,str) else m,closed,res)
def multi(lines,r,m,res=2,closed=False):
    cu=bpy.data.curves.new("multi","CURVE"); cu.dimensions="3D"; cu.bevel_depth=r; cu.bevel_resolution=res; cu.use_fill_caps=True
    for pts in lines:
        s=cu.splines.new("POLY"); s.points.add(len(pts)-1); s.use_smooth=True; s.use_cyclic_u=closed
        for p,q in zip(s.points,pts): p.co=(*q,1)
    cu.materials.append(M[m] if isinstance(m,str) else m); return link(bpy.data.objects.new("multi",cu))
def ball(p,r,m,sc_=(1,1,1)):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=18,radius=r); me=bpy.data.meshes.new("b"); bm.to_mesh(me); me.materials.append(M[m] if isinstance(m,str) else m)
    for q in me.polygons: q.use_smooth=True
    o=link(bpy.data.objects.new("b",me)); o.location=p; o.scale=sc_; return o
def cyl(p,r,h,m,rot=(0,0,0),r2=None,caps=True):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=caps,segments=40,radius1=r,radius2=r if r2 is None else r2,depth=h); me=bpy.data.meshes.new("c"); bm.to_mesh(me); me.materials.append(M[m] if isinstance(m,str) else m)
    for q in me.polygons: q.use_smooth=len(q.vertices)<5
    o=link(bpy.data.objects.new("c",me)); o.location=p; o.rotation_euler=rot; return o
def words(s,h,loc,m,rot=(pi/2,0,0),depth=.01,font=ANT,align="CENTER",sp=1.05):
    cu=bpy.data.curves.new("t","FONT"); cu.font=bpy.data.fonts.load(font,check_existing=True); cu.body=s; cu.size=h*1.18; cu.extrude=depth; cu.align_x=align; cu.align_y="CENTER"; cu.space_character=sp; cu.materials.append(M[m] if isinstance(m,str) else m); o=link(bpy.data.objects.new("t",cu)); o.location=loc; o.rotation_euler=rot; return o
def pic(a,b,c,d,fn,rep=None,emit=0,rough=.7,metal=0,shadow=True):
    o=card(os.path.join(HERE,fn),a,b,c,d,emit=emit,shadow=shadow,rough=rough); m=o.data.materials[0]; p=m.node_tree.nodes["Principled BSDF"]; p.inputs["Metallic"].default_value=metal
    if rep:
        for n in m.node_tree.nodes:
            if n.type=="TEX_IMAGE": n.extension="REPEAT"
        for l in o.data.uv_layers[0].data: l.uv=(l.uv[0]*rep[0],l.uv[1]*rep[1])
    return o
def point(p,w,c,r=.1):
    d=bpy.data.lights.new("p","POINT"); d.energy=w; d.color=c; d.shadow_soft_size=r; o=link(bpy.data.objects.new("p",d)); o.location=p; return o
def bricks(name,c1,c2,mort,w=.40,h=.20,rough=.6,gap=.010):
    """Painted block wall; picks its own flat direction, so any upright wall works."""
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N,L=t.nodes,t.links; p=N["Principled BSDF"]; p.inputs["Roughness"].default_value=rough
    g=N.new("ShaderNodeNewGeometry"); s=N.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"],s.inputs[0]); ad=N.new("ShaderNodeMath"); L.new(s.outputs[0],ad.inputs[0]); L.new(s.outputs[1],ad.inputs[1]); c=N.new("ShaderNodeCombineXYZ"); L.new(ad.outputs[0],c.inputs[0]); L.new(s.outputs[2],c.inputs[1])
    b=N.new("ShaderNodeTexBrick"); L.new(c.outputs[0],b.inputs["Vector"]); b.inputs["Scale"].default_value=1; b.inputs["Brick Width"].default_value=w; b.inputs["Row Height"].default_value=h; b.inputs["Mortar Size"].default_value=gap; b.inputs["Mortar Smooth"].default_value=.4
    b.inputs["Color1"].default_value=(*c1,1); b.inputs["Color2"].default_value=(*c2,1); b.inputs["Mortar"].default_value=(*mort,1)
    n=N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=1.6; n.inputs["Detail"].default_value=9; n.inputs["Roughness"].default_value=.7; L.new(g.outputs["Position"],n.inputs["Vector"]); r=N.new("ShaderNodeMapRange"); r.inputs[1].default_value=.32; r.inputs[2].default_value=.62; r.inputs[3].default_value=.55; r.inputs[4].default_value=1.05; L.new(n.outputs[0],r.inputs[0])
    v=N.new("ShaderNodeVectorMath"); v.operation="SCALE"; L.new(b.outputs["Color"],v.inputs[0]); L.new(r.outputs[0],v.inputs["Scale"]); L.new(v.outputs[0],p.inputs["Base Color"])
    b1=N.new("ShaderNodeBump"); b1.inputs["Strength"].default_value=.7; b1.inputs["Distance"].default_value=.01; b1.invert=True; L.new(b.outputs["Fac"],b1.inputs["Height"])
    n2=N.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value=45; n2.inputs["Detail"].default_value=5; L.new(g.outputs["Position"],n2.inputs["Vector"]); b2=N.new("ShaderNodeBump"); b2.inputs["Strength"].default_value=.3; b2.inputs["Distance"].default_value=.004; L.new(n2.outputs[0],b2.inputs["Height"]); L.new(b1.outputs[0],b2.inputs["Normal"]); L.new(b2.outputs[0],p.inputs["Normal"]); M[name]=m; return m
def tiles(name,c1,c2,s=.45,rough=.28):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; N,L=t.nodes,t.links; p=N["Principled BSDF"]; g=N.new("ShaderNodeNewGeometry"); k=N.new("ShaderNodeTexChecker"); k.inputs["Scale"].default_value=1/s; k.inputs["Color1"].default_value=(*c1,1); k.inputs["Color2"].default_value=(*c2,1); ofs=N.new("ShaderNodeVectorMath"); ofs.inputs[1].default_value=(.013,.017,.11); L.new(g.outputs["Position"],ofs.inputs[0]); L.new(ofs.outputs[0],k.inputs["Vector"])
    n=N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=2.2; n.inputs["Detail"].default_value=8; L.new(g.outputs["Position"],n.inputs["Vector"]); r=N.new("ShaderNodeMapRange"); r.inputs[1].default_value=.3; r.inputs[2].default_value=.65; r.inputs[3].default_value=.6; r.inputs[4].default_value=1.05; L.new(n.outputs[0],r.inputs[0]); v=N.new("ShaderNodeVectorMath"); v.operation="SCALE"; L.new(k.outputs[0],v.inputs[0]); L.new(r.outputs[0],v.inputs["Scale"]); L.new(v.outputs[0],p.inputs["Base Color"])
    q=N.new("ShaderNodeMapRange"); q.inputs[1].default_value=.35; q.inputs[2].default_value=.65; q.inputs[3].default_value=rough+.25; q.inputs[4].default_value=rough; L.new(n.outputs[0],q.inputs[0]); L.new(q.outputs[0],p.inputs["Roughness"]); M[name]=m; return m
# ── things that come back in many places
_car=None
def car(p,rz,paint=(.05,.09,.16)):
    global _car
    if _car is None: _car=np.load(os.path.dirname(os.path.abspath(__file__))+"/tex/car.npz")
    d=_car; me=bpy.data.meshes.new("car"); P=d["p"]; F=d["f"]; MI=d["mi"]; u,inv=np.unique(F,return_inverse=True); P=P[u]; F=inv.reshape(-1,3); P=np.stack((P[:,0],-P[:,2],P[:,1]),1)
    me.vertices.add(len(P)); me.vertices.foreach_set("co",P.ravel().astype("f4")); me.loops.add(len(F)*3); me.loops.foreach_set("vertex_index",F.ravel().astype("i4")); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,len(F)*3,3,dtype="i4")); me.polygons.foreach_set("material_index",MI); me.polygons.foreach_set("use_smooth",np.ones(len(F),bool)); red=np.array((0x8d,0x14,0x20))/255.
    for i,m in enumerate(d["m"]):
        kd=int(m[5]); c=tuple(float(x) for x in m[:3]); n=bpy.data.materials.new("c%d"%i); n.use_nodes=True; q=n.node_tree.nodes["Principled BSDF"]; isp=np.abs(np.array(c)-red**2.2).max()<.02
        if isp: c=paint
        q.inputs["Base Color"].default_value=(*(c if kd!=4 else (.05,.05,.05)),1); q.inputs["Roughness"].default_value=max(.05,float(m[3])); q.inputs["Metallic"].default_value=float(m[4]) if not isp else .3
        if isp: q.inputs["Coat Weight"].default_value=1; q.inputs["Roughness"].default_value=.35
        if kd==11: q.inputs["Alpha"].default_value=.55; q.inputs["Base Color"].default_value=(.01,.013,.016,1)
        me.materials.append(n)
    me.update(calc_edges=True); o=link(bpy.data.objects.new("car",me)); o.location=p; o.rotation_euler=(0,0,rz); return o
def razor(a,b,r=.38,turns=2.2,m="steel",w=.007):
    a,b=Vector(a),Vector(b); u=(b-a); Lg=u.length; u.normalize(); s=u.cross(Vector((0,0,1))).normalized(); q=Vector((0,0,1)); n=int(Lg*turns*26); P=[]
    for i in range(n+1): t=i/n*Lg; g=t*turns*2*pi; P.append(a+u*(t+.10*sin(g*.31))+s*(cos(g)*r)+q*(sin(g)*r+.03*sin(g*.17)))
    multi([P],w,m,1); bl=[]
    for i in range(3,n,6 if Lg<30 else 12): d=(P[i+1 if i<n else i]-P[i-1]).normalized(); k=d.cross(u).normalized(); bl+=[[P[i]-k*.035-d*.02,P[i],P[i]+k*.035+d*.02]]
    if bl: multi(bl,w*.9,m,0)
def chainlink():
    import cairocffi as cr
    n=512; s=cr.ImageSurface(cr.FORMAT_ARGB32,n,n); k=cr.Context(s); c=n/8
    for w,col in((9,(.20,.22,.24)),(5.4,(.46,.49,.52)),(2,(.78,.82,.86))):
        k.set_line_width(w); k.set_source_rgba(*col,1)
        for i in range(-9,18): k.move_to(i*c,-2); k.line_to(i*c+n+4,n+2); k.move_to(i*c,-2); k.line_to(i*c-n-4,n+2)
        k.stroke()
    s.write_to_png("tex/link.png")
def fence(x0,x1,y,h=4.2,wire=True,gapy=False):
    if not os.path.exists("tex/link.png"): chainlink()
    pic((x0,y,h),(x1,y,h),(x1,y,.04),(x0,y,.04),"tex/link.png",rep=((x1-x0)/.55,h/.55),rough=.4,metal=.8)
    n=max(1,round((x1-x0)/3)); 
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; T([(x,y,0),(x,y,h)],.038,"steel"); ball((x,y,h+.02),.05,"steel")
        if wire: T([(x,y,h),(x,y-.42,h+.42)],.022,"steel"); T([(x,y,h),(x,y+.42,h+.42)],.022,"steel")
    for z in(.06,h*.5,h): T([(x0,y,z),(x1,y,z)],.022,"steel")
    if wire:
        razor((x0,y,h+.42),(x1,y,h+.42),.36); multi([[(x0,y+q*d,h+d),(x1,y+q*d,h+d)] for q in(-1,1) for d in(.2,.40)],.005,"steel",0)
def lamp(x,y,h=7.5,w=420,c=(1,.80,.52),arm=1.6,on=True,dirn=1):
    cyl((x,y,.3),.20,.6,"conc"); T([(x,y,0),(x,y,h),(x+dirn*.25,y,h+.35),(x+dirn*arm,y,h+.45)],.06,"dark"); B(x+dirn*arm-.28,y-.13,h+.38,x+dirn*arm+.28,y+.13,h+.50,"dark",.03); B(x+dirn*arm-.22,y-.10,h+.365,x+dirn*arm+.22,y+.10,h+.385,"warm" if on else "white",0)
    if on: spot((x+dirn*arm,y,h+.33),(x+dirn*arm,y,0),w,c,140,.12,.7)
def tower(x,y,h=11,s=1.0,beam=None):
    for i in(-1,1):
        for j in(-1,1): T([(x+i*1.5*s,y+j*1.5*s,0),(x+i*1.1*s,y+j*1.1*s,h)],.10*s,"dark")
    for k in range(4):
        z0,z1=h*k/4,h*(k+1)/4; w0,w1=1.5-.4*k/4,1.5-.4*(k+1)/4
        for j in(-1,1): multi([[(x-w0*s,y+j*w0*s,z0),(x+w1*s,y+j*w1*s,z1)],[(x+w0*s,y+j*w0*s,z0),(x-w1*s,y+j*w1*s,z1)],[(x+j*w0*s,y-w0*s,z0),(x+j*w1*s,y+w1*s,z1)],[(x-w1*s,y+j*w1*s,z1),(x+w1*s,y+j*w1*s,z1)]],.045*s,"dark",1)
    q=1.9*s; B(x-q,y-q,h,x+q,y+q,h+.18,"conc2"); B(x-1.35*s,y-1.35*s,h+.18,x+1.35*s,y+1.35*s,h+1.1,"conc",.02)
    for i in(-1,1):
        for j in(-1,1): B(x+i*1.3*s-.07,y+j*1.3*s-.07,h+1.1,x+i*1.3*s+.07,y+j*1.3*s+.07,h+2.35,"dark",0)
    B(x-1.26*s,y-1.26*s,h+1.1,x+1.26*s,y+1.26*s,h+2.3,"cglass",0); B(x-.9*s,y-.05,h+2.24,x+.9*s,y+.05,h+2.3,"warm",0); point((x,y,h+2.0),45,(1,.75,.45),.2)
    B(x-1.95*s,y-1.95*s,h+2.35,x+1.95*s,y+1.95*s,h+2.5,"dark",.03); cyl((x,y,h+2.9),1.9*s,.8,"dark",(0,0,pi/4),.25)
    multi([[(x-q,y+j*q,h+z),(x+q,y+j*q,h+z)] for j in(-1,1) for z in(.6,1.05)]+[[(x+j*q,y-q,h+z),(x+j*q,y+q,h+z)] for j in(-1,1) for z in(.6,1.05)]+[[(x+i*q/3,y+j*q,h),(x+i*q/3,y+j*q,h+1.05)] for i in range(-3,4) for j in(-1,1)],.022,"steel",1)
    if beam:
        b=Vector(beam); o=Vector((x,y,h+1.7)); d=(b-o).normalized(); p=o+d*1.95*s; c=cyl(p,.30*s,.45,"dark"); c.rotation_euler=d.to_track_quat("Z","Y").to_euler(); ball(p+d*.24,.24*s,"cool",(1,1,1)); spot(p+d*.5,b,16000,(.80,.90,1),13,.1,.35)
        L=(b-p).length; r=L*.085; g=bpy.data.materials.new("beam"); g.use_nodes=True; N,K=g.node_tree.nodes,g.node_tree.links; N.clear(); ot=N.new("ShaderNodeOutputMaterial"); mx=N.new("ShaderNodeMixShader"); tr=N.new("ShaderNodeBsdfTransparent"); em=N.new("ShaderNodeEmission"); em.inputs[0].default_value=(.70,.84,1,1); em.inputs[1].default_value=.8; tc=N.new("ShaderNodeTexCoord"); sp=N.new("ShaderNodeSeparateXYZ"); K.new(tc.outputs["Generated"],sp.inputs[0]); mr=N.new("ShaderNodeMapRange"); mr.inputs[1].default_value=0; mr.inputs[2].default_value=1; mr.inputs[3].default_value=.20; mr.inputs[4].default_value=0; K.new(sp.outputs[2],mr.inputs[0]); lw=N.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; iv=N.new("ShaderNodeMath"); iv.operation="SUBTRACT"; iv.inputs[0].default_value=1; K.new(lw.outputs[1],iv.inputs[1]); ml=N.new("ShaderNodeMath"); ml.operation="MULTIPLY"; K.new(iv.outputs[0],ml.inputs[0]); K.new(mr.outputs[0],ml.inputs[1]); ml2=N.new('ShaderNodeMath'); ml2.operation='MULTIPLY'; ml2.inputs[1].default_value=BEAM; K.new(ml.outputs[0],ml2.inputs[0]); K.new(ml2.outputs[0],mx.inputs[0]); K.new(tr.outputs[0],mx.inputs[1]); K.new(em.outputs[0],mx.inputs[2]); K.new(mx.outputs[0],ot.inputs[0])
        c=cyl(p+d*L/2,.24*s,L,g,(0,0,0),r,False); c.rotation_euler=d.to_track_quat("Z","Y").to_euler(); c.visible_shadow=False
def sky(strength=.16,tint=(.42,.56,1.0),rz=2.2):
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; N,L=w.node_tree.nodes,w.node_tree.links; e=N.new("ShaderNodeTexEnvironment"); e.image=bpy.data.images.load(SABLE+"/stickman/cinema/textures/sky_dawn.hdr"); t=N.new("ShaderNodeTexCoord"); m=N.new("ShaderNodeMapping"); m.inputs["Rotation"].default_value=(0,0,rz); L.new(t.outputs["Generated"],m.inputs[0]); L.new(m.outputs[0],e.inputs[0]); x=N.new("ShaderNodeVectorMath"); x.operation="MULTIPLY"; x.inputs[1].default_value=tint; L.new(e.outputs[0],x.inputs[0]); mn=N.new("ShaderNodeVectorMath"); mn.operation="MINIMUM"; mn.inputs[1].default_value=(3.2,2.7,2.5); L.new(x.outputs[0],mn.inputs[0]); L.new(mn.outputs[0],N["Background"].inputs[0]); N["Background"].inputs[1].default_value=strength
def dark(c=(.05,.07,.12),s=.25):
    w=bpy.data.worlds.new("w"); sc.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(*c,1); w.node_tree.nodes["Background"].inputs[1].default_value=s
# ── A. outside: car park, fence, yard, wall, cell block
def exterior(near=(-40,40),cars=True,beam=(5,-10,0)):
    bricks("wallb",(.27,.265,.26),(.22,.215,.215),(.12,.12,.12),1.2,.6,.85,.02); bricks("redb",(.20,.13,.11),(.15,.10,.09),(.13,.125,.12),.5,.16,.85,.014)
    B(-150,-90,-.2,150,.6,0,"asph",0); B(-150,.6,-.2,150,200,-.01,"grass",0); B(-4.5,.6,-.1,4.5,40,.004,"asph",0); B(-90,-2.3,0,90,-.25,.14,"conc",.03)
    for x in range(-21,22,3): B(x-.05,-13,0,x+.05,-7.6,.006,"line",0)
    B(-90,-16.1,0,90,-15.95,.006,"yell",0)
    for x in(-13.5,-7.5,7.5,13.5): B(x-.85,-7.7,0,x+.85,-7.45,.14,"conc",.03)
    fence(near[0],-3.4,0); fence(3.4,near[1],0)
    # gate house, sliding gate
    for x in(-3.4,3.4): B(x-.35,-.35,0,x+.35,.35,4.7,"conc",.03); B(x-.42,-.42,4.7,x+.42,.42,4.85,"conc2",.02); ball((x,0,5.03),.17,"warm"); point((x,-.5,5.0),60,(1,.76,.45),.17)
    B(-3.6,-.16,4.95+.25,3.6,.16,6.25,"dark",.03); words("BLACKRIDGE",.50,(0,-.19,5.92),"white",depth=.02,sp=1.15); words("STATE  PENITENTIARY",.25,(0,-.19,5.46),"white",depth=.015,sp=1.2)
    for z in(.18,2.3,4.0): B(-.3+3.4,.30,z,3.4+3.2,.38,z+.09,"steel",.01)
    multi([[(3.1+i*.16,.34,.18),(3.1+i*.16,.34,4.05)] for i in range(23)],.016,"steel",1)
    B(5.0,1.4,0,8.2,4.4,1.05,"redb",.02); B(5.05,1.45,1.05,8.15,4.35,2.45,"cglass",0); B(4.8,1.2,2.45,8.4,4.6,2.7,"conc2",.04); point((6.6,2.9,2.1),70,(1,.80,.52),.3)
    for x,y in((5.05,1.45),(8.15,1.45),(5.05,4.35),(8.15,4.35),(6.6,1.45)): B(x-.05,y-.05,1.05,x+.05,y+.05,2.45,"dark",0)
    # wall
    for a,b in((-90,-5),(5,90)):
        B(a,16,0,b,16.7,7.2,"wallb",.03); B(a,15.8,7.2,b,16.9,7.5,"conc2",.04); razor((a if abs(a)<50 else -48*(1 if a<0 else -1),16.35,7.95),(b if abs(b)<50 else 48,16.35,7.95),.42,1.3,w=.012)
        for x in range(int(min(a,b))+4,int(b),8): B(x-.35,15.6,0,x+.35,16.1,7.2,"conc",.03)
    B(-5.6,15.5,0,-4.4,17.2,8.4,"conc",.04); B(4.4,15.5,0,5.6,17.2,8.4,"conc",.04); B(-5.6,15.5,7.0,5.6,17.2,8.6,"conc",.04)
    multi([[(-4.4+i*.4,16.3,0),(-4.4+i*.4,16.3,7)] for i in range(23)],.05,"dark",2); [B(-4.4,16.2,z,4.4,16.4,z+.16,"dark",0) for z in(.2,2.6,5.0)]
    words("A",.01,(0,0,-5),"dark")
    # cell block
    def block(x0,x1,y0,y1,h,cols,rows,sd):
        rr=random.Random(sd); B(x0,y0,0,x1,y1,h,"redb",.03); B(x0-.3,y0-.3,h,x1+.3,y1+.3,h+.5,"conc",.05); B(x0-.15,y0-.15,0,x1+.15,y0+.1,1.2,"conc",.03); w=(x1-x0)/cols; bars=[]
        for i in range(cols+1): B(x0+i*w-.28,y0-.28,0,x0+i*w+.28,y0+.1,h,"redb",.02)
        for r_ in range(rows):
            z=2.2+r_*(h-2.4)/rows; B(x0,y0-.12,z-.35,x1,y0+.05,z-.22,"conc",.01)
            for i in range(cols):
                c=x0+(i+.5)*w; ww=min(.62,w*.28); q=rr.random(); B(c-ww-.12,y0-.07,z-.12,c+ww+.12,y0+.05,z+1.72,"conc",.01); B(c-ww,y0-.085,z,c+ww,y0-.075,z+1.6,"warm" if q<.16 else "dim" if q<.5 else "cglass",0)
                bars+=[[(c-ww+ww*2*(j+.5)/5,y0-.13,z),(c-ww+ww*2*(j+.5)/5,y0-.13,z+1.6)] for j in range(5)]+[[(c-ww,y0-.13,z+.8),(c+ww,y0-.13,z+.8)]]
        multi(bars,.028,"dark",0)
    block(-44,-9,36,54,17,14,5,1); block(9,44,36,54,17,14,5,2); block(-9,9,33,56,22,5,6,3)
    B(-3.2,31.5,0,3.2,33.2,4.4,"conc",.05); B(-1.6,31.4,0,1.6,31.55,3.2,"dark",.02); B(-1.4,31.35,.1,1.4,31.42,2.9,"warm",0); point((0,30.6,3.4),260,(1,.78,.48),.4)
    words("BLACKRIDGE",1.35,(0,32.62,20.7),"white",depth=.06,sp=1.1); B(-6.5,32.7,19.7,6.5,32.72,21.8,"dark",0)
    for x in(-34,-20,22,36): B(x-1.2,42,17.5,x+1.2,45,19.2,"conc2",.05); cyl((x+2.6,44,18.6),.35,2.2,"steel")
    for i in(-1,1): cyl((i*30,49,21.5),2.0,3.4,"steel"); [T([(i*30+a*1.3,49+b*1.3,17.4),(i*30+a*1.3,49+b*1.3,20)],.09,"dark") for a in(-1,1) for b in(-1,1)]; cyl((i*30,49,23.6),2.1,.8,"dark",r2=.1)
    T([(6,45,22),(6,45,31)],.07,"dark"); ball((6,45,31.1),.16,"redl"); T([(-6,45,22),(-6,45,28)],.05,"dark")
    for x in(-40,-26,-12,12,26,40): spot((x,35.6,16.4),(x,28,0),2600,(1,.80,.50),75,.2,.8); B(x-.3,35.2,16.3,x+.3,35.7,16.6,"warm",.02)
    tower(-25,18.5,11.5,1.15,beam); tower(25,18.5,11.5,1.15,(-14,6,0))
    if near[1]>30: tower(-62,20,11,1.1); tower(62,20,11,1.1)
    for x,on in((-16.5,1),(-4.8,1),(10.5,1),(22,1)): lamp(x,-14.6 if x!=-4.8 else -3,7.2,900,dirn=1 if x!=-4.8 else -1)
    if cars: car((-10.6,-10.4,0),pi,(.02,.05,.10)); car((13.4,-10.3,0),pi+.02,(.22,.23,.25)); car((-19.6,-10.2,0),pi-.02,(.10,.015,.015))
    for x in range(-70,71,7):  # dark tree line far behind
        ball((x+R(-2,2),92+R(-8,8),2),R(8,13),"grass",(1.5,1,R(.8,1.3)))
    area((-30,-60,40),(0,20,0),40,5200,(.50,.66,1)); 
# ── B. his cell
def cell(skip=()):
    bricks("cwall",(.36,.40,.36),(.33,.37,.34),(.22,.25,.23),.40,.20,.55); bricks("clow",(.12,.20,.18),(.10,.18,.165),(.06,.11,.10),.40,.20,.45); X,Y,Z=1.25,3.3,2.75
    B(-3,-3,-.1,3,Y+.2,0,"conc2",0); B(-X-.2,-.2,Z,X+.2,Y+.2,Z+.1,"conc",0)
    for a,b,m in((0,1.2,"clow"),(1.2,Z,"cwall")): B(-X-.2,-.1,a,-X,Y+.2,b,m,0); B(X,-.1,a,X+.2,Y+.2,b,m,0)
    B(-X,Y,0,X,Y+.3,1.2,"clow",0); wx,wz,ww,wh=.18,1.78,.36,.58
    B(-X,Y,1.2,X,Y+.3,wz,"cwall",0); B(-X,Y,wz+wh,X,Y+.3,Z,"cwall",0); B(-X,Y,wz,wx-ww,Y+.3,wz+wh,"cwall",0); B(wx+ww,Y,wz,X,Y+.3,wz+wh,"cwall",0); B(-X,Y-.012,1.17,X,Y,1.215,"dark",0); B(-X,0,1.17,-X+.012,Y,1.215,"dark",0); B(X-.012,0,1.17,X,Y,1.215,"dark",0)
    for i in range(5): T([(wx-ww+2*ww*(i+.5)/5,Y+.12,wz-.02),(wx-ww+2*ww*(i+.5)/5,Y+.12,wz+wh+.02)],.016,"steel")
    B(wx-ww,Y+.10,wz+wh*.5-.012,wx+ww,Y+.14,wz+wh*.5+.012,"steel",0); B(wx-ww-.05,Y-.02,wz-.05,wx+ww+.05,Y+.02,wz,"conc",.006)
    spot((wx+1.9,Y+6,6.6),(wx-.35,Y-1.4,.55),9000,(.55,.72,1),20,.05,.3); area((wx,Y+.9,wz+.4),(wx,0,1),1.1,26,(.45,.62,1))
    # bunk along the left wall
    for y in(1.05,3.15):
        for x in(-X+.05,-X+.83): B(x-.022,y-.022,0,x+.022,y+.022,1.72,"steel",.004)
    for z in(.42,1.40):
        B(-X+.03,1.03,z-.05,-X+.85,3.17,z,"steel",.008); B(-X+.05,1.06,z,-X+.83,3.14,z+.13,"matt",.045); B(-X+.04,1.08,z+.05,-X+.85,2.35,z+.165,"cloth",.04); B(-X+.14,2.62,z+.12,-X+.76,3.08,z+.25,"matt",.06)
    multi([[(-X+.83,1.05,1.40+k*.0),(-X+.83,1.05,1.72)] for k in(0,1)]+[[(-X+.83,1.05,z),(-X+.83,3.15,z)] for z in(1.70,)],.014,"steel",2)
    # steel toilet and sink on the back right
    B(X-.52,Y-.42,.55,X-.04,Y,1.02,"steel",.03); cyl((X-.28,Y-.34,1.03),.17,.03,"dark"); T([(X-.28,Y-.12,1.02),(X-.28,Y-.12,1.16),(X-.28,Y-.24,1.17),(X-.28,Y-.27,1.13)],.014,"chrome"); cyl((X-.28,Y-.56,.21),.13,.42,"steel",r2=.20); T([(X-.28+.19*cos(t*pi/12),Y-.58+.24*sin(t*pi/12),.43) for t in range(24)],.026,"steel",True); cyl((X-.28,Y-.58,.425),.16,.01,"dark"); B(X-.45,Y-.02,1.28,X-.11,Y-.005,1.68,"chrome",.004)
    # desk, stool, shelf, small life
    B(X-.45,1.15,.72,X,2.0,.755,"steel",.006); T([(X-.05,1.2,.72),(X-.38,1.2,.45),(X-.02,1.2,.40)],.014,"steel"); cyl((X-.62,1.55,.45),.16,.03,"steel"); T([(X-.62,1.55,0),(X-.62,1.55,.44)],.03,"steel")
    B(X-.24,1.1,1.42,X,2.1,1.445,"wood",.004); xb=1.16
    for i,(w,h,c) in enumerate(((.045,.21,(.20,.03,.03)),(.035,.19,(.04,.10,.16)),(.05,.22,(.22,.18,.09)),(.03,.18,(.05,.13,.08)),(.04,.20,(.16,.14,.13)),(.045,.21,(.10,.05,.14)))): B(X-.19,xb,1.446,X-.04,xb+w,1.446+h,mat("bk%d"%i,c,.7),.003); xb+=w+.004
    cyl((X-.12,1.82,1.495),.036,.10,"white"); T([(X-.155,1.82,1.47),(X-.185,1.82,1.49),(X-.155,1.82,1.525)],.005,"white"); B(X-.33,1.35,.757,X-.12,1.62,.762,"paper",.0); B(X-.31,1.40,.763,X-.14,1.60,.768,"white",0); T([(X-.20,1.68,.764),(X-.30,1.74,.764)],.004,"yell")
    # fourteen years scratched into the wall: 14 groups of tallies
    ln=[]; rr=random.Random(6)
    for g in range(28):
        if g in skip: continue
        gx=-.62+(g%7)*.245-.12; gz=1.02-(g//7)*.17; j=lambda:rr.uniform(-.006,.006)
        for i in range(4): ln.append([(gx+i*.034+j(),Y-.003,gz+j()),(gx+i*.034+j(),Y-.003,gz+.115+j())])
        ln.append([(gx-.022,Y-.003,gz+.022+j()),(gx+.125,Y-.003,gz+.092+j())])
    multi(ln,.0032,mat("chalk",(.75,.76,.72),.9),1)
    # caged lamp
    cyl((0.1,1.5,Z-.03),.12,.05,"dark"); ball((.1,1.5,Z-.10),.065,"warm"); multi([[(.1+.11*cos(a),1.5+.11*sin(a),Z-.05),(.1+.10*cos(a),1.5+.10*sin(a),Z-.16),(.1,1.5,Z-.20)] for a in[k*pi/3 for k in range(6)]],.004,"steel",1); point((.1,1.5,Z-.30),60,(1,.78,.50),.10)
    T([(X-.03,Y-.7,0),(X-.03,Y-.7,Z)],.035,"rust"); T([(X-.10,Y-.7,0),(X-.10,Y-.7,Z)],.022,"steel")
    # drain, cracks, front
    cyl((.35,1.7,.003),.075,.006,"dark"); 
def cellbars(y=0,door=True):
    multi([[(-1.25+i*.115,y,0),(-1.25+i*.115,y,2.75)] for i in range(23)],.0135,"steel",3)
    for z in(.10,.95,1.9,2.65): B(-1.3,y-.012,z,1.3,y+.012,z+.05,"steel",.004)
    if door: B(.80,y-.04,.98,.97,y+.03,1.16,"dark",.01); cyl((.885,y-.045,1.07),.018,.02,"chrome",(pi/2,0,0))
# ── C. visiting room. Glass at y=0; visitors at y<0, prisoners at y>0
BW=1.5
def hall():
    """The way in: the door stands open, the visitors' corridor is lit behind it."""
    B(-4.4,-10.6,-.1,-1.2,-6.5,0,"lino",0); B(-4.4,-10.6,2.7,-1.2,-6.7,2.8,"conc",0)
    for a,b,m in((0,1.25,"vlow"),(1.25,2.7,"vup")): B(-4.6,-10.6,a,-4.4,-6.7,b,m,0); B(-1.2,-10.6,a,-1.0,-6.7,b,m,0); B(-4.6,-10.8,a,-1.0,-10.6,b,m,0)
    for x0,x1 in((-3.12,-3.06),(-2.14,-2.08)): B(x0,-6.74,0,x1,-6.46,2.2,"dark",.006)
    B(-3.12,-6.74,2.14,-2.08,-6.46,2.2,"dark",.006); m=mat("dr",(.16,.22,.25),.45,bump=((30,.1,.003),))
    B(-3.10,-7.66,.02,-3.05,-6.74,2.12,m,.01); B(-3.048,-7.36,1.42,-3.04,-7.04,1.80,"cglass",0); B(-3.05,-7.60,1.0,-2.98,-7.50,1.18,"steel",.01)   # the leaf, swung into the corridor
    B(-3.2,-8.6,2.64,-2.0,-8.3,2.69,"cool",0); area((-2.6,-8.4,2.6),(-2.6,-8.0,0),1.1,34,(.84,.94,1),sy=.3)
def visiting(near_dividers=True,skip=()):
    bricks("vup",(.40,.41,.37),(.38,.39,.355),(.28,.29,.27),.40,.20,.5); bricks("vlow",(.085,.16,.19),(.075,.145,.175),(.05,.09,.11),.40,.20,.4); tiles("lino",(.30,.31,.29),(.13,.16,.17)); Z=3.0; X=4.5
    B(-X,-6.5,-.1,X,3.8,0,"lino",0); B(-X,-6.5,Z,X,3.8,Z+.1,mat("ceil",(.42,.43,.42),.9,bump=((40,.4,.004),)),0)
    for a,b,m in((0,1.25,"vlow"),(1.25,Z,"vup")): B(-X-.2,-6.5,a,-X,3.8,b,m,0); B(X,-6.5,a,X+.2,3.8,b,m,0); B(-X,3.6,a,X,3.8,b,m,0); B(-X,-6.7,a,-3.12,-6.5,b,m,0); B(-2.08,-6.7,a,X,-6.5,b,m,0)
    B(-3.12,-6.7,2.2,-2.08,-6.5,Z,"vup",0); hall()
    for s in(-1,1): B(s*X-s*.012,-6.5,1.23,s*X,3.6,1.27,"dark",0)
    B(-X,3.585,1.23,X,3.6,1.27,"dark",0); B(-X,-6.5,1.23,-3.12,-6.485,1.27,"dark",0); B(-2.08,-6.5,1.23,X,-6.485,1.27,"dark",0)
    # partition
    B(-X,-.07,0,X,.07,.80,"vlow",0); B(-X,-.10,2.15,X,.10,Z,"vup",0); B(-X,-.42,.78,X,.42,.835,"steel",.012); B(-X,-.012,.835,X,.012,2.15,"glass",0)
    B(-X,-.045,.835,X,.045,.875,"dark",.006); B(-X,-.045,2.10,X,.045,2.15,"dark",.006)
    n=6
    for i in range(n+1):
        x=-X+i*BW
        if i in skip: continue
        B(x-.03,-.05,.835,x+.03,.05,2.15,"dark",.006); B(x-.022,-.62,.835,x+.022,-.05,1.95,"white",.01); B(x-.022,.05,.835,x+.022,.62,1.95,"white",.01); B(x-.026,-.63,.80,x+.026,-.61,1.97,"steel",.004)
    for i in range(n):
        c=-X+(i+.5)*BW; words(str(i+1),.17,(c,-.105,2.42),"black",depth=.003); B(c-.16,-.103,2.29,c+.16,-.101,2.55,"white",0)
        for s in(-1,1):
            if (i+1) in skip and s<0: xw=-X+i*BW+.035; q=1
            else: xw=-X+(i+1)*BW-.035 if s<0 else -X+i*BW+.035; q=-1 if s<0 else 1
            if (i in skip and s>0): continue
            y=s*.36; B(xw,y-.05,1.22,xw+q*.04,y+.05,1.50,"dark",.008); hx=xw+q*.065
            T([(hx,y,1.27),(hx,y,1.47)],.016,"black"); ball((hx+q*.005,y,1.265),.030,"black",(1,1,.7)); ball((hx+q*.005,y,1.475),.030,"black",(1,1,.7))
            T([(hx+(xw+q*.02-hx)*(t/40)**2,y+.03*t/40+.10*sin(pi*t/40)*(t/20-1),1.25-.03*t/40-.33*sin(pi*t/40)**.8) for t in range(41)],.0075,"steel")   # a steel cable, hanging in one loop
            cyl((c,s*.80,.47),.17,.05,"steel"); T([(c,s*.80,0),(c,s*.80,.45)],.032,"steel"); cyl((c,s*.80,.012),.13,.024,"dark")
    # ceiling lights
    for x in(-3,0,3):
        for y in(-4.7,-1.7,2.0): B(x-.62,y-.16,Z-.05,x+.62,y+.16,Z-.005,"white",.01); B(x-.57,y-.12,Z-.056,x+.57,y+.12,Z-.048,"cool",0); area((x,y,Z-.09),(x,y,0),1.1,34 if y<0 else 26,(.84,.94,1),sy=.25)
    # prisoner side: steel door, window with bars, camera
    def door(x,y,s,lab):
        B(x-.55,y,0,x+.55,y+s*.05,2.2,"dark",.01); B(x-.48,y,.02,x+.48,y+s*.075,2.12,mat("dr",(.16,.22,.25),.45,bump=((30,.1,.003),)),.01); B(x-.16,y+s*.07,1.42,x+.16,y+s*.085,1.80,"cglass",.0); B(x+.32,y+s*.07,1.0,x+.42,y+s*.12,1.18,"steel",.01); words(lab,.11,(x,y+s*.09,2.34),"black",(pi/2,0,0 if s<0 else pi),.003); B(x-.4,y+s*.0,2.25,x+.4,y+s*.085,2.43,"white",.005)
        [ball((x+a*.44,y+s*.075,z),.012,"steel") for a in(-1,1) for z in(.1,.6,1.1,1.6,2.05)]
    door(2.2,3.6,-1,"CELL BLOCK C"); words("EXIT",.13,(-2.6,-6.40,2.36),"black",(pi/2,0,pi),.003); B(-2.95,-6.5,2.26,-2.25,-6.415,2.49,"white",.005)
    B(-X+.05,2.9,2.62,-X+.35,3.05,2.74,"white",.02)
    for x,y,s in((-4.2,-6.2,1),(4.2,-6.2,1)): T([(x,y,Z),(x,y,Z-.18)],.02,"dark"); c=cyl((x,y,Z-.24),.055,.22,"white",(1.25,0,.7 if x>0 else -.7))
    # notices, clock
    def sheet(x,y,z,w,h,tt,s=-1,ax="x",col="paper"):
        if ax=="x": B(x-w/2,y,z-h/2,x+w/2,y+s*.004,z+h/2,col,0); rot=(pi/2,0,0 if s<0 else pi); at=lambda dz:(x,y+s*.006,z+dz)
        else: B(x,y-w/2,z-h/2,x+s*.004,y+w/2,z+h/2,col,0); rot=(pi/2,0,pi/2 if s>0 else -pi/2); at=lambda dz:(x+s*.006,y,z+dz)
        for k,(l,hh) in enumerate(tt): words(l,hh,at(h/2-.07-sum(q[1]*1.6 for q in tt[:k])-hh/2),"black",rot,.0008)
    sheet(-.4,3.6,1.95,.62,.46,[("NO CONTACT",.085),("HANDS VISIBLE",.05),("AT ALL TIMES",.05)]); sheet(X,-2.4,1.85,.5,.66,[("VISITOR",.07),("RULES",.07),("ONE VISITOR",.035),("30 MINUTES",.035),("NO PHONES",.035),("NO GIFTS",.035)],-1,"y"); sheet(X,-3.2,1.95,.42,.30,[("CAMERAS",.055),("RECORDING",.045)],-1,"y",mat("yp",(.62,.48,.08),.7))
    sheet(-X,-1.6,1.9,.5,.36,[("SPEAK THROUGH",.045),("PHONE ONLY",.05)],1,"y")
    cyl((.9,3.585,2.4),.19,.03,"black",(pi/2,0,0)); cyl((.9,3.567,2.4),.17,.01,"white",(pi/2,0,0)); T([(.9,3.555,2.4),(.9+.07,3.555,2.46)],.006,"black"); T([(.9,3.555,2.4),(.9-.02,3.555,2.53)],.004,"black")
    B(-1.5,-6.28,.43,1.6,-5.88,.47,"wood",.01); [B(x-.02,-6.25,0,x+.02,-5.92,.43,"steel",.004) for x in(-1.3,0,1.4)]
def desk(x=3.1,y=-4.6):
    """The guard's desk. He sits at x, looking towards -x."""
    B(x-.85,y-.85,0,x-.80,y+.85,.98,"vlow" if "vlow" in M else "conc",.01); B(x-.95,y-.95,.98,x-.45,y+.95,1.02,"wood",.012); B(x-.80,y-.85,.70,x-.1,y+.85,.735,"wood",.01); B(x-.8,y-.9,0,x-.1,y-.85,.98,"wood",.01)
    sx,sy=x-.36,y+.06; B(sx-.03,sy-.29,.86,sx+.005,sy+.29,1.21,"black",.012); T([(sx-.02,sy,.735),(sx-.02,sy,.95)],.022,"dark"); cyl((sx-.02,sy,.742),.11,.014,"dark")
    B(x-.28,y-.18,.737,x-.12,y+.26,.755,"black",.006); [B(x-.27+i*.034,y-.17+j*.034,.755,x-.243+i*.034,y-.143+j*.034,.762,"dark",.002) for i in range(4) for j in range(12)]
    cyl((x-.60,y-.45,1.07),.038,.10,"white"); T([(x-.60,y-.485,1.045),(x-.60,y-.515,1.07),(x-.60,y-.485,1.10)],.006,"white"); cyl((x-.60,y-.45,1.115),.034,.004,"black")
    B(x-.75,y+.40,1.021,x-.53,y+.70,1.029,"paper",0); B(x-.77,y+.38,1.018,x-.51,y+.72,1.022,"wood",.002); T([(x-.55,y+.5,1.034),(x-.66,y+.62,1.034)],.004,"black"); words("SIGN IN",.03,(x-.64,y+.55,1.0305),"black",(0,0,-pi/2),.0004)
    B(x-.62,y-.80,1.02,x-.50,y-.62,1.05,"black",.008); T([(x-.57,y-.71,1.05),(x-.57,y-.71,1.30)],.004,"steel"); return sx,sy
# ── people as cards standing in the place
from cast import make,save,Pose
def shadowmat():
    m=bpy.data.materials.new("sh"); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); o=N.new("ShaderNodeOutputMaterial"); x=N.new("ShaderNodeMixShader"); t=N.new("ShaderNodeBsdfTransparent"); d=N.new("ShaderNodeBsdfDiffuse"); d.inputs[0].default_value=(0,0,0,1); g=N.new("ShaderNodeTexGradient"); g.gradient_type="SPHERICAL"; c=N.new("ShaderNodeTexCoord"); L.new(c.outputs["Object"],g.inputs[0]); q=N.new("ShaderNodeMath"); q.operation="MULTIPLY"; q.inputs[1].default_value=.85; L.new(g.outputs[1],q.inputs[0]); L.new(q.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(d.outputs[0],x.inputs[2]); L.new(x.outputs[0],o.inputs[0]); return m
_k=0
def actor(who,P,at,cam,px=3.2,over="",box=None,s=1.0,glow=.10,contact=True,full=False,shadow=True,tint=1,roll=0):
    """A drawn person standing at `at`, turned to the camera. Returns joint -> world point."""
    global _k; _k+=1; im,mpp,an,J=make(who,P,px,over,box); fn=f"tex/a{os.getpid()}_{_k}.png"; save(fn,im); mpp*=s; H,W=im.shape[:2]; at=Vector(at); d=Vector(cam)-at
    if not full: d.z=0
    d.normalize(); r=Vector((0,0,1)).cross(d).normalized(); u=d.cross(r).normalized()
    if roll: r,u=r*cos(roll)+u*sin(roll),u*cos(roll)-r*sin(roll)
    w=lambda x,y:at+r*((x-an[0])*mpp)+u*((an[1]-y)*mpp); o=card(fn,w(0,0),w(W,0),w(W,H),w(0,H),shadow=shadow,rough=.85); m=o.data.materials[0]; N,L=m.node_tree.nodes,m.node_tree.links; p=N["Principled BSDF"]; p.inputs["Specular IOR Level"].default_value=.15; ti=[n for n in N if n.type=="TEX_IMAGE"][0]; L.new(ti.outputs[0],p.inputs["Emission Color"]); p.inputs["Emission Strength"].default_value=glow
    if contact:
        me=bpy.data.meshes.new("cs"); q=1; me.from_pydata([(-q,-q,0),(q,-q,0),(q,q,0),(-q,q,0)],[],[(0,1,2,3)]); me.materials.append(shadowmat()); c=link(bpy.data.objects.new("cs",me)); c.location=(at.x,at.y,at.z+.012); c.scale=(.48*s,.30*s,1)
    return dict({k:w(*v) for k,v in J.items() if np.ndim(v)},obj=o,right=r,mpp=mpp)
def shoot(fn,eye,at,lens=30,W=1080,H=1920,k=1.0,spp=48,fstop=None,focus=None,expo=0.0,look="AgX - Medium High Contrast",roll=0):
    c=bpy.data.cameras.new("c"); o=link(bpy.data.objects.new("c",c)); o.location=eye; q=(Vector(at)-Vector(eye)).to_track_quat("-Z","Y").to_euler(); o.rotation_euler=q
    if roll: o.rotation_euler.rotate_axis("Z",roll)
    c.sensor_fit="VERTICAL" if H>W else "HORIZONTAL"; c.sensor_width=36; c.sensor_height=36; c.lens=lens; c.clip_start=.02; c.clip_end=600
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(Vector(focus or at)-Vector(eye)).length
    sc.camera=o; r=sc.render; r.engine="CYCLES"; y=sc.cycles; y.samples=spp; y.use_adaptive_sampling=True; y.adaptive_threshold=.03; y.use_denoising=True; y.max_bounces=6; y.diffuse_bounces=3; y.glossy_bounces=3; y.transparent_max_bounces=24; y.sample_clamp_indirect=4; y.use_light_tree=True
    r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,int(k*100); r.image_settings.file_format="PNG"; r.filepath=fn; v=sc.view_settings; v.view_transform="AgX"; v.exposure=expo
    try: v.look=look
    except Exception as e: print("look",e)
    import time; t=time.time(); bpy.ops.render.render(write_still=True); print(fn,"%.0fs"%(time.time()-t),flush=True)

def scr(eye,at,lens,x,dist,z=0,W=1080,H=1920):
    """Ground point that lies `dist` metres ahead and x half-widths to the side of the middle of the picture."""
    f=Vector(at)-Vector(eye); f.z=0; f.normalize(); r=f.cross(Vector((0,0,1))); hw=18/lens*(W/H if H>W else 1); p=Vector(eye)+f*dist+r*(x*hw*dist); return (p.x,p.y,z)
