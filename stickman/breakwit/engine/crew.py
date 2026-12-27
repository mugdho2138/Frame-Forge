"""Cole and Moss, the repair crew: the first ink style with a head shape, a lamp cap and a work jacket of their own."""
import inspect,numpy as np
from ink import stick,ink,extra,hold,RGB,INK
from math import pi,sin,cos
SH={"cole":(.250,.330,.055),"moss":(.345,.270,-.012)}
def skull_path(p,L,rx,ry,T):
    k=p.k
    if L.name=="cole": p.curve([(0,ry),(rx*.80,ry*.72),(rx*1.0,ry*.10),(rx*.93,-ry*.48),(rx*.52,-ry*.90),(.02*T,-ry),(-rx*.52,-ry*.90),(-rx*.93,-ry*.48),(-rx,ry*.10),(-rx*.80,ry*.72)],True)
    elif L.name=="moss": p.curve([(0,ry),(rx*.62,ry*.95),(rx*.94,ry*.55),(rx*1.0,-ry*.15),(rx*.93,-ry*.72),(rx*.60,-ry*.98),(0,-ry*1.03),(-rx*.60,-ry*.98),(-rx*.93,-ry*.72),(-rx,-ry*.15),(-rx*.94,ry*.55),(-rx*.62,ry*.95)],True)
    else: p.curve([(0,ry),(rx*.74,ry*.75),(rx,ry*.02),(rx*.80,-ry*.70),(.02*T,-ry),(-rx*.80,-ry*.70),(-rx,ry*.02),(-rx*.74,ry*.75)],True)
