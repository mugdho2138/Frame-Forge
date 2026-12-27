from kit import *
STL=lambda w,ro=.28:w.mat("c9ccd0",STEEL,ro,1); DRK=lambda w:w.mat("34383e",PAINT,.5,.3,.6); CHR=lambda w:w.mat("e8e8ea",STEEL,.12,1)
def dial(mx="600",red=.75,val=.4,unit="PSI"):
    def d(k,W,H):
        k.scale(W/200,H/200); k.arc(100,100,100,0,2*pi); k.set_source_rgba(*hx("f6f0dd")); k.fill()
        for i in range(41):
            a=pi*.75+i/40*1.5*pi; r=74 if i%5==0 else 82; k.set_line_width(3.4 if i%5==0 else 1.6); k.set_source_rgba(*hx("b5271f" if i/40>red else "26221f")); k.move_to(100+91*cos(a),100+91*sin(a)); k.line_to(100+r*cos(a),100+r*sin(a)); k.stroke()
        for i in range(0,5): a=pi*.75+i/4*1.5*pi; text(k,str(int(int(mx)*i/4)),100+56*cos(a),100+56*sin(a)+6,17,"26221f","Fira Sans",True)
        text(k,unit,100,146,17,"26221f","Fira Sans",True); a=pi*.75+val*1.5*pi; k.move_to(100-18*cos(a),100-18*sin(a)); k.line_to(100+76*cos(a),100+76*sin(a)); k.set_line_width(6); k.set_source_rgba(*hx("c0281e")); k.stroke(); k.arc(100,100,9,0,2*pi); k.set_source_rgba(*hx("26221f")); k.fill()
    return d
def gauge(w,c,r,val=.4,mx="600",unit="PSI",rim=None,R=None):
    with w.push(c,R):
        w.lathe([(r*1.12,0),(r*1.18,r*.12),(r*1.18,r*.38),(r*1.08,r*.46),(r*.98,r*.42),(r*.98,r*.2),(0,r*.2)],rim or STL(w),40,R=rot(90)); w.sign((0,0,r*.215),r*2*.97,r*2*.97,dial(mx,.75,val,unit),px=420,wear=.3,ro=.35)
    return w
def plate(lines,bg="f0e6cc",fg="2a2320",border=True,font="Anton"):
    def d(k,W,H):
        rr(k,0,0,W,H,H*.06); k.set_source_rgba(*hx(bg)); k.fill()
        if border: rr(k,H*.05,H*.05,W-H*.1,H-H*.1,H*.05); k.set_line_width(H*.025); k.set_source_rgba(*hx(fg)); k.stroke()
        n=len(lines)
        for i,(s,z) in enumerate(lines): 
            k.save(); k.select_font_face(font); k.set_font_size(H*z); e=k.text_extents(s)[2]; k.restore(); y=H*(.12+.80*(i+.5)/n)+H*z*.36
            text(k,s,W/2,y,H*z*min(1,W*.86/max(e,1)),fg,font)
    return d
def hazard(a="f0b429",b="26221f",n=9):
    def d(k,W,H):
        k.set_source_rgba(*hx(a)); k.paint(); k.set_source_rgba(*hx(b)); s=W/n
        for i in range(-3,n+3): k.move_to(i*s,H); k.line_to(i*s+s/2,H); k.line_to(i*s+s/2+H,0); k.line_to(i*s+H,0); k.close_path(); k.fill()
    return d
def light(w,c,s,col,on=1,R=None):
    with w.push(c,R): w.box((0,0,0),(s*1.25,s*1.25,s*.3),DRK(w),s*.1,k=2); w.box((0,0,s*.15),(s,s,s*.34),w.mat(col,PIC if 0 else CLOTH,.3,em=0) if not on else w.mat(col,CLOTH,.3,em=2.2),s*.12,k=2)
