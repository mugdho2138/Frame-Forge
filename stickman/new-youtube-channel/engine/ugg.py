"""Ugg, the tiny caveman in your head, and two people of his week."""
from crew import *; from crew import SH; import crew
SH.update(ugg=(.335,.262,-.015),dan=(.300,.292,0),mia=(.292,.295,0))
def mop(p,L,P):
    k=p.k; rx,ry,_=SH["ugg"]; T=P.turn; r=np.random.default_rng(6)
    def bush():
        n=11; a=np.linspace(-.30,pi+.30,n); tip=[(rx*cos(t)*(1.50+.16*(i%2)+.05*r_[i]),ry*.18+ry*sin(t)*(1.78+.24*(i%2)+.10*r_[i])) for i,t in enumerate(a)]
        k.move_to(rx*.99,-ry*.50)
        for i,(x,y) in enumerate(tip):
            k.line_to(x,y)
            if i<n-1: t=(a[i]+a[i+1])/2; k.line_to(rx*cos(t)*1.20,ry*.18+ry*sin(t)*1.36)
        k.line_to(-rx*.99,-ry*.50); k.line_to(-rx*.84,ry*.18)
        z=[-.66,-.46,-.27,-.08,.12,.32,.52,.70]; 
        for i,x in enumerate(z): k.line_to(x*rx+T*.03,ry*(.40 if i%2 else .74))
        k.line_to(rx*.84,ry*.18); k.close_path()
    r_=r.uniform(-1,1,11); bush(); p.soft(L.hair,-rx,ry*1.9,rx*.7,-.05,.72,1.55); k.fill(); k.save(); bush(); k.clip()
    for i in range(20): t=r.uniform(0,pi); k.move_to(rx*cos(t)*.75,ry*.3+ry*sin(t)*.75); k.curve_to(rx*cos(t)*1.0,ry*.3+ry*sin(t)*1.1,rx*cos(t+.1)*1.2,ry*.2+ry*sin(t+.1)*1.4,rx*cos(t+.05)*1.42,ry*.2+ry*sin(t+.05)*1.7); p.ink(.012,"ff9a4d" if i%2 else INK,.55)
    k.restore(); bush(); p.ink(.032)
    # bone in the hair
    k.save(); k.translate(.02,ry*1.52); k.rotate(.16)
    def bone():
        for s in(1,-1): pass
        k.move_to(-.17,.022); k.line_to(.17,.022); k.curve_to(.19,.085,.26,.075,.235,.012); k.curve_to(.275,-.03,.23,-.085,.17,-.026); k.line_to(-.17,-.026); k.curve_to(-.23,-.085,-.275,-.03,-.235,.012); k.curve_to(-.26,.075,-.19,.085,-.17,.022); k.close_path()
    bone(); p.soft("fff3da",0,-.06,0,.07,.82,1.04); k.fill_preserve(); p.ink(.022); k.restore()
    # one heavy brow, war paint, the tooth
    x=T*.10; y=ry*.36+.03*P.lift; b=P.brow*.045
    k.move_to(x-.205,y-b); k.curve_to(x-.12,y+.045,x-.05,y-.012,x,y-.018); k.curve_to(x+.05,y-.012,x+.12,y+.045,x+.205,y-b); p.ink(.062); 
    for s in(-1,1):
        for j in(0,1): k.move_to(x+s*(.205+.022*j),-.085-.042*j); k.line_to(x+s*(.268+.012*j),-.070-.042*j); p.ink(.022,"3fb7c9")
stick.EXTRAS["mop"]=("head",mop)
def tooth(p,L,P):
    k=p.k; x=P.turn*.10
    if P.mouth in("shout","grin","a"): y=-.222; k.move_to(x+.030,y); k.line_to(x+.040,y+.050); k.line_to(x+.074,y+.044); k.line_to(x+.072,y); k.close_path(); k.set_source_rgb(*RGB("fff8e2")); k.fill_preserve(); p.ink(.012)
stick.EXTRAS["tooth"]=("head",tooth)
def pelt(p,L,P):
    k=p.k; f=.196*L.belly; h=.56
    def body(): p.curve([(-f*1.02,.02),(-f*1.06,h*.42),(-f*.92,h*.80),(-f*.45,h*.97),(f*.45,h*.97),(f*.92,h*.80),(f*1.06,h*.42),(f*1.02,.02),(f*.6,-.05),(0,-.06),(-f*.6,-.05)],True)
    body(); p.soft(L.skin,-f,0,f,h,.80,1.05); k.fill_preserve(); p.ink(.034)
    def fur():
        k.move_to(-f*1.16,h*.56); k.curve_to(-f*.5,h*.62,f*.1,h*.80,f*.36,h*1.03); k.line_to(f*.98,h*.98); k.curve_to(f*1.24,h*.60,f*1.24,h*.2,f*1.22,-.03); n=7
        for i in range(n): a=f*1.22-(i+.5)*f*2.44/n; b=f*1.22-(i+1)*f*2.44/n; k.line_to(a,-.115 if i%2 else -.085); k.line_to(b,-.03)
        k.curve_to(-f*1.24,h*.2,-f*1.22,h*.4,-f*1.16,h*.56); k.close_path()
    fur(); p.soft("8a94b8",-f,0,f,h,.70,1.18); k.fill(); k.save(); fur(); k.clip(); r=np.random.default_rng(2)
    for _ in range(30): x,y=r.uniform(-f*1.1,f*1.1),r.uniform(-.02,h*.95); k.move_to(x,y); k.curve_to(x+.008,y-.02,x-.006,y-.03,x+.010,y-.05); p.ink(.011,"cdd5ee" if r.random()<.5 else INK,.55)
    k.restore(); fur(); p.ink(.032)
    k.move_to(-f*1.18,h*.20); k.curve_to(-f*.4,h*.13,f*.4,h*.13,f*1.2,h*.20); p.ink(.050); k.move_to(-f*1.18,h*.20); k.curve_to(-f*.4,h*.13,f*.4,h*.13,f*1.2,h*.20); p.ink(.026,"c98a3e"); p.oval(-.02,h*.150,.040,.032); k.set_source_rgb(*RGB("fff3da")); k.fill_preserve(); p.ink(.015)
