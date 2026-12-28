"""Lit pictures of the empty sets along the camera path. plates.py SETS scale samples OUT [gpu]"""
import sys,os; here=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[here,os.path.dirname(here)]; os.environ["OPENCV_IO_ENABLE_OPENEXR"]="1"
which,k,spp,out=sys.argv[1].split(","),float(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; GPU=len(sys.argv)>5
import sets; from sets import *; import path as PT, time, cv2
sets.actor=lambda *a,**q:dict(obj=None); WIDE=1.22; os.makedirs(out,exist_ok=True)
def crime(police):
    src=open(os.path.join(os.path.dirname(here),"shots.py")).read(); a=src.index("def s04():"); b=src.index("\ndef s05"); body=src[a:b]
    import re; body=re.sub(r"\n    J=actor\(\"sable\".*","",body); body=body[:body.index("    for p,c_ in(((-6")]
    body=body.replace('c=[o for o in bpy','import cv2 as _c\n    c=[o for o in bpy'); g={**globals()}; exec(body+"\n",g); g["s04"]()
    if police:
        for o in list(bpy.data.objects):
            if o.type=="MESH" and any(m and m.name.startswith("blood") for m in o.data.materials): bpy.data.objects.remove(o)
        pic((-.55,-.35,.004),(1.75,-.75,.004),(1.55,-2.05,.004),(-.75,-1.65,.004),"tex/pool.png",rough=.06,shadow=False)
        for x,y,z,w,h in((-.62,-.98,.62,.16,.16),): pass
    else:
        for o in list(bpy.data.objects):
            ms=[m.name for m in getattr(o.data,"materials",[]) if m]
            if any(n.startswith(("blood","tape","yell")) for n in ms) or o.name.startswith(("tp","t.")) or o.name=="t" or any("card" in n for n in ms) or (o.type=="MESH" and any(n.startswith("steel") for n in ms) and abs(o.location.y+1.5)<.4) or (any(n.startswith("dark") for n in ms) and abs(o.location.y+1.5)<.4 and o.location.z<.1): bpy.data.objects.remove(o)
def pool():
    import cairocffi as cr
    n=1400; s=cr.ImageSurface(cr.FORMAT_ARGB32,n,n); k_=cr.Context(s); rg=np.random.default_rng(12)
    def blob(x,y,r,j=.22,col=(.20,.004,.006),al=1):
        m=26; rr=r*(1+j*np.convolve(np.tile(rg.normal(0,1,m),3),np.ones(4)/4,"same")[m:2*m]); th=np.arange(m)*2*pi/m; P=np.stack([x+np.cos(th)*rr*1.25,y+np.sin(th)*rr*.85],1); k_.move_to(*((P[0]+P[-1])/2))
        for i in range(m): a=P[i]; b=(P[i]+P[(i+1)%m])/2; c=k_.get_current_point(); k_.curve_to(c[0]+(a[0]-c[0])*2/3,c[1]+(a[1]-c[1])*2/3,b[0]+(a[0]-b[0])*2/3,b[1]+(a[1]-b[1])*2/3,*b)
        k_.set_source_rgba(*col,al); k_.fill()
    blob(560,640,265); blob(760,760,170,.3); blob(560,650,200,.2,(.13,.002,.004)); blob(730,740,100,.3,(.13,.002,.004))
    for _ in range(170): a=rg.uniform(0,6.28); d=300+rg.exponential(130); blob(640+cos(a)*d*1.1,690+sin(a)*d*.75,max(2.5,rg.exponential(9)),.12)
    k_.set_line_cap(1)
    for q in range(9): y0=560+q*9+rg.normal(0,3); k_.set_line_width(rg.uniform(4,15)); k_.set_source_rgba(.17,.004,.006,rg.uniform(.35,.8)); k_.move_to(560,y0); k_.curve_to(500,y0-150,470,y0-280,430+q*5,y0-430-rg.uniform(0,70)); k_.stroke()
    s.write_to_png("tex/pool.png")
def lights(keep): 
    for o in bpy.data.objects:
        if o.type=="LIGHT": o.hide_render=not keep(o)
def build(s):
    if s in"AFGIW":
        start(); sets.pic_=pic; exterior((-45,24) if s in"FG" else (-24,24),beam=(4,-9,0) if s not in"FG" else (-9,-1,3)); sky(.125)
        for o in list(bpy.data.objects):
            if o.data and getattr(o.data,"materials",None) and any(m and any(n.type=="TEX_IMAGE" and "link" in n.image.name for n in m.node_tree.nodes) for m in o.data.materials if m and m.node_tree): bpy.data.objects.remove(o)
        area((-3,-14 if s not in"FG" else -17,6),(-3,-7 if s not in"FG" else -10,0),4,260,(.75,.85,1)); area((3,-6,5),(-3,-9,0) if s in"FG" else (-3,-6,0),1.5,260,(1,.74,.42))
        if s in"FG":   # the gate has rolled shut behind her
            for z in(.18,2.3,4.0): B(-3.1,.16,z,3.1,.24,z+.10,"steel",.01)
            multi([[(-3.0+i*.15,.20,.18),(-3.0+i*.15,.20,4.05)] for i in range(41)],.020,"steel",1)
        if s=="F": spot((FXX-8,-9,9),(FXX,0,3),2600,(.8,.9,1),34,.1,.6)
        if s=="G": area((-13.5,5.5,6.5),(-9.5,.3,2.2),2.2,300,(.80,.88,1)); spot((-25,18.5,11),(FXX,.4,2.6),5200,(.85,.93,1),16,.4,.5)
        if s=="I": area((.6,-10.5,4.6),(-4.2,-8.8,.6),1.6,110,(1,.80,.55))
        if s=="W": area((3.6,-4.4,4.4),(.6,-3.2,.5),1.6,90,(1,.80,.55))
        return [("",None)],.8
    if s=="B0": start(); crime(False); return [("",None)],.75
    if s=="B1": pool(); start(); crime(True); return [("r","r"),("b","b"),("w","w")],.75
    if s=="C":
        g={**globals()}; src=open(os.path.join(os.path.dirname(here),"shots.py")).read(); a=src.index("def s05():"); b=src.index("\ndef s06"); body=src[a:b]; i=body.index('S("05"'); body=body[:i]+"pass\n"; j=body.index('G=actor') if 'G=actor' in body else -1; g["POSES"]={}; exec(body,g); g["s05"](); return [("",None)],.9
    if s in"DJ": start(); cell((5,6) if s=="J" else ());  area((.8,-.6,2.5),(-.5,1.7,.9),.7,24,(1,.84,.62)); area((0,-2.4,2.6),(0,0,1),1.2,16,(.55,.66,.9)); dark((.3,.4,.6),.10); return [("",None)],.55
    if s=="E": start(); visiting(skip=(1,2)); desk(); dark((.5,.6,.7),.06); area((2.80,-4.55,1.10),(3.6,-4.55,1.25),.42,13,(.50,.78,1),sy=.3); return [("",None)],.4
FXX=PT.FX
def dmat():
    m=bpy.data.materials.new("depth"); m.use_nodes=True; N,L=m.node_tree.nodes,m.node_tree.links; N.clear(); o=N.new("ShaderNodeOutputMaterial"); e=N.new("ShaderNodeEmission"); c=N.new("ShaderNodeCameraData"); L.new(c.outputs["View Z Depth"],e.inputs[0]); L.new(e.outputs[0],o.inputs[0]); return m
from mathutils import Matrix
for s in which:
    t0=time.time(); states,expo=build(s); sc_=bpy.context.scene; K=s[0]; ts=PT.KEYS[K]
    if s=="B0": ts=[t for t in ts if t<18]
    if s=="B1": ts=[t for t in ts if t>15]
    r=sc_.render; r.engine="CYCLES"; y=sc_.cycles; y.use_adaptive_sampling=True; y.adaptive_threshold=.03; y.max_bounces=6; y.diffuse_bounces=3; y.glossy_bounces=3; y.transparent_max_bounces=16; y.sample_clamp_indirect=4; y.use_light_tree=True; r.use_persistent_data=True
    if GPU:
        p=bpy.context.preferences.addons["cycles"].preferences
        for ty in("OPTIX","CUDA"):
            try: p.compute_device_type=ty; p.get_devices(); 
            except Exception as e: print(e); continue
            if any(d.type==ty for d in p.devices): break
        want=os.environ.get("GPUI"); g=[d for d in p.devices if d.type!="CPU"]
        for i,d in enumerate(p.devices): d.use=d.type!="CPU" and (want is None or g.index(d)==int(want)%max(1,len(g)))
        y.device="GPU"
    r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,int(k*100); sc_.view_settings.view_transform="AgX"; sc_.view_settings.look="AgX - Medium High Contrast"; sc_.view_settings.exposure=expo
    c=bpy.data.cameras.new("c"); o=link(bpy.data.objects.new("c",c)); sc_.camera=o; c.sensor_fit="VERTICAL"; c.sensor_height=36; c.clip_start=.01; c.clip_end=600; D=dmat(); base={q.name:q.data.energy for q in bpy.data.objects if q.type=="LIGHT"}
    see=[q for q in bpy.data.objects if q.type in("MESH","CURVE") and any(m and m.name.startswith(("glass","beam","cglass" if s[0]=="B" else "glass")) for m in q.data.materials)]
    extra={}
    if s=="B1":
        for n,p_,c_ in(("r",(6.2,-.5,2.6),(1,.03,.03)),("b",(-6,-1,2.4),(.05,.15,1))): extra[n]=spot(p_,(0,1.5,1),4200,c_,95,.15,.8)
    if s[0]=="B":
        a1=area((1,-6,5),(0,2,0),3,330,(.65,.76,1)); a2=area((-1,6.7,3.1),(-1,3,0),1.5,260 if s=="B0" else 90,(1,.76,.45)); sky(.05,tint=(.35,.5,1))
        if s=="B0": spot((-.2,1.0,3.3),(-.2,-.6,0),420,(1,.80,.52),95,.1,.8)
    bgw=sc_.world.node_tree.nodes["Background"].inputs[1]; bg0=bgw.default_value
    ON=os.environ.get("ONLY"); ON=ON and [int(q) for q in ON.split(",")]
    for n,(tag,st) in [(i,q) for i in range(len(ts)) for q in states if not ON or i in ON]:
        t=ts[n]; _,E_,A_,L_=PT.cam(t,K); f,rr,u=PT.basis(E_,A_); o.matrix_world=Matrix(((rr[0],u[0],-f[0],E_[0]),(rr[1],u[1],-f[1],E_[1]),(rr[2],u[2],-f[2],E_[2]),(0,0,0,1))); c.lens=L_/WIDE
        if s=="B1":
            for q in bpy.data.objects:
                if q.type=="LIGHT": q.hide_render=(q is extra.get("r"))!=(st=="r") if q in extra.values() and q is extra["r"] else (st!="b") if q is extra.get("b") else (st!="w")
            bgw.default_value=bg0 if st=="w" else 0
        y.samples=spp; y.use_denoising=True; r.filter_size if 0 else None; y.pixel_filter_type="BLACKMAN_HARRIS"; r.image_settings.file_format="PNG"; r.image_settings.color_mode="RGB"; sc_.view_settings.view_transform="AgX"; sc_.view_settings.exposure=expo; fn=f"{out}/{K}{'0' if s=='B0' else ''}_{n+(len(PT.KEYS[K])-len(ts) if s=='B1' else 0):02d}{tag}"; r.filepath=fn+".png"; bpy.ops.render.render(write_still=True)
        if tag in("","w"):
            y.samples=1; y.use_denoising=False; y.pixel_filter_type="BOX"; r.filter_size=.01; bpy.context.view_layer.material_override=D
            for q in see: q.hide_render=True
            w0=sc_.world; sc_.world=None; r.image_settings.file_format="OPEN_EXR"; r.image_settings.color_depth="32"; r.filepath=fn+".exr"; bpy.ops.render.render(write_still=True); sc_.world=w0; bpy.context.view_layer.material_override=None; r.filter_size=1.5
            for q in see: q.hide_render=False
            im_=bpy.data.images.load(fn+".exr"); im_.colorspace_settings.name="Non-Color"; w_,h_=im_.size; d=np.empty(w_*h_*im_.channels,"f4"); im_.pixels.foreach_get(d); d=d.reshape(h_,w_,-1)[::-1,:,0].copy(); bpy.data.images.remove(im_); d[d<=0]=400; np.save(fn+".npy",d.astype("f4")) if not GPU else cv2.imwrite(fn+"_z.png",((np.log2(np.clip(d,.016,1000))+6)*4095).clip(0,65535).astype("u2")); os.remove(fn+".exr")
        print(fn,"%.0fs"%(time.time()-t0),flush=True)