def knob(w,c,r,m=None,R=None):
    with w.push(c,R): w.lathe([(r*1.4,0),(r*1.4,r*.2),(r,r*.3),(r*.9,r*1.2),(r*.75,r*1.35),(0,r*1.35)],m or DRK(w),18,R=rot(90)); w.box((0,r*.45,r*1.36),(r*.16,r*.8,r*.1),w.mat("f5f1e6",wear=0),.001,k=2)
def rack(w,W=.62,H=2.0,D=.55,col="86b8a4",seed=0,dark="3f5f58"):
    """grey-green electronics rack, front to +z, standing on y=0"""
    r=np.random.default_rng(seed); b=w.mat(col,ro=.42,wear=.9); d2=w.mat(dark,ro=.5,wear=.7); cream=w.mat("e4d9bd",ro=.45,wear=.8); s=STL(w)
    w.box((0,H/2,0),(W,H,D),d2,.018); f=D/2
    for sx in(-1,1): w.box((sx*(W/2-.02),H/2,f+.006),(.038,H-.02,.03),b,.008)
    y=.06; col2=["d8402f","f2b632","58c26a","fff1c4","58c26a","f2b632"]
    while y<H-.12:
        h=float(r.choice([.13,.18,.24,.30])); h=min(h,H-.04-y); p=r.choice([b,b,cream]); w.box((0,y+h/2,f+.012),(W-.085,h-.012,.03),p,.009); z=f+.028
        for sx in(-1,1):
            for sy in(-1,1): w.bolt((sx*(W/2-.062),y+h/2+sy*(h/2-.025),z),.0065,s)
        k=r.integers(0,5); x0=W/2-.10
        if h<.10: k=9
        if k==0:
            for i in range(int((h-.05)/.021)): w.box((0,y+.03+i*.021,z),(W*.62,.009,.008),w.mat("1f2624",wear=0),.002,k=2)
        elif k==1:
            n=2 if h<.2 else 2
            for i in range(n): gauge(w,(-x0*.55+i*x0*1.1,y+h/2,z-.006),min(h*.30,.075),float(r.uniform(.2,.7)),"400","VOLT")
        elif k==2:
            for i in range(5):
                for j in range(max(1,int((h-.05)/.06))): light(w,(-x0*.72+i*x0*.36,y+.045+j*.06,z),.034,col2[r.integers(6)],r.random()<.55)
        elif k==3:
            for i in range(4): knob(w,(-x0*.7+i*x0*.47,y+h*.4,z),.021)
            w.sign((0,y+h*.78,z+.002),W*.5,.028,plate([("  POWER   PHASE   TUNE   GAIN  ",.62)],"26322f","f3ecd6",False,"Fira Sans"),px=80)
        elif k==4:
            for sx in(-1,1): w.tube([(sx*x0*.7,y+h*.3,z),(sx*x0*.7,y+h*.3,z+.035),(sx*x0*.7,y+h*.7,z+.035),(sx*x0*.7,y+h*.7,z)],.007,s,8)
            w.sign((0,y+h/2,z+.002),W*.36,min(h*.45,.07),plate([(["RECEIVER","MEMORY 2","DATA LINK","RADIO"][r.integers(4)],.55)]),px=120)
        y+=h
    return w
def chair(w,col="c83a2c"):
    """red crew chair on floor rails, faces +z"""
    c=w.mat(col,CLOTH,.55); s=STL(w); d=DRK(w)
    for x in(-.17,.17): w.box((x,.03,0),(.05,.05,1.1),s,.01)
    w.box((0,.08,0),(.46,.06,.42),d,.02); w.tube([(0,.1,0),(0,.42,0)],.045,s,20); w.box((0,.47,.02),(.50,.10,.48),c,.045,k=4); w.box((0,.84,-.23),(.48,.62,.10),c,.045,rot(-8),k=4); w.box((0,1.24,-.30),(.30,.15,.09),c,.04,rot(-8),k=4)
    for x in(-1,1): w.box((x*.29,.68,.02),(.06,.045,.34),d,.02); w.tube([(x*.29,.67,-.1),(x*.27,.46,-.1)],.014,s,8)
    w.box((.05,.88,-.172),(.05,.60,.008),w.mat("26262c",CLOTH,.8),.003,rot(-8,0,24)); return w
