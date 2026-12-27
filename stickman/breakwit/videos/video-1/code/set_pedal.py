L_LEV=0
car_=w.mat("33363d",CLOTH,.95,fr=0); mat_=w.mat("1c1d21",CLOTH,.85,fr=0); pl=w.mat("40444c",CLOTH,.7,fr=0); bk=w.mat("17181b",ro=.4,wear=0,fr=0); ch=w.mat("dfe3e8",STEEL,.14,1); water(lev=-999)
z=np.linspace(-1.0,1.25,60); y=np.where(z<.45,0,(z-.45)**1.5*1.15); X,Z=np.meshgrid(np.linspace(-1.1,1.1,60),z); Y=np.repeat(y[:,None],60,1)+.004*np.sin(X*40)*np.sin(Z*33); w.grid(np.stack([X,Y,Z],2),car_,flip=True)
w.box((.02,.022,.0),(.86,.03,.86),mat_,.012); [w.box((.02,.040,-.36+i*.06),(.78,.010,.022),mat_,.004) for i in range(13)]; w.box((-.95,.45,.2),(.34,.95,2.4),pl,.08,k=4); w.box((.98,.45,.2),(.20,.95,2.4),w.mat("a8794f",CLOTH,.7,fr=0),.05,k=4); w.box((.885,.62,.0),(.03,.10,.8),pl,.02)
pillow(w,(0,1.02,.62),(2.0,.30,.70),pl,e=.35); w.tube([(-.75,.875,.46),(.75,.875,.46)],.008,ch,8); w.tube([(.0,.86,.62),(.0,.72,.80),(.02,.62,.98)],.030,bk,12); [w.tube([(q,.86,.72),(q+.05,.66,.84),(q+.02,.55,1.0)],.010,w.mat(c_,CLOTH,.6,fr=0),8) for q,c_ in((.32,"c8392b"),(.36,"e8b33a"),(.40,"3a6fc8"))]
BX,BY,BZ=.16,.115,.50
with B.part("brake"):
    w.box((BX,BY,BZ),(.200,.135,.030),bk,.012,rot(-52),k=4); [w.box((BX,BY+(i-2)*.021+.012,BZ-.016+(i-2)*.018),(.172,.010,.012),w.mat("55585f",CLOTH,.8,fr=0),.003,rot(-52),k=2) for i in range(5)]; w.tube([(BX,BY+.02,BZ+.03),(BX+.01,.34,.78),(BX,.86,.86)],.020,ch,12)
w.box((-.24,.30,.66),(.150,.110,.028),bk,.012,rot(-46),k=4); w.tube([(-.24,.32,.69),(-.24,.86,.82)],.018,ch,12); w.box((.50,.24,.60),(.105,.27,.030),bk,.012,rot(-48),k=4); w.tube([(.50,.26,.64),(.50,.86,.86)],.015,ch,12)
w.lamp((.1,1.5,-.6),.9,.5,"fff0dc",13,rot(60)); w.lamp((-.6,.86,.35),.4,.12,"ff4030",10,rot(90)); w.lamp((.70,.80,.30),.3,.12,"9fd0ff",9,rot(90))

B.open()
def press(t): return max(0,S(t,7.0,8.75)*(1-S(t,9.02,9.26)*.72)+S(t,9.34,9.50)*.72-S(t,9.62,9.74)*.72*0) if t<9.6 else 1-.6*S(t,9.6,9.74)*(1-S(t,9.80,9.92))
PV=np.array((BX,.86,.86))
def frame(t):
    global BY_,BZ_
    if not 6.5<=t<=10.0: return None
    d=press(t); an=30*(1-d)-3.0*d; M=rot(an); B.put("brake",PV-M@PV,M); q=PV+M@(np.array((BX,BY+.05,BZ-.05))-PV); L.water_set(np.array([.4,.1,.06,.03,.3,.4,-999,1],"f4").ctypes.data_as(ctypes.c_void_p))
    e,a,fv=path(t,[(6.5,(.13,1.55,-1.35),(.13,.62,.35),58),(7.1,(-.42,1.02,-.86),(.12,.40,.44),58),(8.8,(-.52,.86,-.70),(.14,.30,.44),54),(9.5,(-.50,.80,-.62),(.15,.27,.46),52),(10.0,(.05,1.12,-.55),(.10,.75,.75),58)]); c=Cam(tuple(e),tuple(a),fv,0,1.5); u,dep=show(c,t,look(sun=(.2,.9,-.4),sc=(7,6.4,5.6)),2.3,int(t*FPS),ink=.12); P0=q
    def leg(k):
        X,Y,kk,_=c.proj(tuple(P0),W,H); k.set_line_cap(cr.LINE_CAP_ROUND); k.set_source_rgba(*hx(INK)); k.set_line_width(.050*kk); k.move_to(X+.01*kk,Y-.02*kk); k.curve_to(X+.02*kk,Y+.15*kk,X+.10*kk,Y+.30*kk,X+.20*kk,Y+.9*kk); k.stroke(); k.save(); k.translate(X,Y); k.rotate(.08); k.move_to(-.062*kk,.105*kk); k.curve_to(-.095*kk,.0,-.080*kk,-.125*kk,.0,-.135*kk); k.curve_to(.080*kk,-.125*kk,.095*kk,.0,.062*kk,.105*kk); k.curve_to(.03*kk,.125*kk,-.03*kk,.125*kk,-.062*kk,.105*kk); k.close_path(); g=cr.LinearGradient(-.08*kk,-.12*kk,.08*kk,.10*kk); g.add_color_stop_rgba(0,*hx("8a5a78")); g.add_color_stop_rgba(1,*hx("3f2638")); k.set_source(g); k.fill_preserve(); k.set_line_width(.020*kk); k.set_source_rgba(*hx(INK)); k.stroke()
        k.move_to(-.055*kk,-.080*kk); k.curve_to(-.03*kk,-.060*kk,.03*kk,-.060*kk,.055*kk,-.080*kk); k.set_line_width(.010*kk); k.stroke()
        for i in range(4): k.move_to(-.034*kk,(-.045+i*.030)*kk); k.line_to(.034*kk,(-.037+i*.030)*kk); k.set_line_width(.011*kk); k.set_source_rgba(1,.95,.88,1); k.stroke()
        k.restore()
    
    sprite(u,leg,0,0,W,H); return u