stick.EXTRAS["pelt"]=("body",pelt)
@hold("club")
def club(p,x,y,P):
    k=p.k; k.save(); k.translate(x,y); k.rotate(-.45)
    def c(): k.move_to(-.030,-.10); k.curve_to(-.035,.10,-.105,.26,-.095,.40); k.curve_to(-.08,.50,.08,.50,.095,.40); k.curve_to(.105,.26,.035,.10,.030,-.10); k.close_path()
    c(); p.soft("a5673a",-.1,0,.1,.3,.70,1.15); k.fill_preserve(); p.ink(.028)
    for a,b in((-.05,.36),(.045,.30),(-.02,.24)): p.oval(a,b,.017,.014); k.set_source_rgb(*RGB("6b3d20")); k.fill()
    p.oval(0,0,.040,.037); k.set_source_rgb(*RGB(INK)); k.fill(); k.restore()
@hold("mobile")
def mobile(p,x,y,P):
    k=p.k; k.save(); k.translate(x,y+.06); k.rotate(.14); k.rectangle(-.068,-.10,.136,.245); k.set_source_rgb(*RGB("23283a")); k.fill_preserve(); p.ink(.026); k.rectangle(-.052,-.075,.104,.195); k.set_source_rgb(*RGB("bff1ff")); k.fill(); k.arc(0,.045,.032,0,6.3); k.set_source_rgb(*RGB("39c46a")); k.fill(); k.move_to(-.014,.045); k.line_to(.014,.045); p.ink(.012,"ffffff"); p.oval(.0,-.085,.040,.037); k.set_source_rgb(*RGB(INK)); k.fill(); k.restore()
@hold("pail")
def pail(p,x,y,P):
    k=p.k; k.save(); k.translate(x,y); k.rotate(.16); k.translate(0,-.160)
    k.arc(0,.01,.150,.1,pi-.1); p.ink(.024)
    def b(): k.move_to(-.165,.02); k.line_to(-.125,-.26); k.curve_to(-.06,-.285,.06,-.285,.125,-.26); k.line_to(.165,.02); k.close_path()
    b(); p.soft("3f86e0",-.16,0,.14,0,.78,1.12); k.fill_preserve(); p.ink(.030); p.oval(0,.02,.165,.045); k.set_source_rgb(*RGB("a8e4ff")); k.fill_preserve(); p.ink(.024); p.oval(-.05,.028,.05,.012); k.set_source_rgb(1,1,1); k.fill(); k.restore()
    p.oval(x,y+.0,.040,.037); k.set_source_rgb(*RGB(INK)); k.fill()
def belt(p,L,P):
    k=p.k; f=.196*L.belly; k.save(); k.rectangle(-f*1.03,-.04,f*2.06,.60); k.clip()
    for q in((f*.80,.60,-f*1.1,.09),(-f*1.2,.055,f*1.2,.055)): k.move_to(q[0],q[1]); k.line_to(q[2],q[3]); p.ink(.082); k.move_to(q[0],q[1]); k.line_to(q[2],q[3]); p.ink(.052,"5b6478")
    k.restore(); k.rectangle(-f*.98,.03,.075,.07); k.set_source_rgb(*RGB("d8321f")); k.fill_preserve(); p.ink(.016)
stick.EXTRAS["belt"]=("body",belt)
def apron(p,L,P):
    k=p.k; f=.196*L.belly
    def a(): k.move_to(-f*.45,.47); k.line_to(f*.45,.47); k.line_to(f*.60,.27); k.line_to(f*.98,.22); k.line_to(f*1.0,-.09); k.line_to(-f*1.0,-.09); k.line_to(-f*.98,.22); k.line_to(-f*.60,.27); k.close_path()
    for s in(-1,1): k.move_to(s*f*.40,.46); k.line_to(s*f*.52,.60); p.ink(.022)
    a(); p.soft("fff1d8",-f,0,f,.4,.86,1.03); k.fill_preserve(); p.ink(.026); k.rectangle(-f*.42,.02,f*.84,.13); p.ink(.018); k.move_to(-f*.98,.235); k.line_to(f*.98,.235); p.ink(.018)
stick.EXTRAS["apron"]=("body",apron)
add("ugg",skin="e2935a",style="none",hair="c2431c",wear="bare",top="e2935a",trim="e2935a",shoes="e2935a",belly=1.22,extra=("pelt","mop","tooth"))
add("dan",skin="f0bd92",style="messy",hair="4a3026",wear="tee",top="2f9d7c",trim="ffffff",shoes="2a2430",belly=1.0,extra=("belt",))
add("mia",skin="9a6040",style="bun",hair="2a1c22",wear="tee",top="e8574a",trim="ffd23f",shoes="2a2430",belly=.95,extra=("apron",))
def small(d,s,flip=1): return lambda k:(k.save(),k.scale(s*flip,s),d(k),k.restore())