def console(w,W=1.3,seed=1,num="1",keyx=.42,mir=1):
    """slanted launch desk, front to +z; the key switch sits on a red panel"""
    r=np.random.default_rng(seed); b=w.mat("86b8a4",ro=.4,wear=.9); d2=w.mat("4a6c64",ro=.5,wear=.6); cr_=w.mat("e8dcbd",ro=.42,wear=.8); s=STL(w); red=w.mat("c93426",ro=.35,wear=.8)
    w.box((0,.36,-.05),(W,.72,.55),d2,.02); w.box((0,.745,.10),(W+.04,.045,.62),w.mat("c98d52",WOOD,.35),.016); w.box((0,1.40,-.22),(W,1.30,.24),b,.03)
    for x in(-1,1): w.box((x*(W/2+.012),1.38,-.16),(.035,1.34,.34),d2,.012)
    for i in(-1,0,1): w.box((i*W*.3,.38,.232),(W*.27,.52,.025),b,.012); w.tube([(i*W*.3-.07,.55,.24),(i*W*.3-.07,.55,.275),(i*W*.3+.07,.55,.275),(i*W*.3+.07,.55,.24)],.008,s,8)
    z=-.10; w.box((-mir*W*.17,1.62,z),(W*.60,.72,.03),cr_,.012)
    for i in range(10):
        x=-mir*W*.17-W*.245+i*W*.0545; w.sign((x,1.935,z+.017),.05,.035,plate([(str(i+1),.75)],"2a332f","f7efd8",False),px=60)
        for j in range(6): light(w,(x,1.875-j*.068,z+.012),.040,["58c26a","fff1c4","f2b632","58c26a","fff1c4","d8402f"][j],(j<2) or r.random()<.18)
    w.sign((-mir*W*.17,1.385,z+.017),W*.50,.07,plate([("MISSILE  STATUS",.62)],"2a332f","f7efd8"),px=130)
    w.box((-mir*W*.17,1.10,z),(W*.60,.24,.03),b,.012)
    for i in range(6): knob(w,(-mir*W*.17-W*.23+i*W*.092,1.10,z+.014),.026)
    with w.push((mir*(W*keyx-W*.10),1.45,z+.01)):
        w.box((0,.02,0),(W*.29,.98,.04),red,.014); q=.02
        for sx in(-1,1):
            for sy in(-1,1): w.bolt((sx*W*.125,.02+sy*.455,q),.013,s)
        w.sign((0,.38,q+.002),W*.23,.12,plate([("LAUNCH",.62)],"f6eeda","b3261b"),px=150); keyswitch(w,(0,.12,q)); w.sign((0,-.13,q+.002),W*.21,.075,plate([("KEY  "+num,.66)],"26221f","f6c544",False),px=120); gauge(w,(0,-.31,q-.004),.075,.3,"30","SEC")
    return w
def keyswitch(w,c,r=.062,key=True,turn=0):
    s=CHR(w)
    with w.push(c): 
        w.lathe([(r*1.6,0),(r*1.6,.012),(r*1.45,.018),(r*1.05,.018),(r,.05),(r*.82,.058),(0,.058)],STL(w,.2),36,R=rot(90)); w.sign((0,0,.0195),r*2.85,r*2.85,lambda k,W,H:(k.arc(W/2,H/2,W/2,0,2*pi),k.set_source_rgba(*hx("f6eeda")),k.fill(),text(k,"SET",W*.5,H*.15,H*.13,"26221f"),text(k,"LAUNCH",W*.86,H*.56,H*.075,"b3261b","Anton")),px=300)
        if key:
            with w.push((0,0,.06),rot(0,0,turn)): w.box((0,0,.03),(.010,.030,.07),s,.003); w.torus(.034,.010,s,(0,0,.098),rot(0,90),28,10); w.box((0,0,.075),(.013,.05,.03),s,.004)