src=inspect.getsource(stick.face); a=src.index("        p.curve([(0, ry)"); b=src.index("\n",a); src=src[:a]+"        skull_path(p, L, rx, ry, T)"+src[b:]
src=src.replace("rx, ry = 0.300, 0.288","rx, ry = SH.get(L.name, (0.300, 0.288, 0))[:2]; k.translate(0, SH.get(L.name, (0, 0, 0))[2])").replace("ex, ey = 0.094 * w, fy + 0.030","ex, ey = (0.088 if L.name == 'cole' else 0.104) * w, fy + (0.020 if L.name == 'cole' else 0.004)").replace("fy - 0.140, w, P.open","fy - (0.165 if L.name == 'cole' else 0.140), w, P.open")
stick.__dict__.update(SH=SH,skull_path=skull_path); exec(compile(src,"face","exec"),stick.__dict__)
# arms are plain ink lines that start at the edge of the jacket, with the elbow out to the side, as a real arm bends
fs=inspect.getsource(stick.figure).replace("a = tuple(sho + side * s * fat * 0.80)","a = tuple(sho + side * s * fat * (1.02 if L.name in SH else 0.80) - up * (0.035 if L.name in SH else 0))"); assert "1.02 if" in fs
# the elbow always points out or down, and glides from one side to the other when a hand is lifted: it can never fold across the body
old="        j, e = limb(a, q, 0.66, bend)\n"; assert old in fs
fs=fs.replace(old,old+"""        if L.name in SH:
            j1, e = limb(a, q, 0.66, 1); j2, _ = limb(a, q, 0.66, -1); f = lambda c: s * c[0] - 0.75 * c[1]
            u = min(1.0, max(0.0, 0.5 + (f(j1) - f(j2)) / 0.20)); u = u * u * (3 - 2 * u); j = tuple(np.array(j1) * u + np.array(j2) * (1 - u))
""")
stick.ARML=.66; stick.SWIM=False; fs=fs.replace("0.66,","ARML,"); fs=fs.replace("        if L.shoes:\n            k.move_to(e[0] - s * 0.036, y)","        if L.shoes:\n            k.save()\n            if SWIM:\n                import math as _m\n                th=_m.atan2(e[1]-j[1],e[0]-j[0])-(0 if s>0 else _m.pi); th=(th+_m.pi)%(2*_m.pi)-_m.pi; k.translate(e[0],e[1]); k.rotate(th*.80); k.translate(-e[0],-e[1])\n            k.move_to(e[0] - s * 0.036, y)"); a_="k.line_to(e[0] + s * 0.104, y); p.ink(0.022)\n"; assert a_ in fs and "if SWIM" in fs; fs=fs.replace(a_,a_+"            k.restore()\n",1)
stick.NOARM=False; assert "    def arm(h, bend, s):\n" in fs; fs=fs.replace("    def arm(h, bend, s):\n","    def arm(h, bend, s):\n        if NOARM: return tuple(sho)\n")
exec(compile(fs,"figure","exec"),stick.__dict__)
YEL,PLUM="f2a81d","54284a"
def jacket(p,L,P):
    k=p.k; f=.196*L.belly; h=.56; x=P.turn*f*.40
    def body(): p.curve([(-f*1.10,.02),(-f*1.13,h*.42),(-f*.98,h*.82),(-f*.45,h*1.0),(f*.45,h*1.0),(f*.98,h*.82),(f*1.13,h*.42),(f*1.10,.02),(f*.7,-.055),(0,-.068),(-f*.7,-.055)],True)
    body(); p.soft(YEL,-f,0,f,h,.78,1.06); k.fill(); k.save(); body(); k.clip()
    for y in(.13,.255,.375,.480):  # quilted: seam, shade under it, light above it
        def seam(d=0): k.move_to(-f*1.3,y+.012+d); k.curve_to(-f*.5,y-.018+d,f*.5,y-.018+d,f*1.3,y+.012+d)
        seam(-.016); p.ink(.030,"c97a10",.35); seam(.018); p.ink(.018,"ffd772",.55); seam(); p.ink(.010,INK,.75)
    for y,c in((.195,"dfe7ea"),): k.move_to(-f*1.3,y+.010); k.curve_to(-f*.5,y-.018,f*.5,y-.018,f*1.3,y+.010); p.ink(.050,"8fa0a8"); k.move_to(-f*1.3,y+.014); k.curve_to(-f*.5,y-.014,f*.5,y-.014,f*1.3,y+.014); p.ink(.036,"f3f8f8")
    k.move_to(x,-.1); k.line_to(x,h); p.ink(.034,PLUM); k.move_to(x,-.1); k.line_to(x,h); p.ink(.008,"e9c7dc"); k.rectangle(x-.012,.385,.024,.046); k.set_source_rgb(*RGB("e8ecee")); k.fill_preserve(); p.ink(.007)
    k.rectangle(-f*1.4,-.075,f*2.8,.055); k.set_source_rgb(*RGB(PLUM)); k.fill(); k.restore(); body(); p.ink(.036)
    # badge: a spanner in a circle
    q=x-.105; p.oval(q,.330,.052,.052); k.set_source_rgb(*RGB("fff3d6")); k.fill_preserve(); p.ink(.013); k.save(); k.translate(q,.330); k.rotate(-.7); k.move_to(0,-.028); k.line_to(0,.014); p.ink(.017,PLUM); k.arc(0,.020,.014,2.2,7.2); p.ink(.010,PLUM); k.restore()
    # fur collar: one fluffy shape
    n=11; U=[(f*1.16*cos(t),h*.985+.100*sin(t)) for t in np.linspace(pi*.98,pi*2.02,n)]; V=[(f*.80*cos(t),h*1.03+.020*sin(t)) for t in np.linspace(pi*2.02,pi*.98,n)]
    def fur():
        k.move_to(*U[0])
        for Q in(U,V):
            for (x0,y0),(x1,y1) in zip(Q,Q[1:]): mx,my=(x0+x1)/2,(y0+y1)/2; dx,dy=x1-x0,y1-y0; k.curve_to(mx+dy*.55-dx*.3,my-dx*.55-dy*.3,mx+dy*.55+dx*.3,my-dx*.55+dy*.3,x1,y1)
        k.close_path()
    fur(); p.soft("f5e6cb",-f,h*.85,f,h*1.05,.86,1.04); k.fill_preserve(); p.ink(.022)
    for i in range(1,n-1): x0,y0=U[i]; k.move_to(x0,y0+.004); k.line_to(x0*.94,y0+.030); p.ink(.009,"b99f74",.9)
stick.EXTRAS["jacket"]=("body",jacket)
def lampcap(p,L,P):
    k=p.k; rx,ry,_=SH[L.name]; T=P.turn; s=1 if T>=0 else -1; y=ry*(.44 if L.name=='cole' else .46); hi=ry*(1.33 if L.name=="cole" else 1.46)
    # hair that shows under the cap: one clean shape each side with strands
    for q in(-1,1):
        k.move_to(q*rx*.62,y+.06); k.curve_to(q*rx*1.02,y+.05,q*rx*1.14,y-.06,q*rx*1.03,y-.155); k.curve_to(q*rx*1.00,y-.10,q*rx*.96,y-.13,q*rx*.90,y-.10); k.curve_to(q*rx*.88,y-.05,q*rx*.82,y-.045,q*rx*.74,y-.03); k.close_path(); p.soft(L.hair,q*rx-.05,y-.15,q*rx+.05,y+.05,.8,1.5); k.fill_preserve(); p.ink(.018)
        k.move_to(q*rx*.86,y+.01); k.curve_to(q*rx*1.0,y-.01,q*rx*1.04,y-.05,q*rx*1.01,y-.10); p.ink(.010,"ffffff",.28)
    if L.name=="cole":  # one loose lock over the forehead
        k.move_to(-s*.02,y+.02); k.curve_to(s*.02,y-.06,s*.10,y-.075,s*.150,y-.045); k.curve_to(s*.125,y-.02,s*.115,y,s*.12,y+.02); k.close_path(); p.soft(L.hair,0,y-.07,.1,y+.03,.85,1.5); k.fill_preserve(); p.ink(.016)
    def crown(): k.move_to(-rx*1.05,y-.005); k.curve_to(-rx*1.14,hi*.80,-rx*.72,hi,0,hi); k.curve_to(rx*.72,hi,rx*1.14,hi*.80,rx*1.05,y-.005); k.curve_to(rx*.5,y+.040,-rx*.5,y+.040,-rx*1.05,y-.005); k.close_path()
    crown(); p.soft(YEL,-rx,y,rx*.6,hi,.74,1.08); k.fill(); k.save(); crown(); k.clip()
    for a in(-.55,0,.55): k.move_to(a*rx*1.5+T*.05,y); k.curve_to(a*rx*1.5+T*.05,hi*.8,a*rx*.7+T*.03,hi*.96,T*.02,hi); p.ink(.010,INK,.55)
    k.move_to(-rx*.62,hi*.90); k.curve_to(-rx*.85,hi*.78,-rx*.92,hi*.62,-rx*.92,y+.09); p.ink(.022,"ffe08a",.6); k.restore(); crown(); p.ink(.034)
    p.oval(T*.02,hi+.004,.030,.016); k.set_source_rgb(*RGB(PLUM)); k.fill_preserve(); p.ink(.013)
    def band(): k.move_to(-rx*1.07,y-.012); k.curve_to(-rx*.5,y+.034,rx*.5,y+.034,rx*1.07,y-.012); k.line_to(rx*1.07,y+.058); k.curve_to(rx*.5,y+.104,-rx*.5,y+.104,-rx*1.07,y+.058); k.close_path()
    band(); p.soft(PLUM,-rx,y,rx,y+.08,.8,1.5); k.fill_preserve(); p.ink(.020)
    def peak(): k.move_to(T*.10-rx*.62,y+.018); k.curve_to(T*.16-rx*.55,y-.062,T*.16+rx*.55,y-.062,T*.10+rx*.62,y+.018); k.curve_to(T*.1+rx*.3,y+.040,T*.1-rx*.3,y+.040,T*.10-rx*.62,y+.018); k.close_path()
    peak(); p.soft(YEL,-.2,y-.06,.2,y+.04,.70,.98); k.fill_preserve(); p.ink(.026)
    lx,ly=T*.12,y+.112; p.oval(lx,ly,.082,.078); p.soft("aab4bb",lx-.08,ly-.08,lx+.08,ly+.08,.6,1.3); k.fill_preserve(); p.ink(.022); p.oval(lx+T*.012,ly,.056,.053); g=stick.cr.RadialGradient(lx,ly,0,lx,ly,.056); g.add_color_stop_rgb(0,1,1,1); g.add_color_stop_rgb(.55,1,.97,.80); g.add_color_stop_rgb(1,1,.82,.42); k.set_source(g); k.fill_preserve(); p.ink(.014)