def phone(w,col="d8402f"):
    m=w.mat(col,ro=.2,wear=.1); w.box((0,.045,0),(.20,.09,.22),m,.03,k=4); w.lathe([(.062,0),(.062,.012),(.02,.018),(0,.018)],w.mat("f2ecda",ro=.25,wear=0),28,c=(0,.088,.035)); w.tube([(-.13,.125,-.05),(-.08,.135,-.05),(.08,.135,-.05),(.13,.125,-.05)],.02,m,14); w.ball((-.12,.11,-.05),.034,m,16); w.ball((.12,.11,-.05),.034,m,16); a=np.linspace(0,14*pi,120); w.tube(np.c_[-.13-.02*np.linspace(0,1,120)+.010*np.cos(a),.09-.07*np.linspace(0,1,120)+.010*np.sin(a),-.05+.14*np.linspace(0,1,120)],.0035,m,6,False)
def mug(w,col="f2ecda"):
    m=w.mat(col,ro=.18,wear=0); w.lathe([(.036,0),(.04,.004),(.04,.095),(.036,.095),(.036,.02),(0,.02)],m,28); w.torus(.026,.007,m,(.05,.05,0),n=24,k=8); w.lathe([(.036,.078),(0,.078)],w.mat("3a1f12",ro=.1,wear=0),24)
def binder(w,c,h=.28,col="2f59b8",R=None):
    with w.push(c,R): w.box((0,h/2,0),(.05,h,.22),w.mat(col,CLOTH,.6),.008,k=2); w.box((0,h*.62,.1105),(.034,h*.3,.002),w.mat("f5efdc",CLOTH,.7),.0005,k=2)
def ext(w):
    m=w.mat("d3301f",ro=.22,wear=.4); w.lathe([(.07,0),(.075,.01),(.075,.36),(.06,.41),(.025,.43),(.025,.46),(0,.46)],m,28); w.box((0,.48,.0),(.035,.05,.12),DRK(w),.01); w.tube([(0,.47,.05),(.05,.44,.09),(.09,.30,.06),(.085,.12,.03)],.010,DRK(w),10); w.sign((0,.22,.0765),.09,.13,plate([("FIRE",.4)],"f6eeda","b3261b"),px=150)
def tubelight(w,c,l=1.1,power=9,R=None):
    with w.push(c,R): w.box((0,0,0),(.24,.05,l+.08),w.mat("e9eae4",ro=.4,wear=.4),.014); [w.tube([(x,-.045,-l/2),(x,-.045,l/2)],.016,w.mat("fff3d8",GLOW,1,em=power),10) for x in(-.055,.055)]; [w.box((0,-.05,z),(.2,.012,.012),STL(w),.003,k=2) for z in np.linspace(-l*.4,l*.4,5)]
def cagelamp(w,c,col="ffc98a",power=22,R=None):
    with w.push(c,R):
        w.lathe([(.085,0),(.085,.03),(.06,.045),(0,.045)],STL(w),28); w.lathe([(.045,.045),(.052,.10),(.04,.16),(0,.18)],w.mat(col,GLOW,1,em=power),20)
        for i in range(6): a=i*pi/3; w.tube([(.07*cos(a),.03,.07*sin(a)),(.075*cos(a),.12,.075*sin(a)),(.045*cos(a),.195,.045*sin(a)),(0,.21,0)],.005,DRK(w),6)
        w.torus(.077,.005,DRK(w),(0,.10,0),rot(90),28,6)
def wheel(w,c,r,m,R=None,n=5):
    with w.push(c,R):
        w.torus(r,r*.10,m,n=64,k=16); w.lathe([(r*.2,-.02),(r*.2,.03),(r*.14,.05),(0,.05)],m,28,R=rot(90))
        for i in range(n): a=2*pi*i/n+.3; w.tube([(r*.15*cos(a),r*.15*sin(a),.0),(r*.97*cos(a),r*.97*sin(a),0)],r*.055,m,10)
        w.bolt((0,0,.045),r*.09,STL(w))