stick.EXTRAS["lampcap"]=("head",lampcap)
@hold("lever")
def lever(p,x,y,P):  # the handle that should still be on the machine
    k=p.k; k.save(); k.translate(x,y); k.rotate(-.22)
    k.move_to(0,-.02); k.line_to(0,.34); p.ink(.066); k.move_to(0,-.02); k.line_to(0,.34); p.ink(.036,"b9c3c9"); k.move_to(-.008,0); k.line_to(-.008,.32); p.ink(.010,"ffffff",.7)
    k.move_to(-.034,.335); k.line_to(-.020,.375); k.line_to(-.004,.350); k.line_to(.012,.385); k.line_to(.034,.340); k.close_path(); k.set_source_rgb(*RGB("dfe6ea")); k.fill_preserve(); p.ink(.012)  # the break
    k.move_to(0,-.17); k.line_to(0,-.045); p.ink(.098); k.move_to(0,-.17); k.line_to(0,-.045); p.ink(.064,"d8321f"); k.move_to(-.016,-.165); k.line_to(-.016,-.06); p.ink(.012,"ff9d86"); p.oval(0,-.005,.040,.036); k.set_source_rgb(*RGB(INK)); k.fill(); k.restore()
@hold("thermos")
def thermos(p,x,y,P):
    k=p.k; k.save(); k.translate(x-.098,y-.028)
    k.arc(.070,.030,.036,-1.5,1.6); p.ink(.038); k.arc(.070,.030,.036,-1.5,1.6); p.ink(.014,"e9f0f2")
    def cup(): k.move_to(-.062,.105); k.line_to(-.052,-.050); k.curve_to(-.03,-.062,.03,-.062,.052,-.050); k.line_to(.062,.105); k.close_path()
    cup(); p.soft("e9f0f2",-.06,0,.06,0,.80,1.05); k.fill_preserve(); p.ink(.022); p.oval(0,.105,.062,.016); k.set_source_rgb(*RGB("4a2414")); k.fill_preserve(); p.ink(.014); k.move_to(-.054,.045); k.line_to(.055,.045); p.ink(.018,"d8321f"); p.oval(.098,.028,.038,.037); k.set_source_rgb(*RGB(INK)); k.fill()
    for i,(a,b) in enumerate(((-.022,.0),(.020,.03))): k.move_to(a,.128+b*.4); k.curve_to(a+.030,.150+b*.4,a-.030,.170+b*.4,a+.008,.200+b*.4); p.ink(.014,"ffffff",.95)
    k.restore()
E_=("jacket","lampcap")
def add(n,**r): r["extra"]=list(r["extra"]); stick.CAST[n]=stick.look(n,r)
add("cole",skin="f7cfa6",style="none",hair="b5602a",wear="genji",top=YEL,trim=YEL,shoes="4a2a3a",belly=.98,extra=E_)
add("moss",skin="a56b46",style="none",hair="2b2024",wear="genji",top=YEL,trim=YEL,shoes="4a2a3a",belly=1.26,beard="moustache",beard_color="2b2024",extra=E_)
